"""
Configuration settings for the Crypto Research Project.

This module contains all configuration parameters including API endpoints,
data collection settings, analysis parameters, and file paths.
"""

import os
from datetime import datetime, timedelta
from typing import List, Dict, Any

# =============================================================================
# API Configuration
# =============================================================================

# CoinGecko API Settings
COINGECKO_API_BASE_URL = "https://api.coingecko.com/api/v3"
COINGECKO_RATE_LIMIT = 50  # calls per minute
COINGECKO_RETRY_ATTEMPTS = 3
COINGECKO_RETRY_DELAY = 60  # seconds

# yFinance Settings
YFINANCE_TIMEOUT = 30
YFINANCE_RETRY_ATTEMPTS = 3

# =============================================================================
# Data Collection Settings
# =============================================================================

# Cryptocurrencies to analyze
CRYPTO_SYMBOLS = {
    "bitcoin": "BTC",
    "ethereum": "ETH", 
    "solana": "SOL",
    "ripple": "XRP",
    "cardano": "ADA",
    "polkadot": "DOT",
    "chainlink": "LINK",
    "litecoin": "LTC"
}

# Data collection periods
FULL_HISTORY_SYMBOLS = ["bitcoin", "ethereum"]  # Get full history for these
FIVE_YEAR_SYMBOLS = ["solana", "ripple", "cardano", "polkadot", "chainlink", "litecoin"]

# Date ranges
END_DATE = datetime.now()
START_DATE_FULL = datetime(2010, 1, 1)  # For BTC/ETH full history
START_DATE_FIVE_YEAR = END_DATE - timedelta(days=5*365)  # 5 years ago

# =============================================================================
# Analysis Parameters
# =============================================================================

# Volatility calculation windows
VOLATILITY_WINDOWS = {
    "weekly": 7,
    "monthly": 30,
    "quarterly": 90
}

# Annualization factor (252 trading days per year)
ANNUALIZATION_FACTOR = 252

# Outlier detection parameters
OUTLIER_THRESHOLD = 3.0  # Standard deviations for outlier detection
EXTREME_OUTLIER_THRESHOLD = 5.0  # For extreme events

# =============================================================================
# File Paths and Storage
# =============================================================================

# Base directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
PLOTS_DIR = os.path.join(BASE_DIR, "plots")

# Ensure directories exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, REPORTS_DIR, PLOTS_DIR]:
    os.makedirs(directory, exist_ok=True)

# File naming conventions
def get_raw_data_filename(symbol: str, start_date: datetime, end_date: datetime) -> str:
    """Generate filename for raw data files."""
    return f"{symbol}_raw_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv"

def get_processed_data_filename(symbol: str, analysis_type: str) -> str:
    """Generate filename for processed data files."""
    return f"{symbol}_{analysis_type}_{datetime.now().strftime('%Y%m%d')}.csv"

# =============================================================================
# Visualization Settings
# =============================================================================

# Plot styling
PLOT_STYLE = "seaborn-v0_8"
FIGURE_SIZE = (12, 8)
DPI = 300

# Color scheme for different cryptocurrencies
CRYPTO_COLORS = {
    "BTC": "#F7931A",  # Bitcoin orange
    "ETH": "#627EEA",  # Ethereum blue
    "SOL": "#14F195",  # Solana green
    "XRP": "#23292F",  # Ripple black
    "ADA": "#0033AD",  # Cardano blue
    "DOT": "#E6007A",  # Polkadot pink
    "LINK": "#2A5ADA", # Chainlink blue
    "LTC": "#BFBBBB"   # Litecoin silver
}

# =============================================================================
# BTC Halving Events (for visualization)
# =============================================================================

BTC_HALVING_EVENTS = [
    {"date": "2012-11-28", "block": 210000, "reward": 50},
    {"date": "2016-07-09", "block": 420000, "reward": 25},
    {"date": "2020-05-11", "block": 630000, "reward": 12.5},
    {"date": "2024-04-20", "block": 840000, "reward": 6.25}
]

# =============================================================================
# Logging Configuration
# =============================================================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = os.path.join(BASE_DIR, "crypto_research.log")

# =============================================================================
# Database Configuration
# =============================================================================

DATABASE_PATH = os.path.join(DATA_DIR, "crypto_research.db")
DATABASE_TABLES = {
    "raw_data": "raw_crypto_data",
    "processed_data": "processed_crypto_data",
    "volatility_data": "volatility_metrics",
    "returns_data": "returns_metrics"
}

# =============================================================================
# Error Handling and Retry Logic
# =============================================================================

MAX_RETRIES = 3
RETRY_DELAY = 1  # seconds
BACKOFF_FACTOR = 2

# API rate limiting
RATE_LIMIT_DELAY = 1.2  # seconds between API calls 