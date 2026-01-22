---
name: fetch-prices
description: Fetch asset prices from Yahoo Finance (Gold, Nasdaq, BTC)
user-invocable: false
context: fork
allowed-tools: Bash
---

# Fetch Asset Prices

Fetch historical and current prices from Yahoo Finance.

## Assets

| Asset | Ticker | Description |
|-------|--------|-------------|
| Gold | GC=F | COMEX Gold Futures |
| Nasdaq | ^IXIC | Nasdaq Composite Index |
| Bitcoin | BTC-USD | Bitcoin/USD |

## Execution

```bash
cd $PWD && source venv/bin/activate 2>/dev/null || true && python -c "
from src.data_fetcher import GlobalLiquidityFetcher
fetcher = GlobalLiquidityFetcher()
df = fetcher.get_asset_prices()
latest = df.iloc[-1]
print('Asset Prices (Latest):')
print('-' * 50)
if 'gold' in latest:
    print(f'Gold (GC=F):        \${latest[\"gold\"]:,.2f}')
if 'nasdaq' in latest:
    print(f'Nasdaq (^IXIC):     {latest[\"nasdaq\"]:,.2f}')
if 'btc' in latest:
    print(f'Bitcoin (BTC-USD):  \${latest[\"btc\"]:,.2f}')
fetcher.save_data({'prices': df})
"
```

## Why These Assets?

- **Gold**: Safe haven, sensitive to liquidity via opportunity cost
- **Nasdaq**: Growth/tech proxy, high duration asset, extremely liquidity-sensitive
- **Bitcoin**: Highest beta to global liquidity, often leads liquidity-driven moves

## Data Range

Fetches 3 years of history for:
- YoY calculations (252+ trading days)
- Z-score normalization (60-day rolling)
- Trend analysis

## Output

DataFrame with columns: `gold`, `nasdaq`, `btc` (daily frequency)

## Error Handling

- Ticker unavailable: Exclude from results
- Partial data: Forward-fill to align frequencies
- Data cached to `data/prices/YYYYMMDD_prices.csv`
