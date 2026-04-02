"""
Global configuration — values are loaded from environment / .env file.
"""

import os
from dotenv import load_dotenv

load_dotenv()

PERPLEXITY_API_KEY: str = os.environ.get("PERPLEXITY_API_KEY", "")
PERPLEXITY_MODEL: str = os.environ.get("PERPLEXITY_MODEL", "sonar-pro")
PERPLEXITY_BASE_URL: str = "https://api.perplexity.ai"

DB_PATH: str = os.environ.get("DB_PATH", "trade.db")

NEWS_INTERVAL_MINUTES: int = int(os.environ.get("NEWS_INTERVAL_MINUTES", "60"))
STOCK_INTERVAL_MINUTES: int = int(os.environ.get("STOCK_INTERVAL_MINUTES", "240"))
HOT_TOPIC_INTERVAL_MINUTES: int = int(os.environ.get("HOT_TOPIC_INTERVAL_MINUTES", "1440"))

# Default watch-list used by the scheduler; can be overridden in .env
DEFAULT_STOCKS: list[str] = [
    "600519",  # 贵州茅台
    "000858",  # 五粮液
    "300750",  # 宁德时代
    "601318",  # 中国平安
    "600036",  # 招商银行
]
