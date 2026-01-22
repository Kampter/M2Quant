# Calculate Factors

Computes quantitative factors from raw liquidity and price data.

## Purpose

Transform raw data into actionable quantitative metrics:
- Z-score normalization for cross-asset comparison
- Year-over-year changes for trend analysis
- Scissors factor for liquidity-asset divergence
- Deviation metric for relative valuation

## Implementation

```python
import sys
sys.path.insert(0, '/Users/wangzizheng/Desktop/M2Quant/src')

from data_fetcher import GlobalLiquidityFetcher
from factor_engine import FactorEngine

# Load data
fetcher = GlobalLiquidityFetcher()
data = fetcher.get_all_data()

# Calculate factors
engine = FactorEngine()
factors = engine.compute_all_factors(data['liquidity'], data['prices'])

# Display liquidity factors
print("Liquidity Factors (Latest):")
print("-" * 50)
liq = factors['liquidity_factors'].iloc[-1]
print(f"Net Liquidity:    ${liq['net_liquidity']/1000:.2f}T")
print(f"Z-Score:          {liq['liq_zscore']:+.2f}σ")
print(f"YoY Change:       {liq['liq_yoy']:+.1f}%")
print(f"Momentum (20d):   {liq['liq_momentum']:+.1f}%")
print(f"Percentile:       {liq['liq_percentile']:.0f}th")
print(f"Regime:           {liq['regime']}")

# Display asset factors
print("\nAsset Factors (Latest):")
print("-" * 50)
for asset, asset_df in factors['asset_factors'].items():
    latest = asset_df.iloc[-1]
    print(f"\n{asset.upper()}:")
    print(f"  Scissors Factor: {latest[f'{asset}_scissors']:+.1f}%")
    print(f"  Deviation:       {latest[f'{asset}_deviation']:+.2f}σ")
```

## Core Factors

### 1. Z-Score Normalization

Standardizes values relative to recent history:

```
Z-Score = (Current - Rolling_Mean) / Rolling_Std
```

- Window: 60 days (configurable)
- Interpretation: +2σ is extremely high, -2σ is extremely low

### 2. Year-over-Year Change

Percentage change from same date last year:

```
YoY = (Current / Value_252d_ago - 1) × 100
```

- Uses 252 trading days as standard year
- Captures structural trends vs seasonal noise

### 3. Scissors Factor

Divergence between liquidity growth and asset price growth:

```
Scissors = Liquidity_YoY% - Asset_YoY%
```

Interpretation:
- **Positive (+)**: Liquidity growing faster → Asset undervalued → Bullish
- **Negative (-)**: Asset growing faster → Asset overvalued → Bearish

### 4. Deviation

Asset valuation relative to liquidity-implied level:

```
Deviation = Asset_ZScore - Liquidity_ZScore
```

Interpretation:
- **Positive (+)**: Asset expensive relative to liquidity
- **Negative (-)**: Asset cheap relative to liquidity

### 5. Liquidity Regime

Four-state classification based on trend and momentum:

| Regime | Trend | Momentum |
|--------|-------|----------|
| Expansion Accelerating | Up | Increasing |
| Expansion Decelerating | Up | Decreasing |
| Contraction Accelerating | Down | Increasing |
| Contraction Decelerating | Down | Decreasing |

## Configuration

Parameters in `config/thresholds.json`:

```json
{
  "zscore_window": 60,
  "momentum_window": 20
}
```

## Output Structure

```python
{
    'liquidity_factors': DataFrame with columns:
        - net_liquidity, liq_zscore, liq_yoy, liq_momentum, liq_percentile, regime

    'asset_factors': {
        'gold': DataFrame with columns:
            - gold_price, gold_zscore, gold_yoy, gold_momentum, gold_scissors, gold_deviation
        'nasdaq': ...,
        'btc': ...
    },

    'combined': Full merged DataFrame
}
```
