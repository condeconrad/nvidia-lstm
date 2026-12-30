"""Pobranie, zapis i kontrola notowań NVDA.

Dane leżą w pliku data/raw/NVDA.csv. Jeśli plik istnieje, program go czyta i niczego nie pobiera.
Ponowne pobranie z serwisu Yahoo Finance (biblioteka yfinance) wymaga flagi --refresh.

Uruchomienie: python -m src.data [--refresh]
"""

import argparse
import json
from datetime import datetime

import pandas as pd

from src import config

PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]
PRICES_PATH = config.DATA_DIR / f"{config.TICKER}.csv"
METADATA_PATH = config.DATA_DIR / "metadata.json"


def download_prices() -> pd.DataFrame:
    """Pobiera dzienne notowania z yfinance. Ceny są skorygowane o podziały akcji i dywidendy."""
    import yfinance as yf

    raw = yf.download(
        config.TICKER,
        start=config.DOWNLOAD_START,
        end=config.DOWNLOAD_END,
        auto_adjust=True,
        progress=False,
    )
    if raw is None or raw.empty:
        raise RuntimeError("yfinance nie zwrócił danych")
    # Nowsze wersje yfinance zwracają nagłówki dwupoziomowe (cena, symbol); zostawiamy sam pierwszy poziom.
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)
    prices = raw[PRICE_COLUMNS].copy()
    prices.index = pd.to_datetime(prices.index).tz_localize(None).normalize()
    prices.index.name = "Date"
    return prices


def load_prices() -> pd.DataFrame:
    """Czyta notowania z pliku CSV; daty trafiają do indeksu tabeli."""
    prices = pd.read_csv(PRICES_PATH, index_col="Date", parse_dates=["Date"])
    return prices[PRICE_COLUMNS]


def validate_prices(prices: pd.DataFrame) -> None:
    """Sprawdza dane i przerywa program z komunikatem, gdy coś jest nie tak."""
    if prices.index.has_duplicates:
        raise ValueError("W danych są powtórzone daty")
    if not prices.index.is_monotonic_increasing:
        raise ValueError("Daty nie są ułożone rosnąco")
    if prices.isna().any().any():
        raise ValueError("W danych są puste komórki")
    if (prices["Close"] <= 0).any() or (prices["Volume"] <= 0).any():
        raise ValueError("Cena zamknięcia i wolumen muszą być dodatnie")
    if prices.index.max() <= pd.Timestamp(config.TEST_END):
        raise ValueError("Dane muszą sięgać poza koniec okresu testowego (potrzebna cena następnej sesji)")


def save_metadata(prices: pd.DataFrame) -> None:
    """Zapisuje, kiedy i czym pobrano dane."""
    import yfinance as yf

    metadata = {
        "ticker": config.TICKER,
        "downloaded_at": datetime.now().isoformat(timespec="seconds"),
        "yfinance_version": yf.__version__,
        "auto_adjust": True,
        "rows": int(len(prices)),
        "first_date": str(prices.index.min().date()),
        "last_date": str(prices.index.max().date()),
    }
    with open(METADATA_PATH, "w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2, ensure_ascii=False)


def get_prices(refresh: bool = False) -> pd.DataFrame:
    """Zwraca sprawdzoną tabelę notowań. Pobiera dane tylko wtedy, gdy pliku nie ma albo podano refresh."""
    if refresh or not PRICES_PATH.exists():
        print("Pobieram dane z yfinance...")
        prices = download_prices()
        config.DATA_DIR.mkdir(parents=True, exist_ok=True)
        prices.to_csv(PRICES_PATH, float_format="%.6f")
        save_metadata(prices)
    prices = load_prices()
    validate_prices(prices)
    print(f"Dane {config.TICKER}: {len(prices)} sesji, {prices.index.min().date()} – {prices.index.max().date()}")
    return prices


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pobranie i kontrola notowań NVDA.")
    parser.add_argument("--refresh", action="store_true", help="pobierz dane ponownie")
    get_prices(refresh=parser.parse_args().refresh)
