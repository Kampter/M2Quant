# M2Quant Methodology Reference

## Data Sources

### Liquidity Indicators (FRED API)

| Series | Description | Frequency |
|--------|-------------|-----------|
| WALCL | Fed Total Assets | Weekly (Wed) |
| WTREGEN | Treasury General Account | Weekly (Wed) |
| RRPONTSYD | Overnight Reverse Repo | Daily |
| M2SL | M2 Money Supply | Monthly |

### Asset Prices (Yahoo Finance)

| Asset | Ticker | Description |
|-------|--------|-------------|
| Gold | GC=F | COMEX Gold Futures |
| Nasdaq | ^IXIC | Nasdaq Composite Index |
| Bitcoin | BTC-USD | Bitcoin/USD |

## Core Formulas

### Net Liquidity

```
Net_Liquidity = WALCL - TGA - RRP
```

- WALCL: Injects liquidity (Fed asset purchases)
- TGA: Drains liquidity (Treasury cash balance)
- RRP: Drains liquidity (money parked at Fed)

### Z-Score Normalization

```
Z-Score = (Current - Rolling_Mean) / Rolling_Std
```

- Window: 60 days (configurable)
- Interpretation: +2σ extremely high, -2σ extremely low

### Year-over-Year Change

```
YoY = (Current / Value_252d_ago - 1) × 100
```

### Scissors Factor

```
Scissors = Liquidity_YoY% - Asset_YoY%
```

Interpretation:
- **Positive (+)**: Liquidity growing faster → Asset undervalued → Bullish
- **Negative (-)**: Asset growing faster → Asset overvalued → Bearish

### Deviation Metric

```
Deviation = Asset_ZScore - Liquidity_ZScore
```

- Positive: Asset expensive relative to liquidity
- Negative: Asset cheap relative to liquidity

## Liquidity Regime Classification

| Regime | Trend | Momentum |
|--------|-------|----------|
| Expansion Accelerating | Up | Increasing |
| Expansion Decelerating | Up | Decreasing |
| Contraction Accelerating | Down | Increasing |
| Contraction Decelerating | Down | Decreasing |

## Signal Generation

### Regime Signal (50% weight)

| Regime | Scissors > +2σ | Neutral | Scissors < -2σ |
|--------|----------------|---------|----------------|
| Expansion Accelerating | STRONG BUY | BUY | HOLD |
| Expansion Decelerating | HOLD | SELL | SELL |
| Contraction Accelerating | HOLD | SELL | STRONG SELL |
| Contraction Decelerating | BUY | HOLD | HOLD |

### Threshold Signal (30% weight)

| Deviation | Signal |
|-----------|--------|
| ≤ -2.0σ | STRONG BUY |
| ≤ -1.5σ | BUY |
| -1.5σ to +1.5σ | HOLD |
| ≥ +1.5σ | SELL |
| ≥ +2.0σ | STRONG SELL |

### Momentum Signal (20% weight)

- **BUY**: Liquidity momentum positive AND exceeds price momentum
- **SELL**: Liquidity momentum negative AND lags price momentum
- **HOLD**: Otherwise

### Composite Score

```
weighted_score = regime_score × 0.5 + threshold_score × 0.3 + momentum_score × 0.2
```

Score mapping: STRONG_BUY=+2, BUY=+1, HOLD=0, SELL=-1, STRONG_SELL=-2

Final signal:
- Score ≥ +1.5 → STRONG BUY
- Score ≥ +0.5 → BUY
- Score ≤ -1.5 → STRONG SELL
- Score ≤ -0.5 → SELL
- Otherwise → HOLD

## Configuration Files

- `config/thresholds.json`: Signal thresholds
- `config/api_keys.json`: API credentials
