# Sitemap Monitor - 每日新增游戏追踪

## ✅ 已实现功能

### 1. 今日新增游戏突出显示

**Dashboard (主页)**:
- 新增 "New Today" 统计卡片（绿色显示）
- 单独展示 "Today's New Games" 区块
- 自动每 30 秒刷新数据

**Games 页面**:
- 默认显示今日新增游戏
- 快速切换：Today | Yesterday | Last 7 Days | All Games
- 今日新增游戏带有绿色 "NEW" 徽章和边框高亮

### 2. 按日期筛选

在 `/games` 页面，你可以：
- 点击 "Today" 查看今天新增的游戏
- 点击 "Yesterday" 查看昨天新增的游戏
- 点击 "Last 7 Days" 查看最近 7 天的游戏
- 使用日期选择器选择特定日期

### 3. API 端点

| 端点 | 说明 |
|------|------|
| `GET /api/stats` | 获取统计（包含 new_today, new_yesterday） |
| `GET /api/today-games` | 获取今日新增游戏 |
| `GET /api/games-by-date?date=2026-03-11` | 获取指定日期游戏 |
| `GET /api/daily-stats?days=30` | 获取每日新增统计（图表数据） |

---

## 📋 使用场景

### 场景 1：查看今天 sitemap 更新了哪些游戏

1. 访问 http://localhost:5001
2. 在首页查看 "New Today" 数字
3. 滚动查看 "Today's New Games" 列表
4. 或访问 http://localhost:5001/games 查看完整列表

### 场景 2：查看昨天新增的游戏

1. 访问 http://localhost:5001/games
2. 点击 "Yesterday" 按钮

### 场景 3：查看特定日期的游戏

1. 访问 http://localhost:5001/games
2. 使用日期选择器选择日期
3. 自动加载该日期的游戏

### 场景 4：分析增长趋势

```bash
# 获取最近 30 天每日新增数据
curl http://localhost:5001/api/daily-stats?days=30
```

---

## 🔄 工作流程

```
定时爬虫 (每 6 小时)
    ↓
抓取监控网站的 sitemap
    ↓
对比之前记录
    ↓
发现新游戏 → first_seen_at = 当前时间
    ↓
存入数据库
    ↓
Web 界面自动显示为 "今日新增"
```

---

## 📊 数据说明

**first_seen_at**: 游戏首次被发现的时间
- 日期格式：`2026-03-11 09:08:41`
- 按此时间判断是否为"今日新增"

**last_seen_at**: 游戏最近一次被确认存在的时间
- 每次爬取都会更新
- 用于判断游戏是否仍然可用

---

## 🎯 下一步优化建议

1. **邮件通知** - 每日新增游戏摘要
2. **RSS 订阅** - 订阅新游戏动态
3. **图表可视化** - 每日新增趋势图
4. **游戏去重** - 识别不同站的同一游戏
5. **分类标签** - 按游戏类型分类

---

## 访问方式

- **Dashboard**: http://localhost:5001
- **Games 页面**: http://localhost:5001/games
- **Sites 页面**: http://localhost:5001/sites
