"""
Report Generator Module

Generates structured analysis reports with:
- Liquidity status overview
- Asset-specific signals and analysis
- Historical context
- Actionable recommendations
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import numpy as np

try:
    from .signal_generator import SignalResult, Signal
except ImportError:
    from signal_generator import SignalResult, Signal


class ReportGenerator:
    """
    Generates professional analysis reports from computed factors and signals.

    Report Components:
        - Executive Summary
        - Liquidity Conditions
        - Asset Analysis
        - Trading Recommendations
        - Risk Assessment
    """

    # Signal display mapping
    SIGNAL_DISPLAY = {
        Signal.STRONG_BUY: ("STRONG BUY", "++"),
        Signal.BUY: ("BUY", "+"),
        Signal.HOLD: ("HOLD", "="),
        Signal.SELL: ("SELL", "-"),
        Signal.STRONG_SELL: ("STRONG SELL", "--"),
    }

    # Regime display mapping
    REGIME_DISPLAY = {
        "expansion_accelerating": "Expansion (Accelerating)",
        "expansion_decelerating": "Expansion (Decelerating)",
        "contraction_accelerating": "Contraction (Accelerating)",
        "contraction_decelerating": "Contraction (Decelerating)",
        "undefined": "Undefined",
    }

    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize report generator.

        Args:
            output_dir: Directory for saving reports. Defaults to reports/
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent / "reports"

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _format_number(self, value: float, unit: str = "") -> str:
        """Format numbers with appropriate units and precision."""
        if pd.isna(value):
            return "N/A"

        if abs(value) >= 1e12:
            return f"${value/1e12:.2f}T{unit}"
        elif abs(value) >= 1e9:
            return f"${value/1e9:.2f}B{unit}"
        elif abs(value) >= 1e6:
            return f"${value/1e6:.2f}M{unit}"
        elif abs(value) >= 1e3:
            return f"${value/1e3:.1f}K{unit}"
        else:
            return f"${value:.2f}{unit}"

    def _format_change(self, value: float, decimals: int = 1) -> str:
        """Format percentage change with direction indicator."""
        if pd.isna(value):
            return "N/A"

        sign = "+" if value >= 0 else ""
        arrow = "▲" if value > 0 else "▼" if value < 0 else "─"
        return f"{arrow} {sign}{value:.{decimals}f}%"

    def _format_zscore(self, value: float) -> str:
        """Format Z-score with sigma notation."""
        if pd.isna(value):
            return "N/A"

        sign = "+" if value >= 0 else ""
        return f"{sign}{value:.2f}σ"

    def generate_summary(
        self,
        factors: Dict[str, pd.DataFrame],
        signals: Dict[str, SignalResult],
    ) -> str:
        """
        Generate executive summary section.

        Args:
            factors: Factor data from FactorEngine
            signals: Signal results from SignalGenerator

        Returns:
            Formatted summary string
        """
        lines = []

        liq_factors = factors.get("liquidity_factors")
        if liq_factors is not None and not liq_factors.empty:
            latest = liq_factors.iloc[-1]

            regime = latest.get("regime", "undefined")
            regime_display = self.REGIME_DISPLAY.get(regime, regime)

            net_liq = latest.get("net_liquidity", 0)
            zscore = latest.get("liq_zscore", 0)
            percentile = latest.get("liq_percentile", 50)
            momentum = latest.get("liq_momentum", 0)

            lines.append("LIQUIDITY STATUS")
            lines.append("─" * 55)
            lines.append(f"Current Regime:    {regime_display}")
            lines.append(f"Net Liquidity:     {self._format_number(net_liq * 1e6)}")
            lines.append(f"Z-Score:           {self._format_zscore(zscore)} (Historical Percentile: {percentile:.0f})")
            lines.append(f"Trend:             {self._format_change(momentum)} (20-day momentum)")
            lines.append("")

        # Overall market stance
        if signals:
            bullish = sum(1 for s in signals.values()
                        if s.signal in [Signal.BUY, Signal.STRONG_BUY])
            bearish = sum(1 for s in signals.values()
                        if s.signal in [Signal.SELL, Signal.STRONG_SELL])

            if bullish > bearish:
                stance = "RISK-ON (Bullish Bias)"
            elif bearish > bullish:
                stance = "RISK-OFF (Bearish Bias)"
            else:
                stance = "NEUTRAL (Mixed Signals)"

            lines.append(f"Market Stance:     {stance}")
            lines.append("")

        return "\n".join(lines)

    def generate_liquidity_detail(
        self,
        liquidity_df: pd.DataFrame,
        factors: Dict[str, pd.DataFrame],
    ) -> str:
        """
        Generate detailed liquidity analysis section.

        Args:
            liquidity_df: Raw liquidity data
            factors: Computed factors

        Returns:
            Formatted liquidity detail string
        """
        lines = []
        lines.append("CORE LIQUIDITY INDICATORS")
        lines.append("─" * 55)

        if liquidity_df.empty:
            lines.append("Liquidity data unavailable")
            return "\n".join(lines)

        latest = liquidity_df.iloc[-1]
        prev = liquidity_df.iloc[-2] if len(liquidity_df) > 1 else latest

        # WALCL (Fed Balance Sheet) - FRED data in millions
        walcl = latest.get("walcl", 0)
        walcl_chg = ((walcl / prev.get("walcl", walcl)) - 1) * 100 if prev.get("walcl") else 0
        lines.append(f"Fed Balance Sheet: {self._format_number(walcl * 1e6):>15}  ({self._format_change(walcl_chg)} WoW)")

        # TGA - FRED data in millions
        tga = latest.get("tga", 0)
        tga_chg = ((tga / prev.get("tga", tga)) - 1) * 100 if prev.get("tga") else 0
        lines.append(f"TGA Account:       {self._format_number(tga * 1e6):>15}  ({self._format_change(tga_chg)} WoW)")

        # RRP - Now in millions after conversion in data_fetcher
        rrp = latest.get("rrp", 0)
        rrp_chg = ((rrp / prev.get("rrp", rrp)) - 1) * 100 if prev.get("rrp") else 0
        lines.append(f"Overnight Repo:    {self._format_number(rrp * 1e6):>15}  ({self._format_change(rrp_chg)} DoD)")

        # M2 - FRED data in billions
        m2 = latest.get("m2", 0)
        if m2 > 0:
            m2_prev = liquidity_df["m2"].shift(12).iloc[-1] if len(liquidity_df) > 12 else m2
            m2_yoy = ((m2 / m2_prev) - 1) * 100 if m2_prev else 0
            lines.append(f"M2 Money Supply:   {self._format_number(m2 * 1e9):>15}  ({self._format_change(m2_yoy)} YoY)")

        # Net Liquidity - in millions after unit normalization
        net_liq = latest.get("net_liquidity", 0)
        lines.append("")
        lines.append(f"{'Net Liquidity:':.<20} {self._format_number(net_liq * 1e6):>15}")
        lines.append("  Formula: WALCL - TGA - RRP")
        lines.append("")

        return "\n".join(lines)

    def generate_asset_analysis(
        self,
        asset: str,
        factors: pd.DataFrame,
        signal: SignalResult,
    ) -> str:
        """
        Generate analysis section for a single asset.

        Args:
            asset: Asset name
            factors: Asset-specific factors
            signal: Signal result for the asset

        Returns:
            Formatted asset analysis string
        """
        lines = []

        asset_display = {
            "gold": "GOLD (GC=F)",
            "nasdaq": "NASDAQ (^IXIC)",
            "btc": "BITCOIN (BTC-USD)",
        }.get(asset, asset.upper())

        if factors.empty:
            lines.append(f"{asset_display}: Data unavailable")
            return "\n".join(lines)

        # Use last valid (non-NaN) values for each metric
        def get_last_valid(col_name):
            if col_name in factors.columns:
                valid = factors[col_name].dropna()
                return valid.iloc[-1] if not valid.empty else np.nan
            return np.nan

        price = get_last_valid(f"{asset}_price")
        zscore = get_last_valid(f"{asset}_zscore")
        yoy = get_last_valid(f"{asset}_yoy")
        scissors = get_last_valid(f"{asset}_scissors")
        deviation = get_last_valid(f"{asset}_deviation")

        signal_text, signal_icon = self.SIGNAL_DISPLAY.get(
            signal.signal, ("UNKNOWN", "?")
        )

        lines.append(f"{asset_display}")
        lines.append("─" * 55)
        lines.append(f"Price:             {self._format_number(price)}")
        lines.append(f"YoY Return:        {self._format_change(yoy)}")
        lines.append(f"Valuation Z-Score: {self._format_zscore(zscore)}")
        lines.append(f"Scissors Factor:   {self._format_change(scissors, decimals=1)} pp")  # percentage points
        lines.append(f"Deviation:         {self._format_zscore(deviation)}")
        lines.append("")
        lines.append(f"Signal:            [{signal_icon}] {signal_text}")
        lines.append(f"Confidence:        {signal.confidence:.0f}%")
        lines.append(f"Suggested Posn:    {signal.position_size:.0f}%")
        lines.append("")
        lines.append(f"Analysis: {signal.rationale}")
        lines.append("")

        return "\n".join(lines)

    def generate_recommendations(
        self,
        signals: Dict[str, SignalResult],
    ) -> str:
        """
        Generate actionable recommendations section.

        Args:
            signals: Signal results for all assets

        Returns:
            Formatted recommendations string
        """
        lines = []
        lines.append("TRADING RECOMMENDATIONS")
        lines.append("─" * 55)

        if not signals:
            lines.append("No signals available")
            return "\n".join(lines)

        # Summary table
        lines.append(f"{'Asset':<12} {'Signal':<14} {'Confidence':>10} {'Position':>10}")
        lines.append("─" * 55)

        for asset, signal in signals.items():
            signal_text, _ = self.SIGNAL_DISPLAY.get(signal.signal, ("UNKNOWN", "?"))
            asset_display = asset.upper()[:10]
            lines.append(
                f"{asset_display:<12} {signal_text:<14} {signal.confidence:>9.0f}% {signal.position_size:>9.0f}%"
            )

        lines.append("")

        # Overall strategy
        avg_position = np.mean([s.position_size for s in signals.values()])

        if avg_position >= 70:
            strategy = "Aggressive accumulation warranted given strong liquidity support"
        elif avg_position >= 50:
            strategy = "Maintain moderate exposure with selective positioning"
        elif avg_position >= 30:
            strategy = "Defensive posture recommended; reduce risk exposure"
        else:
            strategy = "Capital preservation priority; minimize long exposure"

        lines.append(f"Overall Strategy: {strategy}")
        lines.append("")

        return "\n".join(lines)

    def generate_risk_notes(
        self,
        factors: Dict[str, pd.DataFrame],
    ) -> str:
        """
        Generate risk assessment and monitoring notes.

        Args:
            factors: Computed factors

        Returns:
            Formatted risk notes string
        """
        lines = []
        lines.append("RISK MONITORING")
        lines.append("─" * 55)

        risks = []

        liq_factors = factors.get("liquidity_factors")
        if liq_factors is not None and not liq_factors.empty:
            latest = liq_factors.iloc[-1]

            regime = latest.get("regime", "undefined")
            momentum = latest.get("liq_momentum", 0)
            zscore = latest.get("liq_zscore", 0)

            if "contraction" in regime:
                risks.append("• Liquidity contraction phase active - heightened volatility risk")

            if momentum < -5:
                risks.append("• Rapid liquidity deterioration - potential for forced deleveraging")

            if zscore < -2:
                risks.append("• Liquidity at extreme lows - systemic stress indicators elevated")
            elif zscore > 2:
                risks.append("• Liquidity at extreme highs - potential for mean reversion")

            if "decelerat" in regime:
                risks.append("• Regime transition underway - monitor for trend reversal")

        if not risks:
            risks.append("• No elevated risk factors identified at present")

        lines.extend(risks)
        lines.append("")

        return "\n".join(lines)

    def generate_full_report(
        self,
        liquidity_df: pd.DataFrame,
        prices_df: pd.DataFrame,
        factors: Dict[str, pd.DataFrame],
        signals: Dict[str, SignalResult],
    ) -> str:
        """
        Generate complete analysis report.

        Args:
            liquidity_df: Raw liquidity data
            prices_df: Raw price data
            factors: Computed factors
            signals: Signal results

        Returns:
            Complete formatted report string
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        date_display = datetime.now().strftime("%B %d, %Y")

        lines = []

        # Header
        lines.append("=" * 60)
        lines.append("           M2QUANT GLOBAL LIQUIDITY ANALYSIS")
        lines.append(f"                    {date_display}")
        lines.append("=" * 60)
        lines.append("")

        # Executive Summary
        lines.append(self.generate_summary(factors, signals))

        # Liquidity Details
        lines.append(self.generate_liquidity_detail(liquidity_df, factors))

        # Asset Analysis
        lines.append("ASSET ANALYSIS")
        lines.append("=" * 60)
        lines.append("")

        asset_factors = factors.get("asset_factors", {})
        for asset, asset_df in asset_factors.items():
            signal = signals.get(asset)
            if signal:
                lines.append(self.generate_asset_analysis(asset, asset_df, signal))

        # Recommendations
        lines.append(self.generate_recommendations(signals))

        # Risk Notes
        lines.append(self.generate_risk_notes(factors))

        # Footer
        lines.append("=" * 60)
        lines.append(f"Report generated: {timestamp}")
        lines.append("Data sources: FRED (Federal Reserve), Yahoo Finance")
        lines.append("Disclaimer: This analysis is for informational purposes only.")
        lines.append("           Not financial advice. Past performance ≠ future results.")
        lines.append("=" * 60)

        return "\n".join(lines)

    def save_report(self, report: str, filename: Optional[str] = None) -> Path:
        """
        Save report to file.

        Args:
            report: Report content
            filename: Optional filename. Defaults to timestamp-based name.

        Returns:
            Path to saved report file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"m2quant_report_{timestamp}.txt"

        filepath = self.output_dir / filename

        with open(filepath, "w") as f:
            f.write(report)

        return filepath


if __name__ == "__main__":
    # Test report generation with mock data
    from .signal_generator import Signal, SignalResult

    # Mock signal results
    signals = {
        "gold": SignalResult(
            signal=Signal.HOLD,
            confidence=70,
            position_size=60,
            rationale="Liquidity regime: Expansion Decelerating. Scissors factor (+1.2σ) within neutral range. Mixed signals across indicators."
        ),
        "nasdaq": SignalResult(
            signal=Signal.BUY,
            confidence=80,
            position_size=70,
            rationale="Liquidity regime: Expansion Decelerating. Asset appears undervalued (deviation: -0.5σ). Multiple indicators align bullish."
        ),
        "btc": SignalResult(
            signal=Signal.HOLD,
            confidence=65,
            position_size=65,
            rationale="Liquidity regime: Expansion Decelerating. Scissors factor (+0.5σ) within neutral range. Mixed signals across indicators."
        ),
    }

    generator = ReportGenerator()

    # Generate recommendations section
    print(generator.generate_recommendations(signals))
