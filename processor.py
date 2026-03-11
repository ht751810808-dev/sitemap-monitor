"""核心处理模块 - 爬取网站并提取游戏"""

from crawler import fetch_sitemap, parse_sitemap
from extractor import extract_game_name, is_game_url as extractor_is_game_url
from database import (
    get_active_sites,
    add_game,
    update_site_crawled,
    add_crawl_history,
    get_new_games
)
import time


def crawl_site(site_id, domain, sitemap_url, verbose=True):
    """
    爬取单个网站的 sitemap，提取游戏
    返回爬取结果统计
    """
    start_time = time.time()

    if verbose:
        print(f"  Crawling: {domain}")

    # 抓取 sitemap
    content = fetch_sitemap(sitemap_url)
    if not content:
        if verbose:
            print(f"    ✗ Failed to fetch sitemap")
        return {"status": "error", "urls": 0, "games": 0, "new_games": 0}

    # 解析 sitemap
    urls = parse_sitemap(content)
    total_urls = len(urls)

    if verbose:
        print(f"    Found {total_urls} URLs")

    # 提取游戏
    game_count = 0
    new_games_count = 0
    processed_paths = set()

    for url in urls:
        # 更宽松的游戏 URL 判断
        is_game = extractor_is_game_url(url)

        # 如果没有识别为游戏 URL，但路径看起来像游戏页面
        if not is_game:
            path = url.split('?')[0].lower()
            # 跳过明显的非游戏页面
            skip_patterns = ['/blog/', '/news/', '/about', '/contact', '/privacy', '/terms', '/category/', '/tag/']
            if any(p in path for p in skip_patterns):
                continue
            # 如果路径有多级，且包含游戏相关的词
            path_parts = path.strip('/').split('/')
            if len(path_parts) >= 2:
                is_game = True

        if not is_game:
            continue

        # 提取游戏名称
        name = extract_game_name(url)

        # 提取路径（用于去重）
        url_path = url.split('?')[0]  # 去掉查询参数

        # 跳过已处理的路径
        if url_path in processed_paths:
            continue
        processed_paths.add(url_path)

        # 添加到数据库
        was_new = add_game(site_id, name, url, url_path)
        if was_new:
            new_games_count += 1
        game_count += 1

    # 更新网站状态
    update_site_crawled(site_id, total_urls, game_count)

    # 添加爬取历史
    add_crawl_history(site_id, total_urls, new_games_count)

    elapsed = time.time() - start_time

    if verbose:
        print(f"    ✓ {game_count} games ({new_games_count} new) in {elapsed:.1f}s")

    return {
        "status": "success",
        "urls": total_urls,
        "games": game_count,
        "new_games": new_games_count,
        "elapsed": elapsed
    }


def crawl_all_sites(verbose=True):
    """
    爬取所有活跃的网站
    """
    sites = get_active_sites()

    if verbose:
        print(f"\n=== Crawling {len(sites)} sites ===\n")

    results = []
    total_games = 0
    total_new = 0

    for site in sites:
        result = crawl_site(
            site['id'],
            site['domain'],
            site['sitemap_url'],
            verbose=verbose
        )
        results.append({
            "domain": site['domain'],
            **result
        })
        total_games += result.get('games', 0)
        total_new += result.get('new_games', 0)

    if verbose:
        print(f"\n=== Crawl complete: {total_games} games ({total_new} new) ===")

    return results


def get_recently_added_games(limit=50):
    """获取最近添加的游戏"""
    return get_new_games(limit=limit)
