"""
CLI entry point for the trade analysis tool.

Usage
-----
# Start the scheduler (runs all jobs on configured intervals)
python main.py schedule

# Run a one-off news mining for a stock
python main.py news 600519 贵州茅台

# Run a one-off stock analysis
python main.py stock 600519 贵州茅台

# Run a one-off hot topic analysis
python main.py hot

# Show recent news from the database
python main.py show-news [--code 600519] [--sentiment positive] [--limit 10]

# Show recent stock reports
python main.py show-stock 600519 [--limit 5]

# Show recent hot topics
python main.py show-hot [--limit 7]
"""

from __future__ import annotations

import argparse
import json
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

from db import database
from modules import hot_topic, news_mining, stock_analysis


def _print_json(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_news(args: argparse.Namespace) -> None:
    database.init_db()
    result = news_mining.mine_news(args.code, args.name or "")
    _print_json(result)


def cmd_stock(args: argparse.Namespace) -> None:
    database.init_db()
    result = stock_analysis.analyze_stock(args.code, args.name or "")
    _print_json(result)


def cmd_hot(args: argparse.Namespace) -> None:
    database.init_db()
    result = hot_topic.analyze_hot_topics()
    _print_json(result)


def cmd_show_news(args: argparse.Namespace) -> None:
    database.init_db()
    rows = database.get_news_items(
        stock_code=args.code or None,
        sentiment=args.sentiment or None,
        limit=args.limit,
    )
    _print_json(rows)


def cmd_show_stock(args: argparse.Namespace) -> None:
    database.init_db()
    rows = database.get_stock_reports(args.code, limit=args.limit)
    _print_json(rows)


def cmd_show_hot(args: argparse.Namespace) -> None:
    database.init_db()
    rows = database.get_hot_topics(limit=args.limit)
    _print_json(rows)


def cmd_schedule(_args: argparse.Namespace) -> None:
    import scheduler
    scheduler.start()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trade",
        description="Perplexity-powered A-share news mining and analysis tool.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # news
    p_news = sub.add_parser("news", help="One-off news mining for a stock")
    p_news.add_argument("code", help="Stock code, e.g. 600519")
    p_news.add_argument("name", nargs="?", default="", help="Stock name (optional)")
    p_news.set_defaults(func=cmd_news)

    # stock
    p_stock = sub.add_parser("stock", help="One-off stock analysis")
    p_stock.add_argument("code", help="Stock code, e.g. 600519")
    p_stock.add_argument("name", nargs="?", default="", help="Stock name (optional)")
    p_stock.set_defaults(func=cmd_stock)

    # hot
    p_hot = sub.add_parser("hot", help="One-off hot topic analysis")
    p_hot.set_defaults(func=cmd_hot)

    # show-news
    p_sn = sub.add_parser("show-news", help="Show stored news items")
    p_sn.add_argument("--code", default="", help="Filter by stock code")
    p_sn.add_argument(
        "--sentiment",
        choices=["positive", "negative", "neutral"],
        default="",
        help="Filter by sentiment",
    )
    p_sn.add_argument("--limit", type=int, default=20)
    p_sn.set_defaults(func=cmd_show_news)

    # show-stock
    p_ss = sub.add_parser("show-stock", help="Show stored stock reports")
    p_ss.add_argument("code", help="Stock code")
    p_ss.add_argument("--limit", type=int, default=5)
    p_ss.set_defaults(func=cmd_show_stock)

    # show-hot
    p_sh = sub.add_parser("show-hot", help="Show stored hot topic snapshots")
    p_sh.add_argument("--limit", type=int, default=7)
    p_sh.set_defaults(func=cmd_show_hot)

    # schedule
    p_sched = sub.add_parser("schedule", help="Start the background scheduler")
    p_sched.set_defaults(func=cmd_schedule)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
