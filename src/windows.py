"""Podział danych na część uczącą i testową, osobno dla każdego kwartału okresu testowego.

Dla każdego kwartału: dane uczące to wszystkie dni przed kwartałem, dane testowe to dni tego kwartału.
Dzień testowy nigdy nie trafia do danych uczących tego samego okna.
"""

from dataclasses import dataclass

import pandas as pd

from src import config


@dataclass
class Window:
    """Jedno okno: nazwa kwartału (np. 2020Q1), dni uczące i dni testowe."""

    name: str
    train: pd.DataFrame
    test: pd.DataFrame


def make_windows(feature_table: pd.DataFrame) -> list[Window]:
    """Dzieli tabelę cech na okna kwartalne od TEST_START do TEST_END."""
    windows = []
    quarter_start = pd.Timestamp(config.TEST_START)
    while quarter_start <= pd.Timestamp(config.TEST_END):
        next_quarter_start = quarter_start + pd.DateOffset(months=3)
        train = feature_table[feature_table.index < quarter_start]
        test = feature_table[(feature_table.index >= quarter_start) & (feature_table.index < next_quarter_start)]
        name = f"{quarter_start.year}Q{(quarter_start.month - 1) // 3 + 1}"
        windows.append(Window(name=name, train=train, test=test))
        quarter_start = next_quarter_start
    return windows
