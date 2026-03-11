"""新网站发现模块（滚雪球式扩张）"""

from crawler import (
    fetch_sitemap,
    parse_sitemap,
    extract_external_domains,
    find_sitemap_url,
    get_sitemap_urls_from_index,
    fetch_page_content
)
from extractor import is_game_site, is_game_site_by_domain, normalize_domain
from database import add_site, get_site_by_domain
from config import SEED_SITES


def discover_from_sitemap(domain):
    """
    从一个网站的 sitemap 中发现新游戏站
    返回新发现的网站列表
    """
    new_sites = []

    # 找到 sitemap URL
    sitemap_url = find_sitemap_url(domain)
    if not sitemap_url:
        print(f"  No sitemap found for {domain}")
        return new_sites

    # 抓取 sitemap
    content = fetch_sitemap(sitemap_url)
    if not content:
        print(f"  Failed to fetch sitemap for {domain}")
        return new_sites

    # 检查是否是 sitemap index
    if 'sitemapindex' in content.lower():
        # 是 index，需要先提取子 sitemap
        sitemap_urls = get_sitemap_urls_from_index(content, domain)
        all_urls = []
        for sub_sitemap in sitemap_urls[:5]:  # 限制只解析前 5 个子 sitemap
            sub_content = fetch_sitemap(sub_sitemap)
            if sub_content:
                urls = parse_sitemap(sub_content)
                all_urls.extend(urls)
        urls = all_urls[:1000]  # 限制处理的 URL 数量
    else:
        urls = parse_sitemap(content)

    # 提取外部域名
    external_domains = extract_external_domains(urls, domain)

    print(f"  Found {len(external_domains)} external domains from {domain}")

    # 验证每个外部域名是否是游戏站
    for ext_domain in external_domains:
        ext_domain = normalize_domain(ext_domain)

        # 检查是否已存在
        existing = get_site_by_domain(ext_domain)
        if existing:
            continue

        # 首先通过域名快速判断
        if is_game_site_by_domain(ext_domain):
            sitemap = find_sitemap_url(ext_domain)
            if sitemap:
                add_site(ext_domain, sitemap)
                new_sites.append(ext_domain)
                print(f"    + Added (by domain): {ext_domain}")
            continue

        # 域名无法判断，抓取首页内容进一步分析
        homepage_content = fetch_page_content(f"https://{ext_domain}/")
        if homepage_content and is_game_site(ext_domain, homepage_content):
            sitemap = find_sitemap_url(ext_domain)
            if sitemap:
                add_site(ext_domain, sitemap)
                new_sites.append(ext_domain)
                print(f"    + Added (by content): {ext_domain}")

    return new_sites


def run_discovery(seed_domains=None):
    """
    运行发现任务
    从种子网站开始，发现新的游戏站
    """
    if seed_domains is None:
        seed_domains = SEED_SITES

    all_new_sites = []
    processed = set()

    for domain in seed_domains:
        domain = normalize_domain(domain)
        if domain in processed:
            continue
        processed.add(domain)

        print(f"\nDiscovering from: {domain}")
        new_sites = discover_from_sitemap(domain)
        all_new_sites.extend(new_sites)

    # 从新发现的网站继续挖掘（第二层）
    print("\n\n=== Second layer discovery ===")
    for new_domain in all_new_sites[:10]:  # 限制只从前 10 个新站继续挖掘
        print(f"\nDiscovering from: {new_domain}")
        deeper_sites = discover_from_sitemap(new_domain)
        all_new_sites.extend(deeper_sites)

    # 去重
    unique_sites = list(set(all_new_sites))
    print(f"\n=== Discovery complete: {len(unique_sites)} new sites found ===")

    return unique_sites


def validate_and_add_site(domain):
    """
    验证并添加单个网站
    """
    domain = normalize_domain(domain)

    # 检查是否已存在
    existing = get_site_by_domain(domain)
    if existing:
        print(f"Site already exists: {domain}")
        return False

    # 验证是否是游戏站
    if not is_game_site_by_domain(domain):
        # 尝试抓取内容验证
        content = fetch_page_content(f"https://{domain}/")
        if not is_game_site(domain, content):
            print(f"Not a game site: {domain}")
            return False

    # 查找 sitemap
    sitemap = find_sitemap_url(domain)
    if not sitemap:
        print(f"No sitemap found for: {domain}")
        return False

    # 添加到数据库
    add_site(domain, sitemap, is_seed=False)
    print(f"Added: {domain} -> {sitemap}")
    return True
