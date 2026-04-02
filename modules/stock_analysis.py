"""
Stock Analysis Module
=====================
Queries Perplexity for a structured analysis of a given stock:
  - Financial results summary (latest earnings)
  - Analyst rating changes
  - Recent major events
Results are parsed into separate sections and stored in SQLite.
"""

from __future__ import annotations

import logging
import re

from db import database
from utils import perplexity_client

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "你是一位资深A股研究员，熟悉上市公司基本面分析。"
    "请用结构化的中文输出分析报告，各部分之间用「===」分隔。"
)

_SECTION_FINANCIALS = "财报摘要"
_SECTION_RATINGS = "分析师评级"
_SECTION_EVENTS = "近期重大事件"


def _extract_section(text: str, section_name: str) -> str:
    """Extract a named section delimited by ``===`` lines."""
    pattern = rf"(?:^|\n){re.escape(section_name)}[^\n]*\n(.*?)(?=\n===|\Z)"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else ""


def analyze_stock(stock_code: str, stock_name: str = "") -> dict:
    """
    Fetch and store a structured analysis report for *stock_code*.

    Parameters
    ----------
    stock_code : str
        A-share stock code, e.g. ``"600519"``.
    stock_name : str
        Optional human-readable name.

    Returns
    -------
    dict
        Keys: ``stock_code``, ``financials``, ``ratings``, ``events``,
        ``raw_content``, ``citations``, ``db_id``.
    """
    label = f"{stock_name}（{stock_code}）" if stock_name else stock_code
    prompt = (
        f"请对{label}进行全面分析，按以下三个部分分别输出，"
        "每部分标题单独一行，标题行前后各加「===」，例如：\n"
        "===\n财报摘要\n===\n（内容）\n"
        "===\n分析师评级\n===\n（内容）\n"
        "===\n近期重大事件\n===\n（内容）\n\n"
        "要求：\n"
        f"1. 财报摘要：最新一期（或近两期）财报的营收、净利润、同比变化。\n"
        f"2. 分析师评级：近3个月内机构评级变动、目标价区间。\n"
        f"3. 近期重大事件：影响股价的公告、政策、行业动态（最近30天）。"
    )

    logger.info("Analyzing stock %s …", label)
    result = perplexity_client.query(prompt, system=_SYSTEM_PROMPT)
    content: str = result["content"]
    citations: list[str] = result["citations"]

    financials = _extract_section(content, _SECTION_FINANCIALS)
    ratings = _extract_section(content, _SECTION_RATINGS)
    events = _extract_section(content, _SECTION_EVENTS)

    # Fallback: use the whole content for each section if parsing failed
    if not any([financials, ratings, events]):
        financials = ratings = events = content

    db_id = database.save_stock_report(
        stock_code=stock_code,
        financials=financials,
        ratings=ratings,
        events=events,
        raw_content=content,
        citations=citations,
    )

    logger.info("Saved stock report id=%s for %s", db_id, label)
    return {
        "stock_code": stock_code,
        "financials": financials,
        "ratings": ratings,
        "events": events,
        "raw_content": content,
        "citations": citations,
        "db_id": db_id,
    }


def analyze_stocks_batch(stocks: list[tuple[str, str]]) -> list[dict]:
    """
    Run :func:`analyze_stock` for a list of ``(code, name)`` tuples.
    Errors for individual stocks are logged but do not abort the batch.
    """
    results = []
    for code, name in stocks:
        try:
            results.append(analyze_stock(code, name))
        except Exception:
            logger.exception("Failed to analyze stock %s", code)
    return results
