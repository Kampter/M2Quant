# Fetch Asset Prices

Fetches historical and current prices for core assets from Yahoo Finance.

## Purpose

Retrieve price data for the three primary assets tracked by M2Quant:
- **Gold (GC=F)**: Gold Futures
- **Nasdaq (^IXIC)**: Nasdaq Composite Index
- **Bitcoin (BTC-USD)**: Bitcoin in USD

## Implementation

```python
import sys
sys.path.insert(0, '/Users/wangzizheng/Desktop/M2Quant/src')

from data_fetcher import GlobalLiquidityFetcher

fetcher = GlobalLiquidityFetcher()

# Fetch all asset prices
prices_df = fetcher.get_asset_prices()

# Display latest prices
print("Asset Prices (Latest):")
print("-" * 50)
latest = prices_df.iloc[-1]

if 'gold' in latest:
    print(f"Gold (GC=F):        ${latest['gold']:,.2f}")
if 'nasdaq' in latest:
    print(f"Nasdaq (^IXIC):     {latest['nasdaq']:,.2f}")
if 'btc' in latest:
    print(f"Bitcoin (BTC-USD):  ${latest['btc']:,.2f}")

# Save to cache
fetcher.save_data({'prices': prices_df})
```

## Assets Tracked

| Asset | Ticker | Description |
|-------|--------|-------------|
| Gold | GC=F | COMEX Gold Futures (continuous) |
| Nasdaq | ^IXIC | Nasdaq Composite Index |
| Bitcoin | BTC-USD | Bitcoin/USD exchange rate |

## Why These Assets?

These three assets represent distinct risk profiles and liquidity sensitivities:

1. **Gold**: Traditional safe haven, negatively correlated with real rates, sensitive to liquidity via opportunity cost of holding

2. **Nasdaq**: Growth/tech proxy, high duration asset, extremely sensitive to liquidity conditions and discount rates

3. **Bitcoin**: Digital asset, highest beta to global liquidity, often leads liquidity-driven moves

## Output

Returns a pandas DataFrame with columns:
- `gold`: Gold price in USD
- `nasdaq`: Nasdaq index level
- `btc`: Bitcoin price in USD

Index is datetime, daily frequency.

## Data Range

By default, fetches 3 years of historical data to enable:
- YoY calculations (requires 252+ trading days)
- Z-score normalization (60-day rolling window)
- Trend analysis

## Error Handling

- If ticker unavailable: Log warning, exclude from results
- If partial data: Forward-fill to align frequencies
- If network error: Return cached data if available

## Cache

Data is cached to `data/prices/YYYYMMDD_prices.csv` for offline analysis.
