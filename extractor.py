"""游戏名称提取和游戏站识别模块"""

import re
import urllib.parse
from urllib.parse import urlparse
from config import GAME_URL_KEYWORDS, GAME_DOMAIN_KEYWORDS


def extract_game_name(url):
    """
    从 URL 提取游戏名称

    示例：
    - https://poki.com/game/temple-run-2 → Temple Run 2
    - https://kizi.com/play/racing-thunder → Racing Thunder
    - https://io-game.io/battle royale.html → Battle Royale
    """
    parsed = urlparse(url)
    path = parsed.path.rstrip('/')

    # 取最后一段路径
    name = path.split('/')[-1]

    if not name:
        # 如果最后一段为空，尝试取倒数第二段
        parts = [p for p in path.split('/') if p]
        if len(parts) > 1:
            name = parts[-2]
        else:
            name = "Unknown Game"

    # 去除扩展名
    name = re.sub(r'\.(html?|php|aspx?|swf|htm)$', '', name, flags=re.IGNORECASE)

    # URL 解码
    name = urllib.parse.unquote(name)

    # 替换连字符和下划线为空格
    name = re.sub(r'[-_]', ' ', name)

    # 移除常见无意义词（标题化之前）
    stop_words = [
        'online', 'free', 'html5', 'game', 'play', 'new',
        'best', 'top', 'unblocked', 'full', 'version'
    ]

    # 首字母大写（标题格式）
    name = name.title()

    # 清理特殊字符（保留字母、数字、空格、连字符）
    name = re.sub(r'[^\w\s\d\-:]', '', name)

    # 移除停止词
    words = name.split()
    words = [w for w in words if w.lower() not in stop_words]
    name = ' '.join(words)

    # 清理多余空格
    name = ' '.join(name.split())

    # 如果结果为空，返回默认值
    if not name.strip():
        name = "Unknown Game"

    return name.strip()


def is_game_url(url):
    """
    判断 URL 是否可能是游戏页面
    """
    path = urlparse(url).path.lower()

    # 检查是否包含游戏相关的关键词
    for keyword in GAME_URL_KEYWORDS:
        if keyword in path:
            return True

    # 检查是否是某些游戏文件类型
    game_extensions = ['.swf', '.unity3d', '.html5']
    for ext in game_extensions:
        if path.endswith(ext):
            return True

    # 检查路径模式：/game/xxx, /play/xxx
    game_patterns = [
        r'/game/[\w-]+',
        r'/games/[\w-]+',
        r'/play/[\w-]+',
        r'/arcade/[\w-]+',
    ]

    for pattern in game_patterns:
        if re.search(pattern, path, re.IGNORECASE):
            return True

    return False


def is_game_site_by_domain(domain):
    """
    通过域名判断是否是游戏网站
    """
    domain_lower = domain.lower()

    # 检查是否包含游戏关键词
    for keyword in GAME_DOMAIN_KEYWORDS:
        if keyword in domain_lower:
            return True

    # 检查是否是 .io 域名（很多游戏站用）
    if domain_lower.endswith('.io'):
        return True

    # 检查是否是常见游戏站子域名模式
    game_subdomains = ['games', 'play', 'game', 'arcade']
    parts = domain_lower.split('.')
    if len(parts) > 2 and parts[0] in game_subdomains:
        return True

    return False


def is_game_site_by_content(content):
    """
    通过页面内容判断是否是游戏网站
    """
    if not content:
        return False

    content_lower = content.lower()

    # 游戏站常见的内容特征
    game_signals = [
        'play now',
        'online game',
        'free games',
        'game description',
        'how to play',
        'game controls',
        'similar games',
        'more games',
        'game category',
        'action games',
        'adventure games',
        'puzzle games',
        'add to favorites',
        'embed this game',
    ]

    # 统计匹配的信号数量
    matches = sum(1 for signal in game_signals if signal in content_lower)

    # 至少匹配 2 个信号才认为是游戏站
    return matches >= 2


def is_game_site(domain, content=None):
    """
    综合判断是否是游戏网站
    """
    # 首先通过域名判断
    if is_game_site_by_domain(domain):
        return True

    # 如果提供了页面内容，进一步分析
    if content:
        if is_game_site_by_content(content):
            return True

    return False


def normalize_domain(domain):
    """
    标准化域名（去掉 www. 和末尾的斜杠）
    """
    domain = domain.strip().lower()
    domain = domain.replace('www.', '')
    domain = domain.rstrip('/')
    return domain


def extract_domain_from_url(url):
    """
    从 URL 提取域名
    """
    try:
        parsed = urlparse(url)
        return normalize_domain(parsed.netloc)
    except:
        return normalize_domain(url.split('/')[0])
