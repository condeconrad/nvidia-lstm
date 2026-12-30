"""Cechy wejściowe sieci i wartość, której sieć się uczy.

Z notowań powstaje tabela, w której jeden wiersz to jedna sesja (dzień t):
- close: cena zamknięcia w dniu t,
- price_change: zmiana ceny względem dnia poprzedniego, (C_t - C_{t-1}) / C_{t-1},
- volume_change: zmiana wolumenu względem dnia poprzedniego, (V_t - V_{t-1}) / V_{t-1},
- close_next: cena zamknięcia następnej sesji, C_{t+1} (to prognozujemy),
- target: zmiana ceny z dnia t na dzień t+1, (C_{t+1} - C_t) / C_t (tego uczy się sieć).

Cechy dnia t (price_change, volume_change) korzystają tylko z danych do dnia t.
Przyszłość "znają" wyłącznie kolumny close_next i target, które służą jako poprawna odpowiedź.
"""

import pandas as pd

from src import config


def forecast_price(close_today, predicted_change):
    """Zamienia prognozowaną zmianę ceny na prognozowaną cenę: C_t * (1 + zmiana)."""
    return close_today * (1 + predicted_change)


def build_feature_table(prices: pd.DataFrame) -> pd.DataFrame:
    """Buduje tabelę cech i wartości docelowych z tabeli notowań."""
    close = prices["Close"]
    volume = prices["Volume"]

    table = pd.DataFrame(index=prices.index)
    table["close"] = close
    table["price_change"] = (close - close.shift(1)) / close.shift(1)       # shift(1) = poprzednia sesja
    table["volume_change"] = (volume - volume.shift(1)) / volume.shift(1)
    table["close_next"] = close.shift(-1)                                   # shift(-1) = następna sesja
    table[config.TARGET] = (table["close_next"] - close) / close

    # Pierwszy dzień nie ma poprzednika, a ostatni nie ma następnika, więc mają puste komórki i odpadają.
    table = table.dropna()
    table.index.name = "date"
    return table
