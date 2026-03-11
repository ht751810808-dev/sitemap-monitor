"""Web 界面 - Flask 应用"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, jsonify, request
from database import (
    get_sites_with_game_counts,
    get_recent_games,
    get_game_stats,
    get_all_sites,
    get_new_games,
    get_today_games,
    get_games_by_date,
    get_daily_stats
)
from crawler import find_sitemap_url
from extractor import normalize_domain
from discovery import validate_and_add_site
from processor import crawl_site

app = Flask(__name__)


@app.route('/')
def index():
    """主页"""
    stats = get_game_stats()
    sites = get_sites_with_game_counts()
    today_games = get_today_games(limit=100)
    recent_games = get_recent_games(days=7, limit=100)
    return render_template(
        'index.html',
        stats=stats,
        sites=sites,
        today_games=today_games,
        recent_games=recent_games
    )


@app.route('/sites')
def sites_page():
    """网站列表页"""
    sites = get_all_sites()
    return render_template('sites.html', sites=sites)


@app.route('/games')
def games_page():
    """游戏列表页"""
    games = get_new_games(limit=500)
    return render_template('games.html', games=games)


@app.route('/api/stats')
def api_stats():
    """获取统计信息"""
    stats = get_game_stats()
    return jsonify(stats)


@app.route('/api/sites')
def api_sites():
    """获取网站列表"""
    sites = get_sites_with_game_counts()
    return jsonify(sites)


@app.route('/api/games')
def api_games():
    """获取游戏列表"""
    limit = request.args.get('limit', 500, type=int)
    games = get_new_games(limit=limit)
    return jsonify(games)


@app.route('/api/recent-games')
def api_recent_games():
    """获取最近发现的游戏"""
    days = request.args.get('days', 7, type=int)
    limit = request.args.get('limit', 100, type=int)
    games = get_recent_games(days=days, limit=limit)
    return jsonify(games)


@app.route('/api/today-games')
def api_today_games():
    """获取今日新增的游戏"""
    limit = request.args.get('limit', 500, type=int)
    games = get_today_games(limit=limit)
    return jsonify(games)


@app.route('/api/daily-stats')
def api_daily_stats():
    """获取每日新增统计"""
    days = request.args.get('days', 30, type=int)
    stats = get_daily_stats(days=days)
    return jsonify(stats)


@app.route('/api/games-by-date')
def api_games_by_date():
    """获取指定日期的游戏"""
    date_str = request.args.get('date', '')
    limit = request.args.get('limit', 500, type=int)
    if not date_str:
        return jsonify({'error': 'Date is required'}), 400
    games = get_games_by_date(date_str, limit=limit)
    return jsonify(games)


@app.route('/api/add-site', methods=['POST'])
def api_add_site():
    """添加新网站"""
    data = request.get_json()
    domain = data.get('domain', '').strip()

    if not domain:
        return jsonify({'error': 'Domain is required'}), 400

    domain = normalize_domain(domain)

    # 验证并添加
    success = validate_and_add_site(domain)

    if success:
        return jsonify({'success': True, 'domain': domain})
    else:
        return jsonify({'error': 'Failed to add site'}), 400


@app.route('/api/crawl-site/<int:site_id>', methods=['POST'])
def api_crawl_site(site_id):
    """手动触发单个网站爬取"""
    from database import get_active_sites
    sites = get_active_sites()
    site = next((s for s in sites if s['id'] == site_id), None)

    if not site:
        return jsonify({'error': 'Site not found'}), 404

    result = crawl_site(site['id'], site['domain'], site['sitemap_url'])
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5001, host='0.0.0.0')
