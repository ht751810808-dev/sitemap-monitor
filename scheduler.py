"""定时任务调度器"""

import schedule
import time
import sys
from datetime import datetime

from database import init_db, add_site
from crawler import find_sitemap_url
from discovery import run_discovery
from processor import crawl_all_sites
from config import SEED_SITES, CRAWL_INTERVAL


def init_seed_sites():
    """初始化种子网站"""
    print("Initializing seed sites...")

    for domain in SEED_SITES:
        domain = domain.strip().lower()
        if not domain:
            continue

        # 查找 sitemap
        sitemap = find_sitemap_url(domain)
        if sitemap:
            add_site(domain, sitemap, is_seed=True)
            print(f"  + Seed: {domain}")
        else:
            print(f"  - No sitemap found: {domain}")


def run_crawl_job():
    """定时爬取任务"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n[{timestamp}] Starting crawl job...")
    crawl_all_sites(verbose=True)
    print("Crawl job completed.\n")


def run_discovery_job():
    """发现新网站任务"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n[{timestamp}] Starting discovery job...")
    run_discovery()
    print("Discovery job completed.\n")


def run_once():
    """运行一次完整任务（初始化 + 爬取）"""
    print("=" * 60)
    print("Sitemap Monitor - Initial Run")
    print("=" * 60)

    # 初始化数据库
    init_db()

    # 初始化种子网站
    init_seed_sites()

    # 运行一次爬取
    run_crawl_job()

    print("\nInitial run complete!")
    print("Use 'python scheduler.py --daemon' to run continuously.")


def run_daemon():
    """持续运行调度器"""
    print("=" * 60)
    print("Sitemap Monitor - Daemon Mode")
    print("=" * 60)
    print(f"Crawl interval: {CRAWL_INTERVAL} hours")
    print("Discovery interval: 1 day (at 02:00)")
    print("=" * 60)

    # 初始化数据库和种子网站
    init_db()
    init_seed_sites()

    # 立即运行一次
    run_crawl_job()

    # 设置定时任务
    # 每 N 小时爬取一次
    schedule.every(CRAWL_INTERVAL).hours.do(run_crawl_job)

    # 每天凌晨 2 点发现新网站
    schedule.every().day.at("02:00").do(run_discovery_job)

    print("\nScheduler started. Press Ctrl+C to stop.\n")

    # 主循环
    while True:
        schedule.run_pending()
        time.sleep(60)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--daemon':
        run_daemon()
    else:
        run_once()


if __name__ == "__main__":
    main()
