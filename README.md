# trade — Perplexity 驱动的 A 股新闻挖掘与分析工具

利用 [Perplexity Sonar API](https://docs.perplexity.ai/) 实时联网搜索，对 A 股市场进行：

- **新闻挖掘**：定期抓取个股/板块最新新闻，按正面/负面/中性分类存储
- **个股分析**：财报摘要、分析师评级变动、近期重大事件结构化报告
- **热点分析**：每日市场热点板块、涨停板概念、高频关键词提取

---

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入你的 Perplexity API key
```

`.env` 关键配置项：

| 变量 | 说明 | 默认值 |
|---|---|---|
| `PERPLEXITY_API_KEY` | Perplexity API 密钥 | （必填） |
| `PERPLEXITY_MODEL` | 使用的模型 | `sonar-pro` |
| `DB_PATH` | SQLite 数据库路径 | `trade.db` |
| `NEWS_INTERVAL_MINUTES` | 新闻挖掘间隔（分钟） | `60` |
| `STOCK_INTERVAL_MINUTES` | 个股分析间隔（分钟） | `240` |
| `HOT_TOPIC_INTERVAL_MINUTES` | 热点分析间隔（分钟） | `1440` |

---

## 使用方法

### 单次运行

```bash
# 新闻挖掘（指定股票代码和名称）
python main.py news 600519 贵州茅台

# 个股分析
python main.py stock 600519 贵州茅台

# 热点分析
python main.py hot
```

### 查询本地数据库

```bash
# 查看新闻（可按股票代码、情感过滤）
python main.py show-news --code 600519 --sentiment positive --limit 10

# 查看个股分析报告
python main.py show-stock 600519 --limit 5

# 查看热点快照
python main.py show-hot --limit 7
```

### 启动定时任务

```bash
python main.py schedule
```

调度器会按照 `.env` 中配置的间隔，自动对 `scheduler.py` 中 `WATCH_LIST` 定义的股票列表执行三类分析任务。

---

## 项目结构

```
trade/
├── config.py                  # 全局配置（读取 .env）
├── main.py                    # CLI 入口
├── scheduler.py               # APScheduler 定时任务
├── requirements.txt
├── .env.example
├── db/
│   └── database.py            # SQLite 数据层（建表、读写）
├── modules/
│   ├── news_mining.py         # 新闻挖掘模块
│   ├── stock_analysis.py      # 个股分析模块
│   └── hot_topic.py           # 热点分析模块
└── utils/
    └── perplexity_client.py   # Perplexity API 封装
```

---

## 数据存储

所有结果存入本地 SQLite（`trade.db`）：

| 表 | 内容 |
|---|---|
| `news_items` | 个股新闻摘要 + 情感标签 + 来源引用 |
| `stock_reports` | 财报摘要、评级变动、重大事件 |
| `hot_topics` | 热点关键词、板块方向、摘要 |
