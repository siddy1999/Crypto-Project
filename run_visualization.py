#!/usr/bin/env python3
"""
Part 1 Visualization Runner
Loads collected data and generates comprehensive visualizations and reports.

Author: Siddhant K, UCLA Anderson MFE
"""

import sys
import os
import pandas as pd
import glob
from datetime import datetime

# Add src to path - handle both script and notebook execution
try:
    # If running as script
    current_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    # If running in notebook
    current_dir = os.getcwd()

src_path = os.path.join(current_dir, 'src')
if src_path not in sys.path:
    sys.path.append(src_path)

from visualization import (
    plot_price_trends,
    plot_volatility_comparison,
    plot_btc_halving_analysis,
    plot_outlier_analysis,
    create_summary_report
)


def load_collected_data(data_dir: str = "data") -> dict:
    """
    Load all collected CSV files from the data directory.
    
    Args:
        data_dir: Directory containing CSV files
        
    Returns:
        Dictionary mapping symbols to DataFrames
    """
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


def main():
    """
    Run the complete visualization pipeline for Part 1.
    """
    print("="*80)
    print("PART 1 VISUALIZATION & ANALYSIS")
    print("Top 20 L1 Tokens - 5-Year Historical Analysis")
    print("="*80)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Step 1: Load collected data
        print("Step 1: Loading collected data...")
        data_dict = load_collected_data()
        
        if not data_dict:
            print("No data found! Please run the data collection first.")
            return
        
        print(f"✓ Loaded {len(data_dict)} cryptocurrency datasets")
        print()
        
        # Step 2: Create visualizations
        print("Step 2: Creating visualizations...")
        
        # Price trends
        print("  - Creating price trends plot...")
        plot_price_trends(data_dict)
        print("  ✓ Price trends plot created")
        
        # Volatility comparison
        print("  - Creating volatility comparison...")
        plot_volatility_comparison(data_dict)
        print("  ✓ Volatility comparison created")
        
        # BTC halving analysis (if BTC data exists)
        if 'BTC' in data_dict:
            print("  - Creating BTC halving analysis...")
            plot_btc_halving_analysis(data_dict['BTC'])
            print("  ✓ BTC halving analysis created")
        
        # Outlier analysis
        print("  - Creating outlier analysis...")
        plot_outlier_analysis(data_dict)
        print("  ✓ Outlier analysis created")
        
        print()
        
        # Step 3: Generate summary report
        print("Step 3: Generating summary report...")
        summary_df = create_summary_report(data_dict)
        print("✓ Summary report generated")
        
        # Step 4: Print key insights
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
        
        # Outlier analysis
        outlier_counts = []
        for symbol, df in data_dict.items():
            outlier_count = df['is_outlier'].sum()
            outlier_pct = (outlier_count / len(df)) * 100
            outlier_counts.append({
                'Symbol': symbol,
                'Outlier_Count': outlier_count,
                'Outlier_Percentage': outlier_pct
            })
        
        outlier_df = pd.DataFrame(outlier_counts)
        outlier_df = outlier_df.sort_values('Outlier_Percentage', ascending=False)
        
        print(f"Most Outlier Days: {outlier_df.iloc[0]['Symbol']} ({outlier_df.iloc[0]['Outlier_Count']} days, {outlier_df.iloc[0]['Outlier_Percentage']:.1f}%)")
        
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
        
    except Exception as e:
        print(f"Error during visualization: {e}")
        print("Please check the logs for more details.")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code) 