# M2Quant - Global Liquidity Analysis

The main entry point for M2Quant analysis. This skill orchestrates the complete liquidity analysis pipeline.

## Commands

- `/m2quant` - Run full analysis and generate comprehensive report
- `/m2quant liquidity` - Display current liquidity conditions only
- `/m2quant signal` - Display trading signals only
- `/m2quant report` - Generate and display full analysis report

## Workflow

When the user invokes `/m2quant`:

1. **Parallel Data Fetching**: Launch two subagents in parallel:
   - Subagent 1: Fetch liquidity data (WALCL, TGA, RRP, M2)
   - Subagent 2: Fetch asset prices (Gold, Nasdaq, BTC)

2. **Sequential Processing**: After data is fetched:
   - Calculate factors (Z-scores, YoY changes, scissors, deviation)
   - Generate trading signals based on quadrant decision matrix

3. **Report Generation**: Output a professional analysis report

## Implementation

### Full Analysis (`/m2quant` or `/m2quant report`)

```python
import sys
sys.path.insert(0, '/Users/wangzizheng/Desktop/M2Quant/src')

from data_fetcher import GlobalLiquidityFetcher
from factor_engine import FactorEngine
from signal_generator import SignalGenerator
from report_generator import ReportGenerator

# Initialize components
fetcher = GlobalLiquidityFetcher()
factor_engine = FactorEngine()
signal_gen = SignalGenerator()
report_gen = ReportGenerator()

# Fetch data
data = fetcher.get_all_data()
liquidity_df = data['liquidity']
prices_df = data['prices']

# Calculate factors
factors = factor_engine.compute_all_factors(liquidity_df, prices_df)

# Generate signals
signals = signal_gen.generate_all_signals(factors)

# Generate report
report = report_gen.generate_full_report(liquidity_df, prices_df, factors, signals)
print(report)
```

### Liquidity Only (`/m2quant liquidity`)

```python
import sys
sys.path.insert(0, '/Users/wangzizheng/Desktop/M2Quant/src')

from data_fetcher import GlobalLiquidityFetcher
from factor_engine import FactorEngine
from report_generator import ReportGenerator

fetcher = GlobalLiquidityFetcher()
factor_engine = FactorEngine()
report_gen = ReportGenerator()

liquidity_df = fetcher.get_us_liquidity()
factors = {'liquidity_factors': factor_engine.compute_all_factors(liquidity_df, pd.DataFrame()).get('liquidity_factors')}

print(report_gen.generate_liquidity_detail(liquidity_df, factors))
```

### Signals Only (`/m2quant signal`)

Run the full analysis but only output the recommendations section.

## Subagent Parallelization

For optimal performance, fetch liquidity and price data in parallel using the Task tool:

1. Launch `fetch-liquidity` subagent for FRED data
2. Launch `fetch-prices` subagent for Yahoo Finance data
3. Wait for both to complete
4. Proceed with factor calculation and signal generation

## Output Format

Reports are displayed directly in the terminal with professional formatting:
- Box-drawing characters for structure
- Clear section headers
- Tabulated data
- Color-coded signals (when supported)

## Error Handling

- If FRED API fails: Use cached data if available, otherwise report error
- If Yahoo Finance fails: Skip affected asset, continue with available data
- Always provide partial results rather than complete failure
