"""
Hot Topic Analysis Module
=========================
Queries Perplexity for the day's market hot topics:
  - 涨停板概念 (limit-up concept stocks)
  - 热点板块方向 (hot sector directions)
Extracts high-frequency keywords and sector names,
then persists a snapshot to SQLite.
"""

from __future__ import annotations

import json
import logging
import re

from db import database
from utils import perplexity_client

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "你是一位专注于A股市场热点的分析师，擅长识别每日市场主线和题材方向。"
    "请用简洁的中文输出，并确保以 JSON 代码块输出关键词和板块列表。"
)


def _extract_json_list(text: str, key: str) -> list[str]:
    """
    Look for a JSON block in *text* and extract the list at *key*.
    Falls back to an empty list if parsing fails.
    """
    # Find a fenced JSON code block
    match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(1))
            value = data.get(key, [])
            if isinstance(value, list):
                return [str(v) for v in value]
        except json.JSONDecodeError:
            pass

    # Fallback: search for an inline JSON object
    match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            value = data.get(key, [])
            if isinstance(value, list):
                return [str(v) for v in value]
        except json.JSONDecodeError:
            pass

    return []


def analyze_hot_topics() -> dict:
    """
    Fetch today's market hot topics from Perplexity and store in SQLite.

    Returns
    -------
    dict
        Keys: ``keywords``, ``sectors``, ``summary``, ``citations``, ``db_id``.
    """
    prompt = (
        "请分析今日A股市场（如果今天是非交易日则分析最近一个交易日）的热点情况，包括：\n"
        "1. 今日涨停板概念（涨停板题材方向）\n"
        "2. 市场主线板块及其逻辑\n"
        "3. 资金流向特征\n\n"
        "请在回答末尾输出如下格式的 JSON 代码块（仅输出此块，不要额外说明）：\n"
        "```json\n"
        '{"keywords": ["关键词1", "关键词2", ...], "sectors": ["板块1", "板块2", ...]}\n'
        "```"
    )

    logger.info("Fetching hot topic analysis …")
    result = perplexity_client.query(prompt, system=_SYSTEM_PROMPT)
    content: str = result["content"]
    citations: list[str] = result["citations"]

    keywords = _extract_json_list(content, "keywords")
    sectors = _extract_json_list(content, "sectors")

    # Remove the JSON block from the summary text
    summary = re.sub(r"```json.*?```", "", content, flags=re.DOTALL).strip()

    db_id = database.save_hot_topic(
        keywords=keywords,
        sectors=sectors,
        summary=summary,
        citations=citations,
    )

    logger.info(
        "Saved hot topic snapshot id=%s — %d keywords, %d sectors",
        db_id,
        len(keywords),
        len(sectors),
    )
    return {
        "keywords": keywords,
        "sectors": sectors,
        "summary": summary,
        "citations": citations,
        "db_id": db_id,
    }
