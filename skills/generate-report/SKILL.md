---
name: generate-report
description: Generate formatted analysis report
user-invocable: false
allowed-tools: Bash, Read, Write
---

# Generate Report

Generate professional analysis reports from computed factors and signals.

## Report Sections

1. **Liquidity Status**: Current regime, net liquidity, Z-score, trend
2. **Core Indicators**: WALCL, TGA, RRP, M2 breakdown
3. **Asset Analysis**: Per-asset metrics and signals
4. **Trading Recommendations**: Summary table
5. **Risk Monitoring**: Active risk factors

## Execution

```bash
cd $PWD && source venv/bin/activate 2>/dev/null || true && python -c "
from src.data_fetcher import GlobalLiquidityFetcher
from src.factor_engine import FactorEngine
from src.signal_generator import SignalGenerator
from src.report_generator import ReportGenerator
fetcher = GlobalLiquidityFetcher()
data = fetcher.get_all_data()
factors = FactorEngine().compute_all_factors(data['liquidity'], data['prices'])
signals = SignalGenerator().generate_all_signals(factors)
report = ReportGenerator().generate_full_report(
    data['liquidity'], data['prices'], factors, signals
)
print(report)
"
```

## Report Format

Terminal-optimized with:
- Box-drawing characters for structure
- Consistent column alignment
- Clear section delineation
- Professional financial formatting

## Saving Reports

Reports saved to `reports/m2quant_report_YYYYMMDD_HHMMSS.txt`

## Sample Output

See [sample-report.md](../m2quant/examples/sample-report.md) for example format.
