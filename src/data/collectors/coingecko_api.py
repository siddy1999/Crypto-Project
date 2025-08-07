"""
CoinGecko API Data Collector

This module provides a robust interface for collecting cryptocurrency data
from the CoinGecko API with proper error handling, rate limiting, and retry logic.

Author: Siddhant K, UCLA Anderson MFE
"""

import requests
import pandas as pd
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from retrying import retry
import sys
import os

# Add the project root to the path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from config.settings import (
    COINGECKO_API_BASE_URL,
    COINGECKO_RATE_LIMIT,
    COINGECKO_RETRY_ATTEMPTS,
    COINGECKO_RETRY_DELAY,
    RATE_LIMIT_DELAY,
    RAW_DATA_DIR,
    get_raw_data_filename
)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CoinGeckoAPICollector:
    """
    A robust collector for cryptocurrency data from CoinGecko API.
    
    This class handles data collection with proper error handling,
    rate limiting, and retry logic to ensure reliable data retrieval.
    
    Attributes:
        base_url (str): Base URL for CoinGecko API
        session (requests.Session): HTTP session for API calls
        rate_limit_delay (float): Delay between API calls to respect rate limits
    """
    
    def __init__(self, rate_limit_delay: float = RATE_LIMIT_DELAY):
        """
        Initialize the CoinGecko API collector.
        
        Args:
            rate_limit_delay (float): Delay between API calls in seconds
        """
        self.base_url = COINGECKO_API_BASE_URL
        self.session = requests.Session()
        self.rate_limit_delay = rate_limit_delay
        
        # Set up session headers
        self.session.headers.update({
            'User-Agent': 'CryptoResearchProject/1.0 (UCLA Anderson MFE)',
            'Accept': 'application/json'
        })
        
        logger.info("CoinGecko API Collector initialized")
    
    @retry(
        stop_max_attempt_number=COINGECKO_RETRY_ATTEMPTS,
        wait_fixed=COINGECKO_RETRY_DELAY * 1000,
        retry_on_exception=lambda e: isinstance(e, (requests.RequestException, ValueError))
    )
    def _make_api_request(self, endpoint: str, params: Dict = None) -> Dict:
        """
        Make a robust API request with retry logic.
        
        Args:
            endpoint (str): API endpoint to call
            params (Dict): Query parameters for the request
            
        Returns:
            Dict: JSON response from the API
            
        Raises:
            requests.RequestException: If the API request fails after retries
            ValueError: If the response is invalid
        """
        url = f"{self.base_url}/{endpoint}"
        
        try:
            logger.debug(f"Making API request to: {url}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            # Add delay to respect rate limits
            time.sleep(self.rate_limit_delay)
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid response format: {e}")
            raise
    
    def get_coin_id(self, symbol: str) -> str:
        """
        Get the CoinGecko coin ID for a given symbol.
        
        Args:
            symbol (str): Cryptocurrency symbol (e.g., 'BTC', 'ETH')
            
        Returns:
            str: CoinGecko coin ID
            
        Raises:
            ValueError: If the symbol is not found
        """
        try:
            # Get list of all coins
            response = self._make_api_request("coins/list")
            
            # Find the coin by symbol
            for coin in response:
                if coin['symbol'].upper() == symbol.upper():
                    return coin['id']
            
            raise ValueError(f"Symbol {symbol} not found in CoinGecko")
            
        except Exception as e:
            logger.error(f"Error getting coin ID for {symbol}: {e}")
            raise
    
    def get_historical_data(
        self, 
        coin_id: str, 
        start_date: datetime, 
        end_date: datetime,
        currency: str = "usd"
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data for a cryptocurrency.
        
        Args:
            coin_id (str): CoinGecko coin ID
            start_date (datetime): Start date for data collection
            end_date (datetime): End date for data collection
            currency (str): Currency for price data (default: 'usd')
            
        Returns:
            pd.DataFrame: Historical OHLCV data with columns:
                - date: Date
                - open: Opening price
                - high: Highest price
                - low: Lowest price
                - close: Closing price
                - volume: Trading volume
                - market_cap: Market capitalization
        """
        try:
            logger.info(f"Fetching historical data for {coin_id} from {start_date} to {end_date}")
            
            # Convert dates to Unix timestamps
            start_timestamp = int(start_date.timestamp())
            end_timestamp = int(end_date.timestamp())
            
            # Make API request
            params = {
                'vs_currency': currency,
                'from': start_timestamp,
                'to': end_timestamp
            }
            
            response = self._make_api_request(f"coins/{coin_id}/market_chart/range", params)
            
            # Extract price and volume data
            prices = response.get('prices', [])
            volumes = response.get('total_volumes', [])
            market_caps = response.get('market_caps', [])
            
            # Create DataFrame
            data = []
            for i, (timestamp, price) in enumerate(prices):
                date = datetime.fromtimestamp(timestamp / 1000)
                
                # Find corresponding volume and market cap
                volume = volumes[i][1] if i < len(volumes) else 0
                market_cap = market_caps[i][1] if i < len(market_caps) else 0
                
                data.append({
                    'date': date,
                    'close': price,
                    'volume': volume,
                    'market_cap': market_cap
                })
            
            df = pd.DataFrame(data)
            
            # Add OHLC data (using close price as approximation for now)
            # Note: CoinGecko doesn't provide OHLC in range endpoint, so we use close price
            df['open'] = df['close'].shift(1)
            df['high'] = df['close']  # Approximation
            df['low'] = df['close']   # Approximation
            
            # Clean up the data
            df = df.dropna()
            df = df.sort_values('date')
            df = df.reset_index(drop=True)
            
            logger.info(f"Successfully fetched {len(df)} data points for {coin_id}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {coin_id}: {e}")
            raise
    
    def get_detailed_ohlcv(
        self, 
        coin_id: str, 
        days: int = "max",
        currency: str = "usd"
    ) -> pd.DataFrame:
        """
        Fetch detailed OHLCV data using the daily endpoint.
        
        Args:
            coin_id (str): CoinGecko coin ID
            days (int or str): Number of days or "max" for full history
            currency (str): Currency for price data
            
        Returns:
            pd.DataFrame: Detailed OHLCV data
        """
        try:
            logger.info(f"Fetching detailed OHLCV data for {coin_id} for {days} days")
            
            params = {
                'vs_currency': currency,
                'days': days
            }
            
            response = self._make_api_request(f"coins/{coin_id}/ohlc", params)
            
            # Convert to DataFrame
            data = []
            for item in response:
                date = datetime.fromtimestamp(item[0] / 1000)
                data.append({
                    'date': date,
                    'open': item[1],
                    'high': item[2],
                    'low': item[3],
                    'close': item[4]
                })
            
            df = pd.DataFrame(data)
            df = df.sort_values('date')
            df = df.reset_index(drop=True)
            
            logger.info(f"Successfully fetched {len(df)} OHLCV data points for {coin_id}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching detailed OHLCV data for {coin_id}: {e}")
            raise
    
    def save_data_to_csv(self, df: pd.DataFrame, symbol: str, start_date: datetime, end_date: datetime) -> str:
        """
        Save collected data to CSV file.
        
        Args:
            df (pd.DataFrame): Data to save
            symbol (str): Cryptocurrency symbol
            start_date (datetime): Start date of data collection
            end_date (datetime): End date of data collection
            
        Returns:
            str: Path to the saved CSV file
        """
        try:
            filename = get_raw_data_filename(symbol, start_date, end_date)
            filepath = os.path.join(RAW_DATA_DIR, filename)
            
            df.to_csv(filepath, index=False)
            logger.info(f"Data saved to {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving data to CSV: {e}")
            raise
    
    def collect_crypto_data(
        self, 
        symbols: List[str], 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, pd.DataFrame]:
        """
        Collect historical data for multiple cryptocurrencies.
        
        Args:
            symbols (List[str]): List of cryptocurrency symbols
            start_date (datetime): Start date for data collection
            end_date (datetime): End date for data collection
            
        Returns:
            Dict[str, pd.DataFrame]: Dictionary mapping symbols to their data
        """
        collected_data = {}
        
        for symbol in symbols:
            try:
                logger.info(f"Collecting data for {symbol}")
                
                # Get coin ID
                coin_id = self.get_coin_id(symbol)
                
                # Fetch historical data
                df = self.get_historical_data(coin_id, start_date, end_date)
                
                # Save to CSV
                csv_path = self.save_data_to_csv(df, symbol, start_date, end_date)
                
                collected_data[symbol] = df
                
                logger.info(f"Successfully collected data for {symbol}: {len(df)} records")
                
            except Exception as e:
                logger.error(f"Failed to collect data for {symbol}: {e}")
                continue
        
        return collected_data


def main():
    """
    Main function to demonstrate the CoinGecko API collector.
    """
    from config.settings import (
        CRYPTO_SYMBOLS,
        FULL_HISTORY_SYMBOLS,
        FIVE_YEAR_SYMBOLS,
        START_DATE_FULL,
        START_DATE_FIVE_YEAR,
        END_DATE
    )
    
    # Initialize collector
    collector = CoinGeckoAPICollector()
    
    # Collect full history data for BTC and ETH
    logger.info("Collecting full history data for BTC and ETH")
    full_history_data = collector.collect_crypto_data(
        symbols=["BTC", "ETH"],
        start_date=START_DATE_FULL,
        end_date=END_DATE
    )
    
    # Collect 5-year data for other cryptocurrencies
    logger.info("Collecting 5-year data for other cryptocurrencies")
    five_year_data = collector.collect_crypto_data(
        symbols=["SOL", "XRP", "ADA", "DOT", "LINK", "LTC"],
        start_date=START_DATE_FIVE_YEAR,
        end_date=END_DATE
    )
    
    # Combine all data
    all_data = {**full_history_data, **five_year_data}
    
    logger.info(f"Data collection completed. Collected data for {len(all_data)} cryptocurrencies")
    
    return all_data


if __name__ == "__main__":
    main() 