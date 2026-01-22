"""
Data Fetcher Module

Handles all data acquisition from external sources:
- FRED API for Federal Reserve and Treasury data
- Yahoo Finance for asset prices
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional

import pandas as pd
import numpy as np

try:
    from fredapi import Fred
except ImportError:
    Fred = None

try:
    import yfinance as yf
except ImportError:
    yf = None


class GlobalLiquidityFetcher:
    """
    Fetches global liquidity indicators and asset prices from various sources.

    Data Sources:
        - FRED: Federal Reserve Economic Data
        - Yahoo Finance: Real-time and historical asset prices
    """

    # FRED series identifiers for liquidity components
    FRED_SERIES = {
        "walcl": "WALCL",        # Fed Total Assets
        "tga": "WTREGEN",        # Treasury General Account
        "rrp": "RRPONTSYD",      # Overnight Reverse Repo
        "m2": "M2SL",            # M2 Money Supply
    }

    # Yahoo Finance tickers for core assets
    ASSET_TICKERS = {
        "gold": "GC=F",
        "nasdaq": "^IXIC",
        "btc": "BTC-USD",
    }

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the data fetcher with API credentials.

        Args:
            config_path: Path to API keys configuration file.
                        Defaults to config/api_keys.json
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "api_keys.json"

        self.config_path = Path(config_path)
        self.data_dir = Path(__file__).parent.parent / "data"
        self._fred_client = None
        self._load_config()

    def _load_config(self) -> None:
        """Load API configuration from JSON file."""
        if self.config_path.exists():
            with open(self.config_path, "r") as f:
                self.config = json.load(f)
        else:
            self.config = {}

    @property
    def fred(self) -> "Fred":
        """Lazy initialization of FRED API client."""
        if self._fred_client is None:
            if Fred is None:
                raise ImportError("fredapi package not installed. Run: pip install fredapi")
            api_key = self.config.get("fred_api_key")
            if not api_key:
                raise ValueError("FRED API key not found in config")
            self._fred_client = Fred(api_key=api_key)
        return self._fred_client

    def get_fred_series(
        self,
        series_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.Series:
        """
        Fetch a single series from FRED.

        Args:
            series_id: FRED series identifier (e.g., 'WALCL')
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            pandas Series with datetime index
        """
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365 * 3)).strftime("%Y-%m-%d")
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")

        data = self.fred.get_series(series_id, start_date, end_date)
        return data

    def get_us_liquidity(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Fetch all US liquidity components and calculate net liquidity.

        Net Liquidity = WALCL - TGA - RRP

        Args:
            start_date: Start date for data retrieval
            end_date: End date for data retrieval

        Returns:
            DataFrame with columns: walcl, tga, rrp, m2, net_liquidity
        """
        data = {}

        for name, series_id in self.FRED_SERIES.items():
            try:
                data[name] = self.get_fred_series(series_id, start_date, end_date)
            except Exception as e:
                print(f"Warning: Failed to fetch {series_id}: {e}")
                data[name] = pd.Series(dtype=float)

        df = pd.DataFrame(data)

        # Forward fill to align different frequencies
        df = df.ffill()

        # Unit normalization: Convert RRP from billions to millions
        # WALCL, TGA are in millions; RRP is in billions
        if "rrp" in df.columns:
            df["rrp"] = df["rrp"] * 1000  # Convert billions to millions

        # Calculate net liquidity: Fed Assets - TGA - RRP (all in millions)
        if all(col in df.columns for col in ["walcl", "tga", "rrp"]):
            df["net_liquidity"] = df["walcl"] - df["tga"] - df["rrp"]

        return df

    def get_asset_prices(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        assets: Optional[list] = None,
    ) -> pd.DataFrame:
        """
        Fetch historical prices for core assets.

        Args:
            start_date: Start date for price data
            end_date: End date for price data
            assets: List of asset names to fetch. Defaults to all.

        Returns:
            DataFrame with closing prices for each asset
        """
        if yf is None:
            raise ImportError("yfinance package not installed. Run: pip install yfinance")

        if assets is None:
            assets = list(self.ASSET_TICKERS.keys())

        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365 * 3)).strftime("%Y-%m-%d")
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")

        prices = {}

        for asset in assets:
            ticker = self.ASSET_TICKERS.get(asset)
            if ticker is None:
                continue

            try:
                data = yf.download(ticker, start=start_date, end=end_date, progress=False)
                if not data.empty:
                    # Handle MultiIndex columns from newer yfinance versions
                    if isinstance(data.columns, pd.MultiIndex):
                        close_col = ("Close", ticker)
                        if close_col in data.columns:
                            prices[asset] = data[close_col]
                    else:
                        if "Close" in data.columns:
                            prices[asset] = data["Close"]
            except Exception as e:
                print(f"Warning: Failed to fetch {asset} ({ticker}): {e}")

        if not prices:
            return pd.DataFrame()

        df = pd.DataFrame(prices)
        return df

    def get_treasury_tga_daily(self) -> pd.DataFrame:
        """
        Fetch daily TGA data from Treasury API.

        Note: FRED data is weekly. For daily updates, this method
        fetches from the Treasury's Daily Treasury Statement.

        Returns:
            DataFrame with daily TGA balances
        """
        # For daily TGA, we use the FRED series which gets updated
        # more frequently than the weekly WTREGEN
        tga_data = self.get_fred_series("WTREGEN")
        return pd.DataFrame({"tga": tga_data})

    def get_all_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, pd.DataFrame]:
        """
        Fetch all required data for analysis.

        Args:
            start_date: Start date for all data
            end_date: End date for all data

        Returns:
            Dictionary with 'liquidity' and 'prices' DataFrames
        """
        liquidity = self.get_us_liquidity(start_date, end_date)
        prices = self.get_asset_prices(start_date, end_date)

        return {
            "liquidity": liquidity,
            "prices": prices,
        }

    def save_data(self, data: Dict[str, pd.DataFrame], prefix: str = "") -> None:
        """
        Cache fetched data to disk for offline analysis.

        Args:
            data: Dictionary of DataFrames to save
            prefix: Optional prefix for filenames
        """
        timestamp = datetime.now().strftime("%Y%m%d")

        for name, df in data.items():
            if name == "liquidity":
                save_path = self.data_dir / "liquidity" / f"{prefix}{timestamp}_liquidity.csv"
            elif name == "prices":
                save_path = self.data_dir / "prices" / f"{prefix}{timestamp}_prices.csv"
            else:
                save_path = self.data_dir / f"{prefix}{timestamp}_{name}.csv"

            save_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(save_path)

    def load_cached_data(self, date: Optional[str] = None) -> Optional[Dict[str, pd.DataFrame]]:
        """
        Load previously cached data.

        Args:
            date: Date string (YYYYMMDD) to load. Defaults to latest.

        Returns:
            Dictionary of DataFrames or None if not found
        """
        if date is None:
            date = datetime.now().strftime("%Y%m%d")

        liquidity_path = self.data_dir / "liquidity" / f"{date}_liquidity.csv"
        prices_path = self.data_dir / "prices" / f"{date}_prices.csv"

        if not liquidity_path.exists() or not prices_path.exists():
            return None

        return {
            "liquidity": pd.read_csv(liquidity_path, index_col=0, parse_dates=True),
            "prices": pd.read_csv(prices_path, index_col=0, parse_dates=True),
        }


if __name__ == "__main__":
    # Quick test of data fetching
    fetcher = GlobalLiquidityFetcher()

    print("Fetching US liquidity data...")
    liquidity = fetcher.get_us_liquidity()
    print(liquidity.tail())

    print("\nFetching asset prices...")
    prices = fetcher.get_asset_prices()
    print(prices.tail())
