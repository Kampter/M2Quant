---
name: fetch-liquidity
description: Fetch FRED liquidity data (WALCL, TGA, RRP, M2)
user-invocable: false
context: fork
allowed-tools: Bash
---

# Fetch Liquidity Data

Fetch global liquidity indicators from FRED API.

## Indicators

| Series | Description | Frequency |
|--------|-------------|-----------|
| WALCL | Fed Total Assets | Weekly |
| WTREGEN | Treasury General Account | Weekly |
| RRPONTSYD | Overnight Reverse Repo | Daily |
| M2SL | M2 Money Supply | Monthly |

## Execution

```bash
cd $PWD && source venv/bin/activate 2>/dev/null || true && python -c "
from src.data_fetcher import GlobalLiquidityFetcher
fetcher = GlobalLiquidityFetcher()
df = fetcher.get_us_liquidity()
latest = df.iloc[-1]
print('US Liquidity Indicators (Latest):')
print('-' * 50)
print(f'Fed Balance Sheet (WALCL):  \${latest[\"walcl\"]/1000:.2f}T')
print(f'TGA Account (WTREGEN):      \${latest[\"tga\"]:.0f}B')
print(f'Reverse Repo (RRPONTSYD):   \${latest[\"rrp\"]:.0f}B')
if 'net_liquidity' in latest:
    print(f'Net Liquidity:              \${latest[\"net_liquidity\"]/1000:.2f}T')
fetcher.save_data({'liquidity': df})
"
```

## Net Liquidity Formula

```
Net_Liquidity = WALCL - TGA - RRP
```

## Output

DataFrame with columns: `walcl`, `tga`, `rrp`, `m2`, `net_liquidity`

## Error Handling

- Invalid API key: Raise error with instructions
- Network error: Attempt to load cached data
- Data cached to `data/liquidity/YYYYMMDD_liquidity.csv`
