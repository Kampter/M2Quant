---
name: calculate-factors
description: Calculate quantitative factors (Z-score, YoY, scissors, deviation)
user-invocable: false
allowed-tools: Bash, Read
---

# Calculate Factors

Compute quantitative factors from raw liquidity and price data.

## Factors Computed

| Factor | Formula | Purpose |
|--------|---------|---------|
| Z-Score | (Current - Mean) / Std | Normalize for comparison |
| YoY | (Current / Prior_252d - 1) × 100 | Trend analysis |
| Scissors | Liquidity_YoY% - Asset_YoY% | Divergence detection |
| Deviation | Asset_ZScore - Liquidity_ZScore | Relative valuation |

## Execution

```bash
cd $PWD && source venv/bin/activate 2>/dev/null || true && python -c "
from src.data_fetcher import GlobalLiquidityFetcher
from src.factor_engine import FactorEngine
fetcher = GlobalLiquidityFetcher()
data = fetcher.get_all_data()
factors = FactorEngine().compute_all_factors(data['liquidity'], data['prices'])
liq = factors['liquidity_factors'].iloc[-1]
print('Liquidity Factors (Latest):')
print('-' * 50)
print(f'Net Liquidity:    \${liq[\"net_liquidity\"]/1000:.2f}T')
print(f'Z-Score:          {liq[\"liq_zscore\"]:+.2f}σ')
print(f'YoY Change:       {liq[\"liq_yoy\"]:+.1f}%')
print(f'Momentum (20d):   {liq[\"liq_momentum\"]:+.1f}%')
print(f'Regime:           {liq[\"regime\"]}')
"
```

## Liquidity Regime Classification

| Regime | Trend | Momentum |
|--------|-------|----------|
| Expansion Accelerating | Up | Increasing |
| Expansion Decelerating | Up | Decreasing |
| Contraction Accelerating | Down | Increasing |
| Contraction Decelerating | Down | Decreasing |

## Output Structure

```python
{
    'liquidity_factors': DataFrame,  # net_liquidity, liq_zscore, liq_yoy, regime
    'asset_factors': {               # Per-asset factors
        'gold': DataFrame,
        'nasdaq': DataFrame,
        'btc': DataFrame
    },
    'combined': DataFrame            # Merged data
}
```

## Configuration

See `config/thresholds.json` for window parameters.
