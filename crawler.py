"""Sitemap 爬虫模块"""

import requests
import xml.etree.ElementTree as ET
from urllib.parse import urlparse, urljoin
from config import REQUEST_TIMEOUT


def fetch_sitemap(sitemap_url):
    """抓取 sitemap.xml 内容"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; SitemapMonitor/1.0)'
        }
        response = requests.get(sitemap_url, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Failed to fetch {sitemap_url}: {e}")
        return None


def parse_sitemap(xml_content):
    """解析 sitemap，返回所有 URLs"""
    urls = []

    if not xml_content:
        return urls

    # 检查是否是 sitemap index
    is_index = 'sitemapindex' in xml_content.lower()

    try:
        root = ET.fromstring(xml_content.encode('utf-8'))

        # 查找所有 loc 元素
        # 处理各种 namespace 情况
        namespaces = [
            {'sitemap': 'http://www.sitemaps.org/schemas/sitemap/0.9'},
            {}
        ]

        loc_elements = []
        for ns in namespaces:
            if ns:
                loc_elements = root.findall('.//sitemap:loc', ns)
            if not loc_elements:
                loc_elements = root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
            if not loc_elements:
                loc_elements = root.findall('.//loc')
            if loc_elements:
                break

        for elem in loc_elements:
            if elem.text and elem.text.startswith('http'):
                urls.append(elem.text)

    except ET.ParseError as e:
        # 尝试按纯文本 sitemap 解析
        urls = parse_text_sitemap(xml_content)

    return urls


def parse_text_sitemap(content):
    """解析纯文本格式的 sitemap"""
    urls = []
    for line in content.split('\n'):
        line = line.strip()
        if line.startswith('http'):
            urls.append(line)
    return urls


def get_sitemap_urls_from_index(index_content, base_domain=None):
    """从 sitemap index 中提取子 sitemap URLs"""
    urls = []
    try:
        root = ET.fromstring(index_content.encode('utf-8'))

        loc_elements = root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
        if not loc_elements:
            loc_elements = root.findall('.//loc')

        for elem in loc_elements:
            if elem.text:
                url = elem.text
                # 如果指定了 base_domain，只返回同域名的 sitemap
                if base_domain:
                    parsed = urlparse(url)
                    if parsed.netloc.endswith(base_domain) or parsed.netloc == base_domain:
                        urls.append(url)
                else:
                    urls.append(url)

    except ET.ParseError:
        pass

    return urls


def extract_external_domains(urls, current_domain):
    """从 URLs 中提取外部域名"""
    external_domains = set()
    for url in urls:
        try:
            parsed = urlparse(url)
            if parsed.netloc:
                # 提取主域名（去掉 www.）
                domain = parsed.netloc.replace('www.', '')
                if domain != current_domain.replace('www.', ''):
                    external_domains.add(domain)
        except:
            pass
    return external_domains


def find_sitemap_url(domain):
    """尝试找到网站的 sitemap"""
    candidates = [
        f"https://{domain}/sitemap.xml",
        f"https://{domain}/sitemap_index.xml",
        f"https://www.{domain}/sitemap.xml",
        f"https://www.{domain}/sitemap_index.xml",
        f"https://{domain}/sitemap/sitemap.xml",
        f"https://{domain}/sitemap-index.xml",
        f"https://{domain}/sitemap/sitemap-index.xml",
        f"https://{domain}/sitemaps/sitemap.xml",
        f"https://{domain}/.sitemap.xml",
        f"https://{domain}/sitemap1.xml",
    ]

    for url in candidates:
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (compatible; SitemapMonitor/1.0)'
            }
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200 and len(response.content) > 100:
                # 验证是否是有效的 sitemap
                content = response.text[:500]
                if 'urlset' in content or 'sitemapindex' in content or 'loc' in content:
                    return url
        except:
            pass

    return None


def fetch_page_content(url):
    """获取页面内容（用于验证是否是游戏站）"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; SitemapMonitor/1.0)'
        }
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text[:50000]  # 只取前 50KB
    except Exception as e:
        return None
