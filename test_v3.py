#!/usr/bin/env python3
"""
Test script for the yFinance historical analysis (v3).
"""

import sys
import os
from datetime import datetime, timedelta

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from historical_analysis_v3 import analyze_crypto_data_yf, save_to_csv

# Test with just 3 tokens first
TEST_TOKENS = {
    "BTC-USD": "BTC",
    "ETH-USD": "ETH", 
    "SOL-USD": "SOL"
}

# Calculate date range (1 year for testing)
END_DATE = datetime.now()
START_DATE = END_DATE - timedelta(days=365)  # 1 year for testing

def test_v3():
    """Test the yFinance analysis with 3 tokens."""
    print("Testing yFinance analysis with 3 tokens...")
    print("="*60)
    
    results = {}
    
    for i, (yf_symbol, coin_symbol) in enumerate(TEST_TOKENS.items()):
        try:
            print(f"Testing {i+1}/3: {coin_symbol} ({yf_symbol})...")
            
            df = analyze_crypto_data_yf(yf_symbol, coin_symbol, START_DATE, END_DATE)
            
            # Save to CSV
            csv_path = save_to_csv(df, coin_symbol)
            results[coin_symbol] = df
            
            print(f"✓ Successfully processed {coin_symbol}")
            print(f"  - Data points: {len(df)}")
            print(f"  - Date range: {df.index.min().strftime('%Y-%m-%d')} to {df.index.max().strftime('%Y-%m-%d')}")
            print(f"  - Avg volatility: {df['volatility_30d'].mean():.2%}")
            print(f"  - Outliers: {df['is_outlier'].sum()}")
            print()
            
        except Exception as e:
            print(f"✗ Failed to process {coin_symbol}: {e}")
            print()
            continue
    
    print(f"Test completed. Successfully processed {len(results)} tokens.")
    return results

if __name__ == "__main__":
    test_v3() 