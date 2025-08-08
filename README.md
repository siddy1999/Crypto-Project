<<<<<<< HEAD
# Comprehensive Crypto Database & Derivatives Market Research

**Intern:** Siddhant K, UCLA Anderson MFE  
**Project Lead:** Rajeev Sharan, Yayati  
**Timeline:** 4-6 weeks (~40-50 hours)

## Project Overview

This project combines time-series analytics, derivatives market research, and data engineering in the cryptocurrency space. The research explores historical data on major cryptocurrencies (BTC, ETH, SOL, XRP, etc.), analyzes market behavior through return-based metrics, and conducts a structured survey of global crypto futures and options markets.

## Key Objectives

1. **Build a crypto historical data repository** (BTC, ETH, SOL, XRP, etc.)
2. **Analyze returns and volatility**; identify outlier periods
3. **Survey global crypto futures & options markets** (products, volumes, risks)
4. **Compare data providers** on quality, availability, and usability
5. **Highlight regulatory divergence** (e.g., options in Europe vs. US)

## Project Structure

```
crypto_project/
├── README.md                           # Project documentation
├── requirements.txt                    # Python dependencies
├── .gitignore                         # Git ignore rules
├── part1_complete_notebook.py         # Part 1: Historical Analysis
├── config/
│   ├── __init__.py
│   └── settings.py                    # Configuration settings
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── collectors/
│   │   │   ├── __init__.py
│   │   │   └── coingecko_api.py      # CoinGecko API integration
│   │   ├── processors/
│   │   │   ├── __init__.py
│   │   │   └── time_series.py        # Time series processing
│   │   └── storage/
│   │       ├── __init__.py
│   │       └── database.py           # Database operations
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── returns_analysis.py       # Returns and volatility analysis
│   │   └── outlier_detection.py      # Outlier period identification
│   ├── research/
│   │   ├── __init__.py
│   │   ├── futures_survey.py         # Futures market research
│   │   ├── options_survey.py         # Options market research
│   │   └── regional_comparison.py    # US vs EU regulatory comparison
│   └── visualization/
│       ├── __init__.py
│       └── charts.py                 # Chart generation
├── notebooks/
│   ├── 01_historical_data_collection.ipynb
│   ├── 02_returns_volatility_analysis.ipynb
│   └── 03_futures_market_survey.ipynb
├── data/
│   ├── raw/                          # Raw API data
│   ├── processed/                    # Processed datasets
│   └── reports/                      # Generated reports
├── reports/
│   ├── market_surveys/              # Market research reports
│   ├── data_provider_assessment/     # Data provider analysis
│   └── final_report/                # Final project report
└── tests/
    ├── __init__.py
    ├── test_data_collection.py
    └── test_analysis.py
```

## Implementation Plan

### Phase 1: Data Collection & Infrastructure (Week 1) ✅
- [x] Set up project structure and dependencies
- [x] Implement API integrations (yFinance)
- [x] Create data storage and processing modules
- [x] Build historical data collection pipeline

### Phase 2: Time Series Analysis (Week 2) ✅
- [x] Implement returns and volatility calculations
- [x] Develop outlier detection algorithms
- [x] Create comprehensive visualizations
- [x] Generate initial analysis reports

### Phase 3: Market Research (Week 3-4)
- [ ] Conduct futures market survey
- [ ] Research options market structure
- [ ] Analyze regional regulatory differences
- [ ] Compare data providers

### Phase 4: Final Analysis & Reporting (Week 5-6)
- [ ] Compile comprehensive findings
- [ ] Generate final report and presentation
- [ ] Create code documentation
- [ ] Prepare deliverables

## Getting Started

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd crypto_project
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Part 1 Analysis**
   ```bash
   python part1_complete_notebook.py
   ```

## Part 1: Historical Crypto Time Series Analysis ✅

### Overview
Comprehensive 5-year historical analysis of top 20 L1 tokens by volume, including:
- Daily OHLCV data collection
- Returns and volatility calculations
- Outlier detection and analysis
- BTC halving event analysis

### Key Results
- **Data Coverage**: 20 tokens × 1,824 days = 36,480 total observations
- **Highest Volatility**: APT (103.38% annualized)
- **Lowest Volatility**: BTC (~65-70% annualized)
- **Extreme Events**: APT recorded +117.53% and -74.12% daily moves
- **Outlier Analysis**: 1.2% of all trading days identified as outliers

### Files Generated
- `data/` - CSV files with processed data
- `plots/` - Visualization charts
- `reports/` - Summary reports

## Part 2: Futures Market Survey (In Progress)

### Objectives
- Survey major crypto futures exchanges (CME, Binance, Kraken, OKX, Deribit)
- Compare product types, leverage, volume, fees
- Analyze transparency and API access

## Part 3: Options Market Survey (Planned)

### Objectives
- Research global options markets for BTC, ETH, altcoins
- Focus on Deribit, CME, LedgerX, Cboe
- Compare instruments, Greeks availability, margining structure

## Part 4: Regional Comparison (Planned)

### Objectives
- Compare US vs EU crypto options availability
- Analyze regulatory environments (SEC vs MiCA)
- Explore MiCA-enabled platforms

## Evaluation Criteria

- **Data Accuracy:** 40%
- **Depth of Research:** 30%
- **Code Quality:** 20%
- **Presentation:** 5%
- **Originality:** 5%

## Best Practices

- Follow PEP8 coding standards
- Include comprehensive docstrings
- Implement retry logic for API calls
- Use Git for version control
- Maintain clean, modular code structure

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

**Siddhant K** - UCLA Anderson MFE  
**Project Lead:** Rajeev Sharan, Yayati

## Acknowledgments

- UCLA Anderson School of Management
- Yayati for project guidance
- Open-source community for data science tools 
=======
# Crypto-Project
>>>>>>> 28a136f77a8c51f0978b530c09641ddc6ab92254
