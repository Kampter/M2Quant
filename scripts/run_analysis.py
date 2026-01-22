#!/usr/bin/env python3
"""
M2Quant Standalone Analysis Runner

Runs the complete liquidity analysis pipeline without hardcoded paths.
Usage: python scripts/run_analysis.py [mode]

Modes:
    full      - Complete analysis with report (default)
    liquidity - Liquidity data and factors only
    signal    - Trading signals only
"""
import sys
from pathlib import Path

# Dynamic path resolution - works regardless of where project is cloned
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / 'src'))

from data_fetcher import GlobalLiquidityFetcher
from factor_engine import FactorEngine
from signal_generator import SignalGenerator
from report_generator import ReportGenerator


def run_full_analysis():
    """Run complete analysis pipeline with full report."""
    fetcher = GlobalLiquidityFetcher()
    data = fetcher.get_all_data()

    factors = FactorEngine().compute_all_factors(
        data['liquidity'],
        data['prices']
    )

    signals = SignalGenerator().generate_all_signals(factors)

    report = ReportGenerator().generate_full_report(
        data['liquidity'],
        data['prices'],
        factors,
        signals
    )
    print(report)


def run_liquidity_only():
    """Run liquidity analysis only."""
    import pandas as pd

    fetcher = GlobalLiquidityFetcher()
    liquidity_df = fetcher.get_us_liquidity()

    # Pass empty DataFrame for prices to avoid None error
    factors = FactorEngine().compute_all_factors(liquidity_df, pd.DataFrame())

    report = ReportGenerator().generate_liquidity_detail(liquidity_df, factors)
    print(report)


def run_signals_only():
    """Run analysis and output signals only."""
    fetcher = GlobalLiquidityFetcher()
    data = fetcher.get_all_data()

    factors = FactorEngine().compute_all_factors(
        data['liquidity'],
        data['prices']
    )

    signals = SignalGenerator().generate_all_signals(factors)

    # Use generate_recommendations which outputs signal summary
    report = ReportGenerator().generate_recommendations(signals)
    print(report)


def main(mode='full'):
    """Main entry point with mode selection."""
    modes = {
        'full': run_full_analysis,
        'report': run_full_analysis,
        'liquidity': run_liquidity_only,
        'signal': run_signals_only,
        'signals': run_signals_only,
    }

    if mode not in modes:
        print(f"Unknown mode: {mode}")
        print(f"Available modes: {', '.join(modes.keys())}")
        sys.exit(1)

    modes[mode]()


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'full'
    main(mode)
