"""
Factor Engine Module

Calculates quantitative factors from raw liquidity and price data:
- Z-score normalization
- Year-over-year changes
- Scissors factor (liquidity-asset divergence)
- Deviation metrics
"""

import json
from pathlib import Path
from typing import Dict, Optional, Tuple

import pandas as pd
import numpy as np


class FactorEngine:
    """
    Calculates derived factors from liquidity and price data.

    Core factors computed:
        - Z-score: Standardized deviation from rolling mean
        - YoY Change: Year-over-year percentage change
        - Scissors Factor: Divergence between liquidity and asset growth
        - Deviation: Asset price deviation from liquidity-implied fair value
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize factor engine with configuration.

        Args:
            config_path: Path to thresholds configuration file
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "thresholds.json"

        self._load_config(config_path)

    def _load_config(self, config_path: str) -> None:
        """Load factor calculation parameters from config."""
        config_path = Path(config_path)

        if config_path.exists():
            with open(config_path, "r") as f:
                config = json.load(f)
        else:
            config = {}

        self.zscore_window = config.get("zscore_window", 60)
        self.momentum_window = config.get("momentum_window", 20)

    def zscore_normalize(
        self,
        series: pd.Series,
        window: Optional[int] = None,
    ) -> pd.Series:
        """
        Calculate rolling Z-score for a time series.

        Z-score = (value - rolling_mean) / rolling_std

        Args:
            series: Input time series
            window: Rolling window size in days. Defaults to config value.

        Returns:
            Z-score normalized series
        """
        if window is None:
            window = self.zscore_window

        rolling_mean = series.rolling(window=window, min_periods=1).mean()
        rolling_std = series.rolling(window=window, min_periods=1).std()

        # Avoid division by zero
        rolling_std = rolling_std.replace(0, np.nan)

        zscore = (series - rolling_mean) / rolling_std
        return zscore

    def yoy_change(self, series: pd.Series, periods: int = 252) -> pd.Series:
        """
        Calculate year-over-year percentage change.

        Args:
            series: Input time series
            periods: Number of periods for YoY (252 trading days default)

        Returns:
            YoY percentage change series
        """
        return series.pct_change(periods=periods) * 100

    def calculate_scissors(
        self,
        liquidity_series: pd.Series,
        price_series: pd.Series,
        yoy_periods: int = 252,
    ) -> pd.Series:
        """
        Calculate scissors factor: divergence between liquidity and asset growth.

        Scissors = Liquidity_YoY% - Asset_Price_YoY%

        Interpretation:
            - Positive: Liquidity growing faster than asset (bullish divergence)
            - Negative: Asset growing faster than liquidity (bearish divergence)

        Args:
            liquidity_series: Net liquidity time series
            price_series: Asset price time series
            yoy_periods: Periods for YoY calculation

        Returns:
            Scissors factor series
        """
        liq_yoy = self.yoy_change(liquidity_series, yoy_periods)
        price_yoy = self.yoy_change(price_series, yoy_periods)

        scissors = liq_yoy - price_yoy
        return scissors

    def calculate_deviation(
        self,
        liquidity_zscore: pd.Series,
        price_zscore: pd.Series,
    ) -> pd.Series:
        """
        Calculate price deviation from liquidity-implied level.

        Deviation = Price_ZScore - Liquidity_ZScore

        Interpretation:
            - Positive: Asset overvalued relative to liquidity
            - Negative: Asset undervalued relative to liquidity

        Args:
            liquidity_zscore: Z-score of net liquidity
            price_zscore: Z-score of asset price

        Returns:
            Deviation series
        """
        return price_zscore - liquidity_zscore

    def calculate_momentum(
        self,
        series: pd.Series,
        window: Optional[int] = None,
    ) -> pd.Series:
        """
        Calculate momentum as rate of change.

        Args:
            series: Input time series
            window: Lookback window for momentum

        Returns:
            Momentum (percentage change over window)
        """
        if window is None:
            window = self.momentum_window

        return series.pct_change(periods=window) * 100

    def identify_liquidity_regime(
        self,
        net_liquidity: pd.Series,
        short_window: int = 20,
        long_window: int = 60,
    ) -> pd.Series:
        """
        Identify the current liquidity regime based on trend analysis.

        Regimes:
            - 'expansion_accelerating': Uptrend with increasing momentum
            - 'expansion_decelerating': Uptrend with decreasing momentum
            - 'contraction_accelerating': Downtrend with increasing momentum
            - 'contraction_decelerating': Downtrend with decreasing momentum

        Args:
            net_liquidity: Net liquidity time series
            short_window: Short-term MA window
            long_window: Long-term MA window

        Returns:
            Series with regime labels
        """
        short_ma = net_liquidity.rolling(window=short_window).mean()
        long_ma = net_liquidity.rolling(window=long_window).mean()
        momentum = self.calculate_momentum(net_liquidity, short_window)
        momentum_change = momentum.diff()

        def classify_regime(row):
            trend = row["short_ma"] - row["long_ma"]
            mom_delta = row["momentum_change"]

            if pd.isna(trend) or pd.isna(mom_delta):
                return "undefined"

            if trend > 0:
                if mom_delta > 0:
                    return "expansion_accelerating"
                else:
                    return "expansion_decelerating"
            else:
                if mom_delta < 0:
                    return "contraction_accelerating"
                else:
                    return "contraction_decelerating"

        regime_df = pd.DataFrame({
            "short_ma": short_ma,
            "long_ma": long_ma,
            "momentum_change": momentum_change,
        })

        return regime_df.apply(classify_regime, axis=1)

    def calculate_percentile(
        self,
        series: pd.Series,
        window: Optional[int] = None,
    ) -> pd.Series:
        """
        Calculate rolling percentile rank of values.

        Args:
            series: Input time series
            window: Rolling window for percentile calculation

        Returns:
            Percentile rank (0-100) for each value
        """
        if window is None:
            window = self.zscore_window

        def percentile_rank(arr):
            arr = np.asarray(arr)
            if len(arr) < 2:
                return 50.0
            current = arr[-1]
            rank = (arr[:-1] < current).sum()
            return (rank / (len(arr) - 1)) * 100

        return series.rolling(window=window, min_periods=2).apply(percentile_rank, raw=True)

    def compute_all_factors(
        self,
        liquidity_df: pd.DataFrame,
        prices_df: pd.DataFrame,
    ) -> Dict[str, pd.DataFrame]:
        """
        Compute all factors for analysis.

        Args:
            liquidity_df: DataFrame with liquidity components
            prices_df: DataFrame with asset prices

        Returns:
            Dictionary containing:
                - 'liquidity_factors': Liquidity-derived factors
                - 'asset_factors': Per-asset factors
                - 'combined': Merged factor DataFrame
        """
        results = {}

        # Liquidity factors
        if "net_liquidity" in liquidity_df.columns:
            net_liq = liquidity_df["net_liquidity"]

            liq_factors = pd.DataFrame({
                "net_liquidity": net_liq,
                "liq_zscore": self.zscore_normalize(net_liq),
                "liq_yoy": self.yoy_change(net_liq),
                "liq_momentum": self.calculate_momentum(net_liq),
                "liq_percentile": self.calculate_percentile(net_liq),
                "regime": self.identify_liquidity_regime(net_liq),
            })

            results["liquidity_factors"] = liq_factors

        # Asset factors
        asset_factors = {}

        for asset in prices_df.columns:
            price = prices_df[asset]

            asset_df = pd.DataFrame({
                f"{asset}_price": price,
                f"{asset}_zscore": self.zscore_normalize(price),
                f"{asset}_yoy": self.yoy_change(price),
                f"{asset}_momentum": self.calculate_momentum(price),
            })

            # Calculate scissors and deviation if liquidity available
            if "net_liquidity" in liquidity_df.columns:
                net_liq = liquidity_df["net_liquidity"]
                asset_df[f"{asset}_scissors"] = self.calculate_scissors(net_liq, price)
                asset_df[f"{asset}_deviation"] = self.calculate_deviation(
                    self.zscore_normalize(net_liq),
                    self.zscore_normalize(price),
                )

            asset_factors[asset] = asset_df

        results["asset_factors"] = asset_factors

        # Combined DataFrame
        combined_parts = []

        if "liquidity_factors" in results:
            combined_parts.append(results["liquidity_factors"])

        for asset, factors in asset_factors.items():
            combined_parts.append(factors)

        if combined_parts:
            results["combined"] = pd.concat(combined_parts, axis=1)

        return results


if __name__ == "__main__":
    # Test factor calculations with sample data
    import numpy as np

    dates = pd.date_range("2023-01-01", periods=300, freq="D")

    # Synthetic liquidity data
    liquidity_df = pd.DataFrame({
        "walcl": 8000 + np.cumsum(np.random.randn(300) * 10),
        "tga": 500 + np.cumsum(np.random.randn(300) * 5),
        "rrp": 2000 + np.cumsum(np.random.randn(300) * 20),
    }, index=dates)
    liquidity_df["net_liquidity"] = liquidity_df["walcl"] - liquidity_df["tga"] - liquidity_df["rrp"]

    # Synthetic price data
    prices_df = pd.DataFrame({
        "gold": 1800 + np.cumsum(np.random.randn(300) * 5),
        "nasdaq": 14000 + np.cumsum(np.random.randn(300) * 50),
        "btc": 30000 + np.cumsum(np.random.randn(300) * 500),
    }, index=dates)

    engine = FactorEngine()
    factors = engine.compute_all_factors(liquidity_df, prices_df)

    print("Liquidity Factors (last 5 rows):")
    print(factors["liquidity_factors"].tail())

    print("\nGold Factors (last 5 rows):")
    print(factors["asset_factors"]["gold"].tail())
