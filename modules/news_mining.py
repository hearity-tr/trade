"""
News Mining Module
==================
Queries Perplexity for the latest news about a given stock or sector,
classifies the result by sentiment (positive / negative / neutral),
and persists the data to SQLite.
"""

from __future__ import annotations

import logging
import re

from db import database
from utils import perplexity_client

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "你是一位专业的A股市场分析师，擅长从新闻中提取关键信息并判断市场情绪。"
    "请用简洁的中文回答，重点突出对股价可能产生影响的信息。"
)


def _detect_sentiment(text: str) -> str:
    """
    Heuristic sentiment detection based on keyword frequency.
    Returns 'positive', 'negative', or 'neutral'.
    """
    positive_words = [
        "利好", "上涨", "涨停", "突破", "增长", "盈利", "超预期",
        "扩张", "回购", "分红", "提升", "新高", "强劲", "看好",
    ]
    negative_words = [
        "利空", "下跌", "跌停", "亏损", "下滑", "减少", "不及预期",
        "收缩", "减持", "风险", "警示", "下降", "疲软", "看空",
    ]

    pos_count = sum(text.count(w) for w in positive_words)
    neg_count = sum(text.count(w) for w in negative_words)

    if pos_count > neg_count:
        return "positive"
    if neg_count > pos_count:
        return "negative"
    return "neutral"


def mine_news(stock_code: str, stock_name: str = "") -> dict:
    """
    Fetch and store the latest news for *stock_code*.

    Parameters
    ----------
    stock_code : str
        A-share stock code, e.g. ``"600519"``.
    stock_name : str
        Optional human-readable name appended to the query for clarity.

    Returns
    -------
    dict
        Keys: ``stock_code``, ``sentiment``, ``summary``, ``citations``, ``db_id``.
    """
    label = f"{stock_name}（{stock_code}）" if stock_name else stock_code
    prompt = (
        f"请搜索并总结关于{label}的最新新闻（最近48小时内），"
        "包括：重大公告、行业动态、机构观点、市场情绪。"
        "最后给出一个整体情绪判断：利好（positive）、利空（negative）或中性（neutral）。"
        "请在回答末尾单独一行写上情绪标签，格式为「情绪：positive」或「情绪：negative」或「情绪：neutral」。"
    )

    logger.info("Mining news for %s …", label)
    result = perplexity_client.query(prompt, system=_SYSTEM_PROMPT)
    content: str = result["content"]
    citations: list[str] = result["citations"]

    # Try to extract the explicit sentiment tag first
    match = re.search(r"情绪[：:]\s*(positive|negative|neutral)", content, re.IGNORECASE)
    if match:
        sentiment = match.group(1).lower()
    else:
        sentiment = _detect_sentiment(content)

    db_id = database.save_news_item(
        stock_code=stock_code,
        sentiment=sentiment,
        summary=content,
        citations=citations,
    )

    logger.info("Saved news item id=%s for %s (sentiment=%s)", db_id, label, sentiment)
    return {
        "stock_code": stock_code,
        "sentiment": sentiment,
        "summary": content,
        "citations": citations,
        "db_id": db_id,
    }


def mine_news_batch(stocks: list[tuple[str, str]]) -> list[dict]:
    """
    Run :func:`mine_news` for a list of ``(code, name)`` tuples.
    Errors for individual stocks are logged but do not abort the batch.
    """
    results = []
    for code, name in stocks:
        try:
            results.append(mine_news(code, name))
        except Exception:
            logger.exception("Failed to mine news for %s", code)
    return results
