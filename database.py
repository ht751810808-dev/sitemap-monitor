"""数据库操作模块"""

import sqlite3
from datetime import datetime
from config import DB_PATH


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库表"""
    conn = get_connection()
    cursor = conn.cursor()

    # 监控的网站表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT UNIQUE NOT NULL,
            sitemap_url TEXT,
            status TEXT DEFAULT 'active',
            is_seed INTEGER DEFAULT 0,
            discovered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_crawled_at DATETIME,
            total_urls INTEGER DEFAULT 0,
            total_games INTEGER DEFAULT 0
        )
    """)

    # 游戏表（核心！）
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            url_path TEXT NOT NULL,
            first_seen_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_seen_at DATETIME,
            UNIQUE(site_id, url_path)
        )
    """)

    # 抓取历史表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crawl_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_id INTEGER NOT NULL,
            crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            total_urls INTEGER,
            new_games_count INTEGER DEFAULT 0,
            removed_games_count INTEGER DEFAULT 0
        )
    """)

    # 创建索引
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_games_site_id ON games(site_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_games_name ON games(name)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_games_first_seen ON games(first_seen_at DESC)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sites_status ON sites(status)")

    conn.commit()
    conn.close()
    print("Database initialized.")


def add_site(domain, sitemap_url, is_seed=False):
    """添加网站到监控列表"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR IGNORE INTO sites (domain, sitemap_url, is_seed, discovered_at)
        VALUES (?, ?, ?, ?)
    """, (domain, sitemap_url, 1 if is_seed else 0, datetime.now()))
    conn.commit()

    cursor.execute("SELECT id FROM sites WHERE domain = ?", (domain,))
    row = cursor.fetchone()
    site_id = row['id'] if row else None
    conn.close()
    return site_id


def get_site_by_domain(domain):
    """根据域名获取网站信息"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sites WHERE domain = ?", (domain,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_active_sites():
    """获取所有活跃的网站"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, domain, sitemap_url FROM sites WHERE status='active'")
    sites = cursor.fetchall()
    conn.close()
    return [dict(s) for s in sites]


def get_all_sites():
    """获取所有网站"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sites ORDER BY discovered_at DESC")
    sites = cursor.fetchall()
    conn.close()
    return [dict(s) for s in sites]


def update_site_crawled(site_id, total_urls, total_games):
    """更新网站爬取状态"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE sites
        SET last_crawled_at = ?, total_urls = ?, total_games = ?
        WHERE id = ?
    """, (datetime.now(), total_urls, total_games, site_id))
    conn.commit()
    conn.close()


def add_game(site_id, name, url, url_path):
    """添加游戏"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO games (site_id, name, url, url_path, last_seen_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(site_id, url_path) DO UPDATE SET
                last_seen_at = excluded.last_seen_at
        """, (site_id, name, url, url_path, datetime.now()))
        conn.commit()
        return True
    except Exception as e:
        return False
    finally:
        conn.close()


def get_new_games(site_id=None, limit=100):
    """获取新游戏，按发现时间倒序"""
    conn = get_connection()
    cursor = conn.cursor()

    if site_id:
        cursor.execute("""
            SELECT g.*, s.domain as site_domain
            FROM games g
            JOIN sites s ON g.site_id = s.id
            WHERE g.site_id = ?
            ORDER BY g.first_seen_at DESC
            LIMIT ?
        """, (site_id, limit))
    else:
        cursor.execute("""
            SELECT g.*, s.domain as site_domain
            FROM games g
            JOIN sites s ON g.site_id = s.id
            ORDER BY g.first_seen_at DESC
            LIMIT ?
        """, (limit,))

    games = cursor.fetchall()
    conn.close()
    return [dict(g) for g in games]


def get_sites_with_game_counts():
    """获取所有网站及其游戏数量"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id, s.domain, s.sitemap_url, s.last_crawled_at,
               COUNT(g.id) as game_count, s.total_urls
        FROM sites s
        LEFT JOIN games g ON s.id = g.site_id
        GROUP BY s.id
        ORDER BY game_count DESC
    """)
    sites = cursor.fetchall()
    conn.close()
    return [dict(s) for s in sites]


def get_recent_games(days=7, limit=500):
    """获取最近发现的游戏"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT g.*, s.domain as site_domain
        FROM games g
        JOIN sites s ON g.site_id = s.id
        WHERE g.first_seen_at >= datetime('now', '-{} days')
        ORDER BY g.first_seen_at DESC
        LIMIT ?
    """.format(days), (limit,))
    games = cursor.fetchall()
    conn.close()
    return [dict(g) for g in games]


def get_today_games(limit=500):
    """获取今日新增的游戏"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT g.*, s.domain as site_domain
        FROM games g
        JOIN sites s ON g.site_id = s.id
        WHERE date(g.first_seen_at) = date('now')
        ORDER BY g.first_seen_at DESC
        LIMIT ?
    """, (limit,))
    games = cursor.fetchall()
    conn.close()
    return [dict(g) for g in games]


def get_games_by_date(date_str, limit=500):
    """获取指定日期的游戏"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT g.*, s.domain as site_domain
        FROM games g
        JOIN sites s ON g.site_id = s.id
        WHERE date(g.first_seen_at) = ?
        ORDER BY g.first_seen_at DESC
        LIMIT ?
    """, (date_str, limit))
    games = cursor.fetchall()
    conn.close()
    return [dict(g) for g in games]


def get_daily_stats(days=30):
    """获取每天新增游戏数量的统计"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT date(first_seen_at) as date, COUNT(*) as count
        FROM games
        WHERE first_seen_at >= datetime('now', '-{} days')
        GROUP BY date(first_seen_at)
        ORDER BY date DESC
    """.format(days))
    stats = cursor.fetchall()
    conn.close()
    return [{"date": s[0], "count": s[1]} for s in stats]


def add_crawl_history(site_id, total_urls, new_games_count, removed_games_count=0):
    """添加爬取历史记录"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO crawl_history (site_id, total_urls, new_games_count, removed_games_count)
        VALUES (?, ?, ?, ?)
    """, (site_id, total_urls, new_games_count, removed_games_count))
    conn.commit()
    conn.close()


def get_game_stats():
    """获取游戏统计信息"""
    conn = get_connection()
    cursor = conn.cursor()

    # 总游戏数
    cursor.execute("SELECT COUNT(*) FROM games")
    total_games = cursor.fetchone()[0]

    # 总网站数
    cursor.execute("SELECT COUNT(*) FROM sites WHERE status='active'")
    total_sites = cursor.fetchone()[0]

    # 最近 7 天新增
    cursor.execute("""
        SELECT COUNT(*) FROM games
        WHERE first_seen_at >= datetime('now', '-7 days')
    """)
    new_this_week = cursor.fetchone()[0]

    # 今日新增
    cursor.execute("""
        SELECT COUNT(*) FROM games
        WHERE date(first_seen_at) = date('now')
    """)
    new_today = cursor.fetchone()[0]

    # 昨日新增
    cursor.execute("""
        SELECT COUNT(*) FROM games
        WHERE date(first_seen_at) = date('now', '-1 day')
    """)
    new_yesterday = cursor.fetchone()[0]

    conn.close()

    return {
        "total_games": total_games,
        "total_sites": total_sites,
        "new_this_week": new_this_week,
        "new_today": new_today,
        "new_yesterday": new_yesterday
    }
