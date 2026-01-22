# M2Quant - Global Liquidity Quantitative Analysis System

## Overview

M2Quant is a quantitative analysis system based on global liquidity indicators. It analyzes key metrics including the Federal Reserve balance sheet, Treasury General Account (TGA), and Overnight Reverse Repo (RRP) to quantify global money liquidity. The system compares core assets (Gold, Nasdaq, BTC) against liquidity using a "scissors factor" to generate Buy/Hold/Sell recommendations.

## Available Commands

| Command | Description |
|---------|-------------|
| `/m2quant` | Run full analysis pipeline and output detailed report |
| `/m2quant liquidity` | View liquidity data only |
| `/m2quant signal` | View current signals only |
| `/m2quant report` | Generate complete analysis report |

## Data Sources

### Liquidity Indicators (FRED API)
- **WALCL**: Federal Reserve Total Assets (Weekly)
- **WTREGEN**: Treasury General Account Balance (Weekly)
- **RRPONTSYD**: Overnight Reverse Repo (Daily)
- **M2SL**: M2 Money Supply (Monthly)

### Asset Prices (Yahoo Finance)
- **GC=F**: Gold Futures
- **^IXIC**: Nasdaq Composite Index
- **BTC-USD**: Bitcoin

## Core Formulas

### Net Liquidity
```
Net_Liquidity = WALCL - TGA - RRP
```

### Scissors Factor
```
Scissors = Liquidity_YoY% - Asset_Price_YoY%
```

## Workflow

1. **Data Fetching**: Fetch liquidity data and asset prices in parallel
2. **Factor Calculation**: Calculate net liquidity, Z-score, YoY changes, scissors factor
3. **Signal Generation**: Generate trading signals based on quadrant decision matrix
4. **Report Output**: Generate structured analysis report

## Project Structure

```
M2Quant/
├── skills/          # Claude Code Skills
├── src/             # Python modules
├── data/            # Data cache
├── config/          # Configuration files
└── reports/         # Generated reports
```

## Configuration

- API keys: `config/api_keys.json`
- Signal thresholds: `config/thresholds.json`

## Update Frequency

- Liquidity data: Daily updates
- Asset prices: Real-time fetching
- Analysis reports: On-demand generation

## Skill Usage

| Command | Context Cost | Use When |
|---------|--------------|----------|
| `/m2quant` | High | Full analysis needed |
| `/m2quant liquidity` | Low | Quick liquidity check |
| `/m2quant signal` | Medium | Just need trading signals |
| `/m2quant report` | High | Same as `/m2quant` |

### Internal Skills (not user-invocable)

| Skill | Purpose | Context |
|-------|---------|---------|
| `fetch-liquidity` | Get FRED data | Forked |
| `fetch-prices` | Get Yahoo Finance data | Forked |
| `calculate-factors` | Compute factors | Main |
| `generate-signals` | Generate signals | Main |
| `generate-report` | Format report | Main |

### Standalone Script

For direct execution without Claude Code:
```bash
python scripts/run_analysis.py [mode]
```
Modes: `full`, `liquidity`, `signal`
