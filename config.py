# 配置文件

import os

# 数据库路径
DB_PATH = os.path.join(os.path.dirname(__file__), "monitor.db")

# 爬取间隔（小时）
CRAWL_INTERVAL = 6

# 发现新网站间隔（天）
DISCOVERY_INTERVAL = 1

# 请求超时时间（秒）
REQUEST_TIMEOUT = 30

# 并发数
MAX_CONCURRENT = 5

# 种子网站列表
SEED_SITES = [
    "poki.com",
    "crazygames.com",
    "y8.com",
    "kongregate.com",
    "newgrounds.com",
    "gamejolt.com",
    "itch.io",
    "miniclip.com",
]

# 游戏 URL 识别关键词
GAME_URL_KEYWORDS = [
    '/game/',
    '/games/',
    '/play/',
    '/online-games/',
    '/free-games/',
    '/html5/',
    '/unity/',
    '/phaser/',
    '/arcade/',
    '/io-game/',
    '/skill/',
    '/puzzle/',
    '/shooting/',
    '/io/',
]

# 游戏站域名关键词
GAME_DOMAIN_KEYWORDS = [
    'game',
    'play',
    'poki',
    'crazygames',
    'io',
    'kongregate',
    'y8',
    'miniclip',
    'armor',
    'newgrounds',
]
