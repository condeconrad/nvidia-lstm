"""Miary oceny prognoz ceny: MAE, RMSE, MAPE oraz kierunek z macierzą pomyłek, trafnością i czułością.

Każda prognoza dotyczy ceny zamknięcia następnej sesji. Do oceny potrzebne są trzy ceny:
- close: cena w dniu, w którym powstaje prognoza (C_t),
- close_next: cena, która faktycznie padła następnego dnia (C_{t+1}),
- price_pred: cena prognozowana na następny dzień.

Miary błędu (MAE i RMSE w dolarach, MAPE w ułamku ceny) porównują price_pred z close_next.
Kierunek jest miarą pomocniczą: wzrost oznacza cenę nie niższą niż dzisiejsza, spadek cenę niższą.
Ta sama reguła obowiązuje dla ceny prognozowanej i rzeczywistej. Obliczenia wykonuje biblioteka scikit-learn.
"""

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    mean_absolute_error,
    mean_absolute_percentage_error,
    recall_score,
    root_mean_squared_error,
)


def compute_metrics(close, close_next, price_pred) -> dict:
    """Liczy wszystkie miary dla jednej serii prognoz. Klasą pozytywną w macierzy pomyłek jest wzrost."""
    close = np.asarray(close, dtype=float)
    close_next = np.asarray(close_next, dtype=float)
    price_pred = np.asarray(price_pred, dtype=float)

    up_true = close_next >= close     # cena faktycznie nie spadła
    up_pred = price_pred >= close     # prognoza wskazywała cenę nie niższą niż dzisiejsza
    # Wiersze macierzy to stan rzeczywisty, kolumny to prognoza; kolejność etykiet: spadek, wzrost.
    matrix = confusion_matrix(up_true, up_pred, labels=[False, True])
    true_down, false_up = matrix[0]
    false_down, true_up = matrix[1]
    return {
        "n_days": int(len(close)),
        "mae_usd": float(mean_absolute_error(close_next, price_pred)),
        "rmse_usd": float(root_mean_squared_error(close_next, price_pred)),
        "mape": float(mean_absolute_percentage_error(close_next, price_pred)),
        "accuracy": float(accuracy_score(up_true, up_pred)),
        "true_up": int(true_up),        # rzeczywisty wzrost, prognoza wzrostu
        "false_down": int(false_down),  # rzeczywisty wzrost, prognoza spadku
        "false_up": int(false_up),      # rzeczywisty spadek, prognoza wzrostu
        "true_down": int(true_down),    # rzeczywisty spadek, prognoza spadku
        "recall_up": float(recall_score(up_true, up_pred, zero_division=0)),                    # czułość dla wzrostu
        "recall_down": float(recall_score(up_true, up_pred, pos_label=False, zero_division=0)),  # czułość dla spadku
        "share_up_true": float(np.mean(up_true)),   # odsetek dni, w których cena naprawdę nie spadła
        "share_up_pred": float(np.mean(up_pred)),   # odsetek dni, w których prognoza wskazywała wzrost
    }
