# 🎮 Sitemap Monitor

一个自我扩展的 sitemap 监控系统，自动发现游戏网站并追踪每日新增游戏。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ 功能特点

- 🎯 **自动发现** - 从种子网站开始，滚雪球式发现更多游戏站
- 📊 **实时监控** - 定期爬取监控网站的 sitemap
- 🆕 **每日追踪** - 突出显示每日新增的游戏
- 🎮 **游戏提炼** - 从 URL 中自动提取游戏名称
- 🌐 **Web 界面** - 深色模式仪表盘，支持按日期筛选

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行爬虫

```bash
# 运行一次完整爬取
python main.py

# 后台持续运行（每 6 小时自动爬取）
python main.py --daemon
```

### 启动 Web 界面

```bash
python main.py --web
```

访问 http://localhost:5001

## 📖 使用说明

### 查看每日新增游戏

1. 访问 Dashboard: http://localhost:5001
2. 查看 "New Today" 统计卡片
3. 或访问 Games 页面查看完整列表

### 按日期筛选游戏

1. 访问 http://localhost:5001/games
2. 使用快速按钮：Today / Yesterday / Last 7 Days
3. 或使用日期选择器选择特定日期

### 添加监控网站

在 Dashboard 的输入框中输入域名（如 `example.com`），点击 Add 即可。

## 📁 项目结构

```
sitemap-monitor/
├── main.py           # 主入口
├── config.py         # 配置（种子网站、爬取间隔等）
├── database.py       # 数据库操作
├── crawler.py        # sitemap 爬取
├── extractor.py      # 游戏名称提取
├── discovery.py      # 新站发现（滚雪球）
├── processor.py      # 核心处理逻辑
├── scheduler.py      # 定时任务
└── web/
    ├── app.py        # Flask 应用
    └── templates/    # HTML 模板
```

## 🔌 API 接口

| 接口 | 说明 |
|------|------|
| `GET /api/stats` | 获取统计信息 |
| `GET /api/sites` | 获取网站列表 |
| `GET /api/games` | 获取游戏列表 |
| `GET /api/today-games` | 今日新增游戏 |
| `GET /api/games-by-date?date=2026-03-11` | 指定日期游戏 |
| `GET /api/daily-stats?days=30` | 每日新增趋势 |
| `POST /api/add-site` | 添加新网站 |

## ⚙️ 配置

编辑 `config.py` 修改配置：

```python
# 种子网站列表
SEED_SITES = [
    "poki.com",
    "crazygames.com",
    "y8.com",
]

# 爬取间隔（小时）
CRAWL_INTERVAL = 6
```

## 🔄 工作原理

```
种子网站 → 抓取 sitemap → 提取外部链接 → 识别游戏站 → 加入监控
                ↓
           定期爬取 → 对比发现新游戏 → 记录发现时间
                ↓
           Web 界面展示（按日期筛选）
```

## 📝 使用示例

```bash
# 查看帮助
python main.py --help

# 初始化并运行一次爬取
python main.py

# 后台持续运行
python main.py --daemon

# 启动 Web 界面
python main.py --web
```

## ⚠️ 注意事项

- 请遵守目标网站的 `robots.txt` 协议
- 建议设置合理的爬取间隔，避免对目标服务器造成压力
- 首次运行可能需要较长时间

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
