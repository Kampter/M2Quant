# Generate Signals

Generates trading signals based on computed factors using a quadrant decision matrix.

## Purpose

Transform quantitative factors into actionable trading recommendations:
- Regime-based signals from liquidity state
- Threshold signals from deviation metrics
- Momentum signals from trend analysis
- Composite recommendations with confidence levels

## Implementation

```python
import sys
sys.path.insert(0, '/Users/wangzizheng/Desktop/M2Quant/src')

from data_fetcher import GlobalLiquidityFetcher
from factor_engine import FactorEngine
from signal_generator import SignalGenerator

# Load and process data
fetcher = GlobalLiquidityFetcher()
data = fetcher.get_all_data()

engine = FactorEngine()
factors = engine.compute_all_factors(data['liquidity'], data['prices'])

# Generate signals
generator = SignalGenerator()
signals = generator.generate_all_signals(factors)

# Display signals
print("Trading Signals:")
print("=" * 60)
for asset, result in signals.items():
    print(f"\n{asset.upper()}:")
    print(f"  Signal:      {result.signal.value.upper()}")
    print(f"  Confidence:  {result.confidence:.0f}%")
    print(f"  Position:    {result.position_size:.0f}%")
    print(f"  Rationale:   {result.rationale}")
```

## Signal Types

### 1. Regime Signal (50% weight)

Based on liquidity regime and scissors factor:

| Regime | Scissors > +2σ | Neutral | Scissors < -2σ |
|--------|----------------|---------|----------------|
| Expansion Accelerating | STRONG BUY (100%) | BUY (80%) | HOLD (50%) |
| Expansion Decelerating | HOLD (70%) | SELL (50%) | SELL (30%) |
| Contraction Accelerating | HOLD (40%) | SELL (20%) | STRONG SELL (10%) |
| Contraction Decelerating | BUY (60%) | HOLD (50%) | HOLD (30%) |

### 2. Threshold Signal (30% weight)

Based on deviation from liquidity-implied value:

| Deviation | Signal |
|-----------|--------|
| ≤ -2.0σ | STRONG BUY |
| ≤ -1.5σ | BUY |
| -1.5σ to +1.5σ | HOLD |
| ≥ +1.5σ | SELL |
| ≥ +2.0σ | STRONG SELL |

### 3. Momentum Signal (20% weight)

Based on liquidity vs price momentum divergence:

- **BUY**: Liquidity momentum positive AND exceeds price momentum
- **SELL**: Liquidity momentum negative AND lags price momentum
- **HOLD**: Otherwise

## Composite Signal

Signals are combined using weighted voting:

```python
weighted_score = (
    regime_score × 0.5 +
    threshold_score × 0.3 +
    momentum_score × 0.2
)
```

Score mapping: STRONG_BUY=+2, BUY=+1, HOLD=0, SELL=-1, STRONG_SELL=-2

Final signal:
- Score ≥ +1.5 → STRONG BUY
- Score ≥ +0.5 → BUY
- Score ≤ -1.5 → STRONG SELL
- Score ≤ -0.5 → SELL
- Otherwise → HOLD

## Confidence Calculation

Confidence reflects signal agreement across indicators:

```python
agreement = count(indicators matching final signal) / 3
confidence = 50 + (agreement × 50)  # Range: 50-100%
```

## Position Sizing

Suggested position size based on:
1. Base position from regime matrix
2. Adjusted by signal strength
3. Capped by confidence level

## Output

```python
SignalResult(
    signal: Signal,        # STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL
    confidence: float,     # 50-100%
    position_size: float,  # 10-100%
    rationale: str         # Human-readable explanation
)
```

## Configuration

Thresholds in `config/thresholds.json`:

```json
{
  "buy_threshold": -1.5,
  "sell_threshold": 1.5,
  "strong_buy_threshold": -2.0,
  "strong_sell_threshold": 2.0
}
```
