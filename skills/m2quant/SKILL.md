---
name: m2quant
description: Global liquidity quantitative analysis - generates trading signals for Gold, Nasdaq, BTC based on Fed liquidity indicators
disable-model-invocation: true
allowed-tools: Bash, Read, Task
---

# M2Quant - Global Liquidity Analysis

Run quantitative analysis based on global liquidity indicators.

## Commands

| Command | Description |
|---------|-------------|
| `/m2quant` | Full analysis pipeline |
| `/m2quant liquidity` | Liquidity data only |
| `/m2quant signal` | Trading signals only |
| `/m2quant report` | Complete report (same as `/m2quant`) |

## Quick Start

Run analysis using the standalone script:

```bash
cd $PWD && source venv/bin/activate 2>/dev/null || true && python scripts/run_analysis.py [mode]
```

Modes: `full` (default), `liquidity`, `signal`

## Workflow

1. **Parallel Data Fetching**: Launch subagents for FRED liquidity data and Yahoo Finance prices
2. **Factor Calculation**: Compute Z-scores, YoY changes, scissors factor, deviation
3. **Signal Generation**: Apply quadrant decision matrix
4. **Report Output**: Display professional analysis report

## Subagent Usage

For optimal performance, fetch data in parallel using Task tool:

```
Task: fetch-liquidity (FRED data)
Task: fetch-prices (Yahoo Finance)
```

Wait for both, then proceed with analysis.

## References

- [Methodology & Formulas](reference.md)
- [Sample Report Format](examples/sample-report.md)
