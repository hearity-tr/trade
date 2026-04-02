"""
APScheduler-based scheduler.
Runs the three analysis jobs at configurable intervals (set via .env).
"""

from __future__ import annotations

import logging

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger

import config
from db import database
from modules import hot_topic, news_mining, stock_analysis

logger = logging.getLogger(__name__)

# Watch-list: list of (code, name) tuples
WATCH_LIST: list[tuple[str, str]] = [
    ("600519", "贵州茅台"),
    ("000858", "五粮液"),
    ("300750", "宁德时代"),
    ("601318", "中国平安"),
    ("600036", "招商银行"),
]


def job_news_mining() -> None:
    logger.info("=== [Scheduler] News mining job started ===")
    news_mining.mine_news_batch(WATCH_LIST)
    logger.info("=== [Scheduler] News mining job finished ===")


def job_stock_analysis() -> None:
    logger.info("=== [Scheduler] Stock analysis job started ===")
    stock_analysis.analyze_stocks_batch(WATCH_LIST)
    logger.info("=== [Scheduler] Stock analysis job finished ===")


def job_hot_topics() -> None:
    logger.info("=== [Scheduler] Hot topic job started ===")
    hot_topic.analyze_hot_topics()
    logger.info("=== [Scheduler] Hot topic job finished ===")


def start() -> None:
    """Initialise DB, schedule jobs, and block until interrupted."""
    database.init_db()

    scheduler = BlockingScheduler(timezone="Asia/Shanghai")

    scheduler.add_job(
        job_news_mining,
        trigger=IntervalTrigger(minutes=config.NEWS_INTERVAL_MINUTES),
        id="news_mining",
        name="新闻挖掘",
        replace_existing=True,
        misfire_grace_time=120,
    )
    scheduler.add_job(
        job_stock_analysis,
        trigger=IntervalTrigger(minutes=config.STOCK_INTERVAL_MINUTES),
        id="stock_analysis",
        name="个股分析",
        replace_existing=True,
        misfire_grace_time=120,
    )
    scheduler.add_job(
        job_hot_topics,
        trigger=IntervalTrigger(minutes=config.HOT_TOPIC_INTERVAL_MINUTES),
        id="hot_topics",
        name="热点分析",
        replace_existing=True,
        misfire_grace_time=120,
    )

    logger.info(
        "Scheduler started — news every %dm, stock every %dm, hot-topic every %dm",
        config.NEWS_INTERVAL_MINUTES,
        config.STOCK_INTERVAL_MINUTES,
        config.HOT_TOPIC_INTERVAL_MINUTES,
    )
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")
