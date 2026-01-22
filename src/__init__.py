"""
M2Quant - Global Liquidity Quantitative Analysis System

A quantitative framework for analyzing global liquidity conditions
and generating trading signals for core assets.
"""

from .data_fetcher import GlobalLiquidityFetcher
from .factor_engine import FactorEngine
from .signal_generator import SignalGenerator
from .report_generator import ReportGenerator

__version__ = "1.1.0"
__all__ = [
    "GlobalLiquidityFetcher",
    "FactorEngine",
    "SignalGenerator",
    "ReportGenerator",
]
