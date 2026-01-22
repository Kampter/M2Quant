"""
Signal Generator Module

Generates trading signals based on calculated factors:
- Regime-based signals
- Threshold-triggered signals
- Momentum signals
- Composite recommendations
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

import pandas as pd
import numpy as np


class Signal(Enum):
    """Trading signal enumeration."""
    STRONG_BUY = "strong_buy"
    BUY = "buy"
    HOLD = "hold"
    SELL = "sell"
    STRONG_SELL = "strong_sell"


@dataclass
class SignalResult:
    """Container for signal output with metadata."""
    signal: Signal
    confidence: float  # 0-100
    position_size: float  # Suggested position as percentage
    rationale: str


class SignalGenerator:
    """
    Generates trading signals from factor data using a quadrant-based decision matrix.

    Decision Framework:
        The signal is derived from two primary dimensions:
        1. Liquidity Regime: Expansion vs Contraction, Accelerating vs Decelerating
        2. Scissors Factor: Divergence between liquidity growth and asset price growth
    """

    # Quadrant decision matrix: [regime][scissors_zone] -> (signal, position)
    DECISION_MATRIX = {
        "expansion_accelerating": {
            "positive": (Signal.STRONG_BUY, 100),
            "neutral": (Signal.BUY, 80),
            "negative": (Signal.HOLD, 50),
        },
        "expansion_decelerating": {
            "positive": (Signal.HOLD, 70),
            "neutral": (Signal.SELL, 50),
            "negative": (Signal.SELL, 30),
        },
        "contraction_accelerating": {
            "positive": (Signal.HOLD, 40),
            "neutral": (Signal.SELL, 20),
            "negative": (Signal.STRONG_SELL, 10),
        },
        "contraction_decelerating": {
            "positive": (Signal.BUY, 60),
            "neutral": (Signal.HOLD, 50),
            "negative": (Signal.HOLD, 30),
        },
    }

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize signal generator with threshold configuration.

        Args:
            config_path: Path to thresholds.json configuration
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "thresholds.json"

        self._load_config(config_path)

    def _load_config(self, config_path: str) -> None:
        """Load signal thresholds from configuration."""
        config_path = Path(config_path)

        if config_path.exists():
            with open(config_path, "r") as f:
                config = json.load(f)
        else:
            config = {}

        self.buy_threshold = config.get("buy_threshold", -1.5)
        self.sell_threshold = config.get("sell_threshold", 1.5)
        self.strong_buy_threshold = config.get("strong_buy_threshold", -2.0)
        self.strong_sell_threshold = config.get("strong_sell_threshold", 2.0)
        self.deviation_threshold = config.get("deviation_threshold", 1.0)

    def classify_scissors_zone(self, scissors_zscore: float) -> str:
        """
        Classify scissors factor into zones.

        Args:
            scissors_zscore: Z-score of scissors factor

        Returns:
            Zone classification: 'positive', 'neutral', or 'negative'
        """
        if pd.isna(scissors_zscore):
            return "neutral"

        if scissors_zscore >= 2.0:
            return "positive"  # Liquidity >> Asset (bullish divergence)
        elif scissors_zscore <= -2.0:
            return "negative"  # Asset >> Liquidity (bearish divergence)
        else:
            return "neutral"

    def regime_signal(
        self,
        regime: str,
        scissors_zscore: float,
    ) -> Tuple[Signal, float]:
        """
        Generate signal from regime and scissors factor.

        Args:
            regime: Current liquidity regime
            scissors_zscore: Z-score of scissors factor

        Returns:
            Tuple of (Signal, position_size)
        """
        scissors_zone = self.classify_scissors_zone(scissors_zscore)

        if regime in self.DECISION_MATRIX:
            return self.DECISION_MATRIX[regime].get(
                scissors_zone, (Signal.HOLD, 50)
            )

        return Signal.HOLD, 50

    def threshold_signal(self, deviation: float) -> Signal:
        """
        Generate signal based on deviation thresholds.

        Args:
            deviation: Asset deviation from liquidity-implied value

        Returns:
            Signal based on threshold crossings
        """
        if pd.isna(deviation):
            return Signal.HOLD

        if deviation <= self.strong_buy_threshold:
            return Signal.STRONG_BUY
        elif deviation <= self.buy_threshold:
            return Signal.BUY
        elif deviation >= self.strong_sell_threshold:
            return Signal.STRONG_SELL
        elif deviation >= self.sell_threshold:
            return Signal.SELL
        else:
            return Signal.HOLD

    def momentum_signal(
        self,
        liq_momentum: float,
        price_momentum: float,
    ) -> Signal:
        """
        Generate signal from momentum divergence.

        Args:
            liq_momentum: Liquidity momentum (rate of change)
            price_momentum: Price momentum (rate of change)

        Returns:
            Signal based on momentum analysis
        """
        if pd.isna(liq_momentum) or pd.isna(price_momentum):
            return Signal.HOLD

        # Bullish: Liquidity momentum positive and exceeds price momentum
        if liq_momentum > 0 and liq_momentum > price_momentum:
            return Signal.BUY

        # Bearish: Liquidity momentum negative and lags price momentum
        if liq_momentum < 0 and liq_momentum < price_momentum:
            return Signal.SELL

        return Signal.HOLD

    def generate_recommendation(
        self,
        regime: str,
        scissors_zscore: float,
        deviation: float,
        liq_momentum: float,
        price_momentum: float,
    ) -> SignalResult:
        """
        Generate comprehensive trading recommendation.

        Combines multiple signal sources with weighted voting:
        - Regime signal: 50% weight
        - Threshold signal: 30% weight
        - Momentum signal: 20% weight

        Args:
            regime: Current liquidity regime
            scissors_zscore: Z-score of scissors factor
            deviation: Asset deviation metric
            liq_momentum: Liquidity momentum
            price_momentum: Price momentum

        Returns:
            SignalResult with signal, confidence, position, and rationale
        """
        # Get individual signals
        regime_sig, regime_pos = self.regime_signal(regime, scissors_zscore)
        threshold_sig = self.threshold_signal(deviation)
        momentum_sig = self.momentum_signal(liq_momentum, price_momentum)

        # Convert signals to numeric scores
        signal_scores = {
            Signal.STRONG_BUY: 2,
            Signal.BUY: 1,
            Signal.HOLD: 0,
            Signal.SELL: -1,
            Signal.STRONG_SELL: -2,
        }

        # Weighted combination
        weighted_score = (
            signal_scores[regime_sig] * 0.5 +
            signal_scores[threshold_sig] * 0.3 +
            signal_scores[momentum_sig] * 0.2
        )

        # Convert back to signal
        if weighted_score >= 1.5:
            final_signal = Signal.STRONG_BUY
        elif weighted_score >= 0.5:
            final_signal = Signal.BUY
        elif weighted_score <= -1.5:
            final_signal = Signal.STRONG_SELL
        elif weighted_score <= -0.5:
            final_signal = Signal.SELL
        else:
            final_signal = Signal.HOLD

        # Calculate confidence based on signal agreement
        signals = [regime_sig, threshold_sig, momentum_sig]
        agreement = sum(1 for s in signals if s == final_signal) / 3
        confidence = 50 + (agreement * 50)  # 50-100 range

        # Determine position size
        position_weights = {
            Signal.STRONG_BUY: regime_pos,
            Signal.BUY: min(regime_pos, 80),
            Signal.HOLD: min(regime_pos, 50),
            Signal.SELL: max(20, 100 - regime_pos),
            Signal.STRONG_SELL: max(10, 100 - regime_pos),
        }
        position = position_weights[final_signal]

        # Build rationale
        rationale = self._build_rationale(
            regime, scissors_zscore, deviation,
            liq_momentum, price_momentum,
            regime_sig, threshold_sig, momentum_sig, final_signal
        )

        return SignalResult(
            signal=final_signal,
            confidence=confidence,
            position_size=position,
            rationale=rationale,
        )

    def _build_rationale(
        self,
        regime: str,
        scissors_zscore: float,
        deviation: float,
        liq_momentum: float,
        price_momentum: float,
        regime_sig: Signal,
        threshold_sig: Signal,
        momentum_sig: Signal,
        final_signal: Signal,
    ) -> str:
        """Build human-readable rationale for the signal."""
        parts = []

        # Regime assessment
        regime_desc = regime.replace("_", " ").title()
        parts.append(f"Liquidity regime: {regime_desc}")

        # Scissors interpretation
        if not pd.isna(scissors_zscore):
            if scissors_zscore >= 2.0:
                parts.append(f"Scissors factor (+{scissors_zscore:.1f}σ) indicates liquidity surplus relative to asset prices")
            elif scissors_zscore <= -2.0:
                parts.append(f"Scissors factor ({scissors_zscore:.1f}σ) indicates asset prices have outpaced liquidity growth")
            else:
                parts.append(f"Scissors factor ({scissors_zscore:+.1f}σ) within neutral range")

        # Deviation assessment
        if not pd.isna(deviation):
            if deviation > self.sell_threshold:
                parts.append(f"Asset appears overvalued (deviation: +{deviation:.1f}σ)")
            elif deviation < self.buy_threshold:
                parts.append(f"Asset appears undervalued (deviation: {deviation:.1f}σ)")

        # Signal consensus
        signals = [regime_sig, threshold_sig, momentum_sig]
        bullish = sum(1 for s in signals if s in [Signal.BUY, Signal.STRONG_BUY])
        bearish = sum(1 for s in signals if s in [Signal.SELL, Signal.STRONG_SELL])

        if bullish >= 2:
            parts.append("Multiple indicators align bullish")
        elif bearish >= 2:
            parts.append("Multiple indicators align bearish")
        else:
            parts.append("Mixed signals across indicators")

        return ". ".join(parts) + "."

    def generate_all_signals(
        self,
        factors: Dict[str, pd.DataFrame],
    ) -> Dict[str, SignalResult]:
        """
        Generate signals for all assets.

        Args:
            factors: Factor dictionary from FactorEngine.compute_all_factors()

        Returns:
            Dictionary mapping asset names to SignalResults
        """
        results = {}

        # Get latest liquidity factors
        liq_factors = factors.get("liquidity_factors")
        if liq_factors is None or liq_factors.empty:
            return results

        latest_liq = liq_factors.iloc[-1]
        regime = latest_liq.get("regime", "undefined")
        liq_momentum = latest_liq.get("liq_momentum", 0)

        # Generate signal for each asset
        asset_factors = factors.get("asset_factors", {})

        for asset, asset_df in asset_factors.items():
            if asset_df.empty:
                continue

            latest = asset_df.iloc[-1]

            scissors_zscore = latest.get(f"{asset}_scissors", 0)
            if not pd.isna(scissors_zscore):
                # Normalize scissors to z-score if it's in percentage form
                scissors_series = asset_df.get(f"{asset}_scissors")
                if scissors_series is not None:
                    scissors_mean = scissors_series.mean()
                    scissors_std = scissors_series.std()
                    if scissors_std > 0:
                        scissors_zscore = (scissors_zscore - scissors_mean) / scissors_std

            deviation = latest.get(f"{asset}_deviation", 0)
            price_momentum = latest.get(f"{asset}_momentum", 0)

            signal_result = self.generate_recommendation(
                regime=regime,
                scissors_zscore=scissors_zscore,
                deviation=deviation,
                liq_momentum=liq_momentum,
                price_momentum=price_momentum,
            )

            results[asset] = signal_result

        return results


if __name__ == "__main__":
    # Test signal generation
    generator = SignalGenerator()

    # Test individual signals
    regime_sig, pos = generator.regime_signal("expansion_accelerating", 2.5)
    print(f"Regime Signal: {regime_sig.value}, Position: {pos}%")

    threshold_sig = generator.threshold_signal(-1.8)
    print(f"Threshold Signal: {threshold_sig.value}")

    momentum_sig = generator.momentum_signal(5.0, 2.0)
    print(f"Momentum Signal: {momentum_sig.value}")

    # Test full recommendation
    result = generator.generate_recommendation(
        regime="expansion_accelerating",
        scissors_zscore=2.5,
        deviation=-1.8,
        liq_momentum=5.0,
        price_momentum=2.0,
    )

    print(f"\nFinal Recommendation:")
    print(f"  Signal: {result.signal.value}")
    print(f"  Confidence: {result.confidence:.0f}%")
    print(f"  Position: {result.position_size:.0f}%")
    print(f"  Rationale: {result.rationale}")
