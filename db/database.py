"""
SQLite database layer.

Tables
------
news_items        – results from the news-mining module
stock_reports     – structured reports from the stock-analysis module
hot_topics        – daily hot-topic snapshots
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import config


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if they do not exist yet."""
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS news_items (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code  TEXT    NOT NULL,
                queried_at  TEXT    NOT NULL,
                sentiment   TEXT    NOT NULL,   -- positive / negative / neutral
                summary     TEXT    NOT NULL,
                citations   TEXT    NOT NULL    -- JSON array of URLs
            );

            CREATE TABLE IF NOT EXISTS stock_reports (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code  TEXT    NOT NULL,
                queried_at  TEXT    NOT NULL,
                financials  TEXT    NOT NULL,   -- earnings summary (text)
                ratings     TEXT    NOT NULL,   -- analyst rating changes (text)
                events      TEXT    NOT NULL,   -- major events (text)
                raw_content TEXT    NOT NULL,
                citations   TEXT    NOT NULL    -- JSON array of URLs
            );

            CREATE TABLE IF NOT EXISTS hot_topics (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                queried_at  TEXT    NOT NULL,
                keywords    TEXT    NOT NULL,   -- JSON array of strings
                sectors     TEXT    NOT NULL,   -- JSON array of strings
                summary     TEXT    NOT NULL,
                citations   TEXT    NOT NULL    -- JSON array of URLs
            );
            """
        )


# ── news_items ──────────────────────────────────────────────────────────────

def save_news_item(
    stock_code: str,
    sentiment: str,
    summary: str,
    citations: list[str],
) -> int:
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO news_items (stock_code, queried_at, sentiment, summary, citations)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                stock_code,
                datetime.now(timezone.utc).isoformat(),
                sentiment,
                summary,
                json.dumps(citations, ensure_ascii=False),
            ),
        )
        return cur.lastrowid  # type: ignore[return-value]


def get_news_items(
    stock_code: str | None = None,
    sentiment: str | None = None,
    limit: int = 50,
) -> list[dict]:
    sql = "SELECT * FROM news_items WHERE 1=1"
    params: list = []
    if stock_code:
        sql += " AND stock_code = ?"
        params.append(stock_code)
    if sentiment:
        sql += " AND sentiment = ?"
        params.append(sentiment)
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    with _connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


# ── stock_reports ────────────────────────────────────────────────────────────

def save_stock_report(
    stock_code: str,
    financials: str,
    ratings: str,
    events: str,
    raw_content: str,
    citations: list[str],
) -> int:
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO stock_reports
                (stock_code, queried_at, financials, ratings, events, raw_content, citations)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                stock_code,
                datetime.now(timezone.utc).isoformat(),
                financials,
                ratings,
                events,
                raw_content,
                json.dumps(citations, ensure_ascii=False),
            ),
        )
        return cur.lastrowid  # type: ignore[return-value]


def get_stock_reports(stock_code: str, limit: int = 10) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM stock_reports WHERE stock_code = ? ORDER BY id DESC LIMIT ?",
            (stock_code, limit),
        ).fetchall()
    return [dict(r) for r in rows]


# ── hot_topics ───────────────────────────────────────────────────────────────

def save_hot_topic(
    keywords: list[str],
    sectors: list[str],
    summary: str,
    citations: list[str],
) -> int:
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO hot_topics (queried_at, keywords, sectors, summary, citations)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                json.dumps(keywords, ensure_ascii=False),
                json.dumps(sectors, ensure_ascii=False),
                summary,
                json.dumps(citations, ensure_ascii=False),
            ),
        )
        return cur.lastrowid  # type: ignore[return-value]


def get_hot_topics(limit: int = 30) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM hot_topics ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]
