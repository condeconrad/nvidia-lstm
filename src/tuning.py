"""Dobór ustawień sieci LSTM, wykonywany raz, przed testem.

Sprawdzamy 8 kombinacji: długość okna (20 lub 60 dni) × liczba neuronów (32 lub 64) × liczba warstw (1 lub 2).
Każdą kombinację uczymy na danych do końca 2018 r. i oceniamy na roku 2019. Wygrywa najniższy średni błąd MAPE
prognozowanej ceny.
Rok 2019 leży przed okresem testowym, więc wybór ustawień nie korzysta z danych testowych.
"""

import pandas as pd

from src import config
from src.features import forecast_price
from src.metrics import compute_metrics
from src.model import LstmModel


def run_tuning(feature_table: pd.DataFrame, seeds: list[int], max_epochs: int) -> pd.DataFrame:
    """Uczy każdą kombinację dla każdego ziarna i zwraca tabelę ze średnimi wynikami kombinacji."""
    train = feature_table[feature_table.index <= config.TUNING_TRAIN_END]
    evaluation = feature_table[
        (feature_table.index >= config.TUNING_EVAL_START) & (feature_table.index <= config.TUNING_EVAL_END)
    ]
    rows = []
    for window_size in config.TUNING_WINDOWS:
        for units in config.TUNING_UNITS:
            for n_layers in config.TUNING_LAYERS:
                for seed in seeds:
                    model = LstmModel(window_size, units, n_layers, seed, max_epochs)
                    model.fit(train)
                    price_pred = forecast_price(evaluation["close"].to_numpy(), model.predict(evaluation))
                    result = compute_metrics(evaluation["close"], evaluation["close_next"], price_pred)
                    rows.append(
                        {
                            "window": window_size,
                            "units": units,
                            "layers": n_layers,
                            "mape": result["mape"],
                            "accuracy": result["accuracy"],
                            "epochs_trained": model.epochs_trained,
                            "n_parameters": model.n_parameters(),
                        }
                    )
                    print(f"  okno={window_size} neurony={units} warstwy={n_layers} ziarno={seed}: MAPE={100 * result['mape']:.3f}%")

    # Średnia z ziaren dla każdej kombinacji; wybieramy wiersz o najniższym MAPE.
    summary = pd.DataFrame(rows).groupby(["window", "units", "layers"], as_index=False).mean()
    summary["chosen"] = summary["mape"] == summary["mape"].min()
    return summary


def chosen_settings(summary: pd.DataFrame) -> dict:
    """Zwraca wybrane ustawienia jako słownik (zapisywany potem do chosen_config.json)."""
    best = summary[summary["chosen"]].iloc[0]
    return {"window": int(best["window"]), "units": int(best["units"]), "layers": int(best["layers"])}
