# M2Quant

A Claude Code Skill for Global Liquidity Quantitative Analysis.

## Overview

M2Quant is a quantitative analysis system that tracks global liquidity indicators and generates trading signals for core assets. It analyzes Federal Reserve balance sheet data, Treasury General Account (TGA), and Overnight Reverse Repo (RRP) to quantify money liquidity, then compares against Gold, Nasdaq, and Bitcoin using a "scissors factor" methodology.

## Features

- **Real-time Liquidity Analysis**: Fetches and processes Fed liquidity indicators from FRED
- **Multi-Asset Coverage**: Tracks Gold, Nasdaq, and Bitcoin against liquidity
- **Scissors Factor**: Proprietary metric comparing liquidity growth vs asset price growth
- **Trading Signals**: Generates Buy/Hold/Sell recommendations based on quadrant analysis
- **Professional Reports**: Clean, formatted output for analysis review

## Installation

### Prerequisites

- Python 3.10+
- [Claude Code](https://github.com/anthropics/claude-code) CLI
- FRED API key (free from [FRED](https://fred.stlouisfed.org/docs/api/api_key.html))

### Setup

1. Clone the repository:
```bash
git clone https://github.com/Kampter/M2Quant.git
cd M2Quant
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure API key:
```bash
cp config/api_keys.example.json config/api_keys.json
# Edit config/api_keys.json with your FRED API key
```

## Usage

Run M2Quant through Claude Code:

```bash
# Full analysis with detailed report
claude /m2quant

# View liquidity conditions only
claude /m2quant liquidity

# View trading signals only
claude /m2quant signal

# Generate complete report
claude /m2quant report
```

## Data Sources

### Liquidity Indicators (FRED API)
| Series | Description | Frequency |
|--------|-------------|-----------|
| WALCL | Federal Reserve Total Assets | Weekly |
| WTREGEN | Treasury General Account | Weekly |
| RRPONTSYD | Overnight Reverse Repo | Daily |
| M2SL | M2 Money Supply | Monthly |

### Asset Prices (Yahoo Finance)
| Symbol | Description |
|--------|-------------|
| GC=F | Gold Futures |
| ^IXIC | Nasdaq Composite |
| BTC-USD | Bitcoin |

## Core Methodology

### Net Liquidity Formula
```
Net_Liquidity = WALCL - TGA - RRP
```

### Scissors Factor
```
Scissors = Liquidity_YoY% - Asset_Price_YoY%
```

The scissors factor measures the divergence between liquidity growth and asset price appreciation, helping identify over/undervalued conditions.

## Project Structure

```
M2Quant/
├── .claude/         # Claude Code configuration
├── skills/          # Claude Code Skills
│   ├── m2quant/     # Main orchestration skill
│   ├── fetch-liquidity/
│   ├── fetch-prices/
│   ├── calculate-factors/
│   ├── generate-signals/
│   └── generate-report/
├── src/             # Python modules
│   ├── data_fetcher.py
│   ├── factor_engine.py
│   ├── signal_generator.py
│   └── report_generator.py
├── config/          # Configuration files
├── data/            # Data cache (gitignored)
└── reports/         # Generated reports (gitignored)
```

## Configuration

### API Keys (`config/api_keys.json`)
```json
{
  "fred_api_key": "YOUR_FRED_API_KEY"
}
```

### Signal Thresholds (`config/thresholds.json`)
Customize signal generation thresholds for your trading strategy.

## License

MIT License

## Author

Created as a Claude Code Skill for quantitative analysis.
