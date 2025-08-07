"""
Part 1 Complete: Historical Crypto Time Series Analysis
Top 20 L1 Tokens - 5-Year Historical Analysis
Complete notebook-friendly version with data collection, analysis, and visualization.

Author: Siddhant K, UCLA Anderson MFE
"""

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import time
import logging
import os
import glob
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set style for better looking plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# Settings
SLEEP_BETWEEN_CALLS = 1.0  # seconds
MAX_RETRIES = 3

# Top 20 L1 tokens by volume (as of 2024) - yFinance symbols
TOP_20_L1_TOKENS = {
    "BTC-USD": "BTC",
    "ETH-USD": "ETH", 
    "SOL-USD": "SOL",
    "XRP-USD": "XRP",
    "ADA-USD": "ADA",
    "AVAX-USD": "AVAX",
    "MATIC-USD": "MATIC",
    "DOT-USD": "DOT",
    "LINK-USD": "LINK",
    "LTC-USD": "LTC",
    "UNI-USD": "UNI",
    "ATOM-USD": "ATOM",
    "XLM-USD": "XLM",
    "ALGO-USD": "ALGO",
    "VET-USD": "VET",
    "FIL-USD": "FIL",
    "TRX-USD": "TRX",
    "NEAR-USD": "NEAR",
    "ICP-USD": "ICP",
    "APT-USD": "APT"
}

# Calculate date range (5 years ago)
END_DATE = datetime.now()
START_DATE = END_DATE - timedelta(days=5*365)  # 5 years

# BTC Halving events
BTC_HALVING_EVENTS = [
    {"date": "2012-11-28", "block": 210000, "reward": 50},
    {"date": "2016-07-09", "block": 420000, "reward": 25},
    {"date": "2020-05-11", "block": 630000, "reward": 12.5},
    {"date": "2024-04-20", "block": 840000, "reward": 6.25}
]


def get_historical_data_yf(symbol: str, start_date: datetime, end_date: datetime, max_retries: int = MAX_RETRIES) -> pd.DataFrame:
    """
    Get historical data using yFinance with retry logic.
    
    Args:
        symbol: yFinance symbol (e.g., 'BTC-USD')
        start_date: Start date for data collection
        end_date: End date for data collection
        max_retries: Maximum number of retry attempts
        
    Returns:
        DataFrame with historical data or None if failed
    """
    for attempt in range(max_retries):
        try:
            logger.info(f"Fetching {symbol} (attempt {attempt + 1}/{max_retries})")
            
            # Use yFinance to get data
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=start_date, end=end_date, interval="1d")
            
            if df.empty:
                raise ValueError("No data received")
            
            # Rename columns to match our expected format
            df = df.rename(columns={
                'Open': 'open',
                'High': 'high', 
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            })
            
            # Add price column (same as close)
            df['price'] = df['close']
            
            # Add market cap (approximation - would need additional API call for exact)
            df['market_cap'] = df['close'] * df['volume'] * 0.1  # Rough approximation
            
            # Clean up data
            df = df.dropna()
            df = df.sort_index()
            
            logger.info(f"Successfully fetched {len(df)} data points for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Attempt {attempt + 1} failed for {symbol}: {e}")
            if attempt < max_retries - 1:
                time.sleep(5 + attempt * 5)
            else:
                logger.error(f"Failed after {max_retries} attempts: {symbol}")
                return None
    
    return None


def compute_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Compute daily and weekly log returns."""
    df = df.copy()
    
    # Daily returns
    df['daily_return'] = np.log(df['close'] / df['close'].shift(1))
    
    # Weekly returns (7-day rolling)
    df['weekly_return'] = np.log(df['close'] / df['close'].shift(7))
    
    # Remove infinite values
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()
    
    return df


def compute_volatility(df: pd.DataFrame, windows: List[int] = [7, 30, 90]) -> pd.DataFrame:
    """Compute rolling volatility over specified windows."""
    df = df.copy()
    
    for window in windows:
        volatility = df['daily_return'].rolling(window=window).std() * np.sqrt(252)
        df[f'volatility_{window}d'] = volatility
    
    return df


def detect_outliers(df: pd.DataFrame, threshold: float = 3.0) -> pd.DataFrame:
    """Detect outlier periods based on return volatility."""
    df = df.copy()
    
    # Calculate rolling mean and std for outlier detection
    rolling_mean = df['daily_return'].rolling(window=30).mean()
    rolling_std = df['daily_return'].rolling(window=30).std()
    
    # Flag outliers
    df['is_outlier'] = np.abs(df['daily_return'] - rolling_mean) > (threshold * rolling_std)
    
    return df


def save_to_csv(df: pd.DataFrame, coin: str, output_dir: str = "data") -> str:
    """Save processed DataFrame to CSV."""
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{coin.lower()}_5year_data_{timestamp}.csv"
    filepath = os.path.join(output_dir, filename)
    
    try:
        df.to_csv(filepath)
        logger.info(f"Saved {coin} data to {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Error saving data for {coin}: {e}")
        raise


def analyze_crypto_data_yf(symbol: str, coin_symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """Complete analysis pipeline for a single cryptocurrency using yFinance."""
    try:
        # Fetch raw data
        df = get_historical_data_yf(symbol, start_date, end_date)
        
        if df is None:
            raise ValueError(f"Failed to fetch data for {coin_symbol}")
        
        # Compute returns
        df = compute_returns(df)
        
        # Compute volatility
        df = compute_volatility(df, windows=[7, 30, 90])
        
        # Detect outliers
        df = detect_outliers(df, threshold=3.0)
        
        # Add metadata
        df['symbol'] = coin_symbol
        df['yf_symbol'] = symbol
        
        return df
        
    except Exception as e:
        logger.error(f"Analysis failed for {coin_symbol}: {e}")
        raise


def collect_all_data():
    """Collect data for all top 20 L1 tokens."""
    logger.info("Starting 5-year historical analysis for top 20 L1 tokens using yFinance")
    
    results = {}
    failed_tokens = []
    
    for i, (yf_symbol, coin_symbol) in enumerate(TOP_20_L1_TOKENS.items()):
        logger.info(f"Processing {i+1}/{len(TOP_20_L1_TOKENS)}: {coin_symbol} ({yf_symbol})")
        
        try:
            df = analyze_crypto_data_yf(yf_symbol, coin_symbol, START_DATE, END_DATE)
            
            # Save to CSV
            csv_path = save_to_csv(df, coin_symbol)
            results[coin_symbol] = df
            
            logger.info(f"✓ Completed analysis for {coin_symbol}")
            
        except Exception as e:
            logger.error(f"✗ Failed to process {coin_symbol}: {e}")
            failed_tokens.append(coin_symbol)
            continue
        
        # Rate limiting
        time.sleep(SLEEP_BETWEEN_CALLS)
        
        # Long pause every 5 coins
        if (i + 1) % 5 == 0:
            logger.info("🌙 Long pause after 5 coins...")
            time.sleep(30)
    
    # Summary
    logger.info(f"Analysis completed. Successfully processed {len(results)} tokens")
    
    if failed_tokens:
        logger.warning(f"Failed tokens: {failed_tokens}")
    
    # Print summary statistics
    for symbol, df in results.items():
        if len(df) > 0:
            avg_volatility = df['volatility_30d'].mean()
            max_return = df['daily_return'].max()
            min_return = df['daily_return'].min()
            outlier_count = df['is_outlier'].sum()
            
            logger.info(f"{symbol}: Avg Vol={avg_volatility:.2%}, "
                       f"Max Return={max_return:.2%}, Min Return={min_return:.2%}, "
                       f"Outliers={outlier_count}")
    
    return results


def load_collected_data(data_dir: str = "data") -> dict:
    """Load all collected CSV files from the data directory."""
    print("Loading collected data...")
    
    # Find all CSV files
    csv_files = glob.glob(os.path.join(data_dir, "*_5year_data_*.csv"))
    
    if not csv_files:
        print("No CSV files found in data directory!")
        return {}
    
    data_dict = {}
    
    for file_path in csv_files:
        try:
            # Extract symbol from filename
            filename = os.path.basename(file_path)
            symbol = filename.split('_')[0].upper()
            
            # Load DataFrame
            df = pd.read_csv(file_path, index_col=0, parse_dates=True)
            
            # Ensure we have the required columns
            required_cols = ['close', 'daily_return', 'volatility_30d', 'is_outlier']
            if all(col in df.columns for col in required_cols):
                data_dict[symbol] = df
                print(f"✓ Loaded {symbol}: {len(df)} data points")
            else:
                print(f"⚠️ Skipping {symbol}: Missing required columns")
                
        except Exception as e:
            print(f"✗ Error loading {file_path}: {e}")
            continue
    
    print(f"Successfully loaded {len(data_dict)} datasets")
    return data_dict


def plot_price_trends(data_dict: dict, output_dir: str = "plots"):
    """Plot close price trends for all cryptocurrencies."""
    os.makedirs(output_dir, exist_ok=True)
    
    fig, axes = plt.subplots(4, 5, figsize=(20, 16))
    axes = axes.flatten()
    
    for i, (symbol, df) in enumerate(data_dict.items()):
        if i >= 20:  # Limit to 20 plots
            break
            
        ax = axes[i]
        ax.plot(df.index, df['close'], linewidth=1, alpha=0.8)
        ax.set_title(f'{symbol} Price Trend', fontsize=10)
        ax.set_ylabel('Price (USD)')
        ax.tick_params(axis='x', rotation=45)
        
        # Highlight outliers
        outliers = df[df['is_outlier']]
        if len(outliers) > 0:
            ax.scatter(outliers.index, outliers['close'], 
                      color='red', s=20, alpha=0.7, label='Outliers')
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/price_trends.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Price trends plot saved to {output_dir}/price_trends.png")


def plot_volatility_comparison(data_dict: dict, output_dir: str = "plots"):
    """Plot volatility comparison across cryptocurrencies."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Prepare volatility data
    vol_data = []
    for symbol, df in data_dict.items():
        if 'volatility_30d' in df.columns:
            avg_vol = df['volatility_30d'].mean()
            vol_data.append({'Symbol': symbol, 'Avg_Volatility': avg_vol})
    
    vol_df = pd.DataFrame(vol_data)
    vol_df = vol_df.sort_values('Avg_Volatility', ascending=False)
    
    # Create plot
    plt.figure(figsize=(12, 8))
    bars = plt.bar(range(len(vol_df)), vol_df['Avg_Volatility'], 
                   color=plt.cm.viridis(np.linspace(0, 1, len(vol_df))))
    
    plt.title('Average 30-Day Volatility by Cryptocurrency', fontsize=14, fontweight='bold')
    plt.xlabel('Cryptocurrency')
    plt.ylabel('Average Volatility (Annualized)')
    plt.xticks(range(len(vol_df)), vol_df['Symbol'], rotation=45)
    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{height:.1%}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/volatility_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Volatility comparison plot saved to {output_dir}/volatility_comparison.png")


def plot_btc_halving_analysis(btc_data: pd.DataFrame, output_dir: str = "plots"):
    """Plot BTC price with halving events highlighted."""
    os.makedirs(output_dir, exist_ok=True)
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10))
    
    # Price plot with halving events
    ax1.plot(btc_data.index, btc_data['close'], linewidth=1, alpha=0.8, label='BTC Price')
    
    # Add halving events
    colors = ['red', 'orange', 'yellow', 'green']
    for i, event in enumerate(BTC_HALVING_EVENTS):
        event_date = pd.to_datetime(event['date'])
        if event_date in btc_data.index:
            price = btc_data.loc[event_date, 'close']
            ax1.scatter(event_date, price, color=colors[i], s=100, 
                       label=f"Halving {event['date'][:4]}", zorder=5)
            ax1.annotate(f"Block {event['block']}\nReward: {event['reward']} BTC",
                        xy=(event_date, price), xytext=(10, 10),
                        textcoords='offset points', fontsize=8,
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    ax1.set_title('Bitcoin Price with Halving Events', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Price (USD)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Volatility plot
    ax2.plot(btc_data.index, btc_data['volatility_30d'], 
             linewidth=1, alpha=0.8, color='orange', label='30-Day Volatility')
    ax2.set_title('Bitcoin 30-Day Rolling Volatility', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Volatility (Annualized)')
    ax2.set_xlabel('Date')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/btc_halving_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"BTC halving analysis plot saved to {output_dir}/btc_halving_analysis.png")


def plot_outlier_analysis(data_dict: dict, output_dir: str = "plots"):
    """Plot outlier analysis showing extreme return events."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Collect outlier statistics
    outlier_stats = []
    for symbol, df in data_dict.items():
        if 'is_outlier' in df.columns:
            outlier_count = df['is_outlier'].sum()
            total_days = len(df)
            outlier_pct = (outlier_count / total_days) * 100
            max_return = df['daily_return'].max()
            min_return = df['daily_return'].min()
            
            outlier_stats.append({
                'Symbol': symbol,
                'Outlier_Count': outlier_count,
                'Outlier_Percentage': outlier_pct,
                'Max_Return': max_return,
                'Min_Return': min_return
            })
    
    outlier_df = pd.DataFrame(outlier_stats)
    outlier_df = outlier_df.sort_values('Outlier_Percentage', ascending=False)
    
    # Create subplots
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # Outlier count
    bars1 = ax1.bar(range(len(outlier_df)), outlier_df['Outlier_Count'], 
                     color=plt.cm.Reds(np.linspace(0.3, 0.8, len(outlier_df))))
    ax1.set_title('Number of Outlier Days by Cryptocurrency')
    ax1.set_ylabel('Outlier Count')
    ax1.set_xticks(range(len(outlier_df)))
    ax1.set_xticklabels(outlier_df['Symbol'], rotation=45)
    
    # Outlier percentage
    bars2 = ax2.bar(range(len(outlier_df)), outlier_df['Outlier_Percentage'], 
                     color=plt.cm.Blues(np.linspace(0.3, 0.8, len(outlier_df))))
    ax2.set_title('Outlier Percentage by Cryptocurrency')
    ax2.set_ylabel('Outlier Percentage (%)')
    ax2.set_xticks(range(len(outlier_df)))
    ax2.set_xticklabels(outlier_df['Symbol'], rotation=45)
    
    # Max returns
    bars3 = ax3.bar(range(len(outlier_df)), outlier_df['Max_Return'] * 100, 
                     color=plt.cm.Greens(np.linspace(0.3, 0.8, len(outlier_df))))
    ax3.set_title('Maximum Daily Returns')
    ax3.set_ylabel('Max Return (%)')
    ax3.set_xticks(range(len(outlier_df)))
    ax3.set_xticklabels(outlier_df['Symbol'], rotation=45)
    
    # Min returns
    bars4 = ax4.bar(range(len(outlier_df)), outlier_df['Min_Return'] * 100, 
                     color=plt.cm.Oranges(np.linspace(0.3, 0.8, len(outlier_df))))
    ax4.set_title('Minimum Daily Returns')
    ax4.set_ylabel('Min Return (%)')
    ax4.set_xticks(range(len(outlier_df)))
    ax4.set_xticklabels(outlier_df['Symbol'], rotation=45)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/outlier_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Outlier analysis plot saved to {output_dir}/outlier_analysis.png")


def create_summary_report(data_dict: dict, output_dir: str = "reports"):
    """Create a summary report with key statistics."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Calculate summary statistics
    summary_stats = []
    for symbol, df in data_dict.items():
        if len(df) > 0:
            stats = {
                'Symbol': symbol,
                'Data_Points': len(df),
                'Start_Date': df.index.min().strftime('%Y-%m-%d'),
                'End_Date': df.index.max().strftime('%Y-%m-%d'),
                'Avg_Volatility_30d': df['volatility_30d'].mean(),
                'Max_Return': df['daily_return'].max(),
                'Min_Return': df['daily_return'].min(),
                'Outlier_Count': df['is_outlier'].sum(),
                'Current_Price': df['close'].iloc[-1],
                'Max_Price': df['close'].max(),
                'Min_Price': df['close'].min()
            }
            summary_stats.append(stats)
    
    summary_df = pd.DataFrame(summary_stats)
    
    # Save to CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = f"{output_dir}/summary_report_{timestamp}.csv"
    summary_df.to_csv(report_path, index=False)
    
    print(f"Summary report saved to {report_path}")
    
    # Print summary to console
    print("\n" + "="*80)
    print("CRYPTO HISTORICAL ANALYSIS SUMMARY REPORT")
    print("="*80)
    print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Cryptocurrencies Analyzed: {len(summary_df)}")
    print("\nKey Statistics:")
    print("-" * 50)
    
    for _, row in summary_df.iterrows():
        print(f"{row['Symbol']:>6}: Vol={row['Avg_Volatility_30d']:6.1%}, "
              f"Max={row['Max_Return']:6.1%}, Min={row['Min_Return']:6.1%}, "
              f"Outliers={row['Outlier_Count']:3.0f}")
    
    return summary_df


def run_complete_analysis():
    """Run the complete Part 1 analysis pipeline."""
    print("="*80)
    print("PART 1 COMPLETE ANALYSIS")
    print("Top 20 L1 Tokens - 5-Year Historical Analysis")
    print("="*80)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Step 1: Check if data already exists
    existing_data = load_collected_data()
    
    if existing_data:
        print(f"Found existing data for {len(existing_data)} tokens. Using existing data.")
        data_dict = existing_data
    else:
        print("No existing data found. Collecting fresh data...")
        # Step 2: Collect data
        data_dict = collect_all_data()
    
    if not data_dict:
        print("No data available for analysis!")
        return
    
    print()
    print("Step 3: Creating visualizations...")
    
    # Create all visualizations
    plot_price_trends(data_dict)
    plot_volatility_comparison(data_dict)
    
    if 'BTC' in data_dict:
        plot_btc_halving_analysis(data_dict['BTC'])
    
    plot_outlier_analysis(data_dict)
    
    print()
    print("Step 4: Generating summary report...")
    summary_df = create_summary_report(data_dict)
    
    # Print key insights
    print()
    print("="*80)
    print("KEY INSIGHTS FROM PART 1 ANALYSIS")
    print("="*80)
    
    # Find highest and lowest volatility
    vol_data = []
    for symbol, df in data_dict.items():
        avg_vol = df['volatility_30d'].mean()
        vol_data.append({'Symbol': symbol, 'Avg_Volatility': avg_vol})
    
    vol_df = pd.DataFrame(vol_data)
    vol_df = vol_df.sort_values('Avg_Volatility', ascending=False)
    
    print(f"Highest Volatility: {vol_df.iloc[0]['Symbol']} ({vol_df.iloc[0]['Avg_Volatility']:.1%})")
    print(f"Lowest Volatility: {vol_df.iloc[-1]['Symbol']} ({vol_df.iloc[-1]['Avg_Volatility']:.1%})")
    
    # Find most extreme returns
    max_returns = []
    for symbol, df in data_dict.items():
        max_ret = df['daily_return'].max()
        min_ret = df['daily_return'].min()
        max_returns.append({
            'Symbol': symbol, 
            'Max_Return': max_ret, 
            'Min_Return': min_ret,
            'Range': max_ret - min_ret
        })
    
    returns_df = pd.DataFrame(max_returns)
    returns_df = returns_df.sort_values('Range', ascending=False)
    
    print(f"Most Volatile (Daily): {returns_df.iloc[0]['Symbol']} (Range: {returns_df.iloc[0]['Range']:.1%})")
    print(f"Largest Single Day Gain: {returns_df.iloc[0]['Symbol']} ({returns_df.iloc[0]['Max_Return']:.1%})")
    print(f"Largest Single Day Loss: {returns_df.iloc[returns_df['Min_Return'].idxmin()]['Symbol']} ({returns_df['Min_Return'].min():.1%})")
    
    print()
    print("="*80)
    print("PART 1 ANALYSIS COMPLETED SUCCESSFULLY!")
    print("="*80)
    print(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("Generated Files:")
    print("- data/ : CSV files with processed data")
    print("- plots/ : Visualization plots")
    print("- reports/ : Summary reports")
    print()
    print("Next Steps:")
    print("- Review the generated plots and reports")
    print("- Analyze outlier periods and volatility spikes")
    print("- Proceed to Part 2: Futures Market Survey")
    
    return data_dict, summary_df


# Run the complete analysis
if __name__ == "__main__":
    data_dict, summary_df = run_complete_analysis() 