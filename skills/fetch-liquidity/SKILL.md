# Fetch Liquidity Data

Fetches global liquidity indicators from the Federal Reserve Economic Data (FRED) API.

## Purpose

Retrieve the core liquidity components used to calculate Net Liquidity:
- **WALCL**: Federal Reserve Total Assets (weekly)
- **WTREGEN**: Treasury General Account balance (weekly)
- **RRPONTSYD**: Overnight Reverse Repo facility (daily)
- **M2SL**: M2 Money Supply (monthly)

## Implementation

```python
import sys
sys.path.insert(0, '/Users/wangzizheng/Desktop/M2Quant/src')

from data_fetcher import GlobalLiquidityFetcher

fetcher = GlobalLiquidityFetcher()

# Fetch all liquidity components
liquidity_df = fetcher.get_us_liquidity()

# Display latest values
print("US Liquidity Indicators (Latest):")
print("-" * 50)
latest = liquidity_df.iloc[-1]

print(f"Fed Balance Sheet (WALCL):  ${latest['walcl']/1000:.2f}T")
print(f"TGA Account (WTREGEN):      ${latest['tga']:.0f}B")
print(f"Reverse Repo (RRPONTSYD):   ${latest['rrp']:.0f}B")
if 'net_liquidity' in latest:
    print(f"Net Liquidity:              ${latest['net_liquidity']/1000:.2f}T")

# Save to cache
fetcher.save_data({'liquidity': liquidity_df})
```

## Data Sources

| Series | Description | Frequency | Source |
|--------|-------------|-----------|--------|
| WALCL | Fed Total Assets | Weekly (Wed) | FRED |
| WTREGEN | Treasury General Account | Weekly (Wed) | FRED |
| RRPONTSYD | Overnight Reverse Repo | Daily | FRED |
| M2SL | M2 Money Supply | Monthly | FRED |

## Net Liquidity Formula

```
Net_Liquidity = WALCL - TGA - RRP
```

This represents the "free" liquidity available in the financial system:
- WALCL injects liquidity (Fed asset purchases)
- TGA drains liquidity (Treasury cash balance)
- RRP drains liquidity (money parked at the Fed)

## Output

Returns a pandas DataFrame with columns:
- `walcl`: Fed balance sheet in billions
- `tga`: TGA balance in billions
- `rrp`: Reverse repo in billions
- `m2`: M2 money supply in billions
- `net_liquidity`: Calculated net liquidity in billions

## Error Handling

- If FRED API key is invalid: Raise clear error with instructions
- If series unavailable: Log warning, continue with available data
- If network error: Attempt to load cached data

## Cache

Data is cached to `data/liquidity/YYYYMMDD_liquidity.csv` for offline analysis.
