# Generate Report

Generates professional analysis reports from computed factors and signals.

## Purpose

Produce comprehensive, actionable analysis reports with:
- Executive summary of liquidity conditions
- Detailed breakdown of core indicators
- Asset-specific analysis and signals
- Risk assessment and monitoring notes

## Implementation

```python
import sys
sys.path.insert(0, '/Users/wangzizheng/Desktop/M2Quant/src')

from data_fetcher import GlobalLiquidityFetcher
from factor_engine import FactorEngine
from signal_generator import SignalGenerator
from report_generator import ReportGenerator

# Complete pipeline
fetcher = GlobalLiquidityFetcher()
data = fetcher.get_all_data()

engine = FactorEngine()
factors = engine.compute_all_factors(data['liquidity'], data['prices'])

signal_gen = SignalGenerator()
signals = signal_gen.generate_all_signals(factors)

report_gen = ReportGenerator()
report = report_gen.generate_full_report(
    data['liquidity'],
    data['prices'],
    factors,
    signals
)

print(report)
```

## Report Sections

### 1. Liquidity Status

Overview of current liquidity conditions:
- Current regime classification
- Net liquidity level and Z-score
- Historical percentile ranking
- Trend direction and momentum

### 2. Core Indicators

Detailed breakdown of liquidity components:
- Fed Balance Sheet (WALCL) with weekly change
- Treasury General Account (TGA) with weekly change
- Overnight Reverse Repo (RRP) with daily change
- M2 Money Supply with YoY change
- Net Liquidity calculation

### 3. Asset Analysis

Per-asset deep dive including:
- Current price
- YoY return
- Valuation Z-score
- Scissors factor (liquidity divergence)
- Deviation metric
- Trading signal with confidence
- Suggested position size
- Analytical rationale

### 4. Trading Recommendations

Summary table of all signals:
- Asset | Signal | Confidence | Position
- Overall market stance (Risk-On/Risk-Off/Neutral)
- Strategic recommendation

### 5. Risk Monitoring

Active risk factors to monitor:
- Regime transition warnings
- Extreme valuation alerts
- Liquidity deterioration signals
- Systemic stress indicators

## Report Format

Terminal-optimized with:
- Box-drawing characters for structure
- Consistent column alignment
- Clear section delineation
- Professional financial formatting

## Sample Output

```
============================================================
           M2QUANT GLOBAL LIQUIDITY ANALYSIS
                    January 22, 2026
============================================================

LIQUIDITY STATUS
───────────────────────────────────────────────────────────
Current Regime:    Expansion (Decelerating)
Net Liquidity:     $5.82T
Z-Score:           +0.85σ (Historical Percentile: 72)
Trend:             ▼ -1.2% (20-day momentum)

Market Stance:     NEUTRAL (Mixed Signals)

CORE LIQUIDITY INDICATORS
───────────────────────────────────────────────────────────
Fed Balance Sheet:         $6.58T  (▼ -0.2% WoW)
TGA Account:               $0.42T  (▲ +1.5% WoW)
Overnight Repo:            $0.34T  (▼ -2.1% DoD)
M2 Money Supply:          $21.20T  (▲ +3.8% YoY)

Net Liquidity:             $5.82T
  Formula: WALCL - TGA - RRP

ASSET ANALYSIS
============================================================

GOLD (GC=F)
───────────────────────────────────────────────────────────
Price:             $2,745.00
YoY Return:        ▲ +12.5%
Valuation Z-Score: +0.80σ
Scissors Factor:   +1.20σ
Deviation:         +0.35σ

Signal:            [=] HOLD
Confidence:        70%
Suggested Posn:    60%

Analysis: Liquidity regime: Expansion Decelerating.
Scissors factor (+1.2σ) within neutral range. Mixed
signals across indicators.

...

TRADING RECOMMENDATIONS
───────────────────────────────────────────────────────────
Asset        Signal         Confidence   Position
───────────────────────────────────────────────────────────
GOLD         HOLD                  70%        60%
NASDAQ       BUY                   80%        70%
BTC          HOLD                  65%        65%

Overall Strategy: Maintain moderate exposure with
selective positioning

RISK MONITORING
───────────────────────────────────────────────────────────
• Regime transition underway - monitor for trend reversal
• No elevated risk factors identified at present

============================================================
Report generated: 2026-01-22 14:30:00
Data sources: FRED (Federal Reserve), Yahoo Finance
Disclaimer: This analysis is for informational purposes only.
           Not financial advice. Past performance ≠ future results.
============================================================
```

## Saving Reports

Reports can be saved to `reports/` directory:

```python
filepath = report_gen.save_report(report)
print(f"Report saved to: {filepath}")
```

Default filename: `m2quant_report_YYYYMMDD_HHMMSS.txt`
