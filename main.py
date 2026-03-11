#!/usr/bin/env python3
"""
Sitemap Monitor - 快速启动脚本

用法:
    python main.py          # 运行一次完整爬取
    python main.py --daemon # 后台持续运行
    python main.py --web    # 启动 Web 界面
"""

import sys
import os
import threading
import time

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, get_game_stats
from scheduler import init_seed_sites, run_crawl_job, run_daemon


def run_web_server():
    """运行 Web 服务器"""
    # 导入 Flask 应用并运行
    os.environ['FLASK_ENV'] = 'development'

    # 直接运行 Flask 应用
    from web.app import app
    app.run(debug=True, port=5001, host='0.0.0.0')


def main():
    print("=" * 60)
    print("  Sitemap Monitor - 游戏站监控系统")
    print("=" * 60)

    # 初始化数据库
    init_db()

    if len(sys.argv) > 1:
        if sys.argv[1] == '--daemon':
            # 守护模式
            init_seed_sites()
            run_daemon()
        elif sys.argv[1] == '--web':
            # Web 模式
            print("\n启动 Web 界面...")
            print("访问：http://localhost:5001")
            print("(http://localhost:5000 被占用，使用 5001 端口)\n")
            run_web_server()
        elif sys.argv[1] == '--help' or sys.argv[1] == '-h':
            print("""
用法: python main.py [选项]

选项:
  (无)       运行一次完整爬取
  --daemon   后台持续运行（守护模式）
  --web      启动 Web 界面
  --help     显示帮助信息
""")
        else:
            print(f"未知选项：{sys.argv[1]}")
            print("使用 --help 查看帮助")
    else:
        # 默认：运行一次完整爬取
        print("\n初始化种子网站...")
        init_seed_sites()

        print("\n开始爬取...")
        run_crawl_job()

        # 显示统计
        stats = get_game_stats()
        print("\n" + "=" * 60)
        print("  统计信息:")
        print(f"  - 总游戏数：{stats['total_games']}")
        print(f"  - 监控网站数：{stats['total_sites']}")
        print(f"  - 本周新增：{stats['new_this_week']}")
        print("=" * 60)

        print("\n完成！使用以下命令启动 Web 界面:")
        print("  python main.py --web")


if __name__ == "__main__":
    main()
