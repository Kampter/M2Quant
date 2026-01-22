---
name: generate-signals
description: Generate trading signals using quadrant decision matrix
user-invocable: false
allowed-tools: Bash, Read
---

# Generate Signals

Generate trading signals from computed factors using quadrant decision matrix.

## Signal Components

| Component | Weight | Source |
|-----------|--------|--------|
| Regime Signal | 50% | Liquidity state + scissors |
| Threshold Signal | 30% | Deviation metric |
| Momentum Signal | 20% | Trend divergence |

## Execution

```bash
cd $PWD && source venv/bin/activate 2>/dev/null || true && python -c "
from src.data_fetcher import GlobalLiquidityFetcher
from src.factor_engine import FactorEngine
from src.signal_generator import SignalGenerator
fetcher = GlobalLiquidityFetcher()
data = fetcher.get_all_data()
factors = FactorEngine().compute_all_factors(data['liquidity'], data['prices'])
signals = SignalGenerator().generate_all_signals(factors)
print('Trading Signals:')
print('=' * 60)
for asset, result in signals.items():
    print(f'\n{asset.upper()}:')
    print(f'  Signal:      {result.signal.value.upper()}')
    print(f'  Confidence:  {result.confidence:.0f}%')
    print(f'  Position:    {result.position_size:.0f}%')
    print(f'  Rationale:   {result.rationale}')
"
```

## Signal Types

- **STRONG BUY**: Score ≥ +1.5
- **BUY**: Score ≥ +0.5
- **HOLD**: -0.5 < Score < +0.5
- **SELL**: Score ≤ -0.5
- **STRONG SELL**: Score ≤ -1.5

## Confidence Calculation

```
agreement = count(indicators matching final signal) / 3
confidence = 50 + (agreement × 50)  # Range: 50-100%
```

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

See `config/thresholds.json` for signal thresholds.
