"""Uruchamia cały eksperyment i zapisuje wyniki do katalogu results/.

Kolejność kroków:
1. dane i tabela cech,
2. dobór ustawień sieci na roku 2019,
3. uczenie i prognozowanie w każdym kwartale lat 2020–2025, dla każdego ziarna losowości,
4. uśrednienie prognoz z ziaren,
5. miary oceny i zapis plików.

Uruchomienie:
    python -m src.run_experiment           pełny eksperyment (wyniki do pracy)
    python -m src.run_experiment --quick   szybkie sprawdzenie, że program działa (wyniki do results_quick/)
"""

import argparse
import json
import platform
import time
from datetime import datetime

import pandas as pd

from src import config
from src.data import get_prices
from src.features import build_feature_table, forecast_price
from src.metrics import compute_metrics
from src.model import LstmModel
from src.tuning import chosen_settings, run_tuning
from src.windows import make_windows


def run_test(windows, settings: dict, seeds: list[int], max_epochs: int):
    """Uczy sieć w każdym oknie dla każdego ziarna. Zwraca prognozy wszystkich ziaren i dziennik uczenia."""
    prediction_frames = []
    log_rows = []
    for seed in seeds:
        for window in windows:
            model = LstmModel(settings["window"], settings["units"], settings["layers"], seed, max_epochs)
            start = time.perf_counter()
            model.fit(window.train)
            fit_seconds = time.perf_counter() - start
            prediction_frames.append(
                pd.DataFrame(
                    {
                        "date": window.test.index,
                        "seed": seed,
                        "close": window.test["close"].to_numpy(),
                        "close_next": window.test["close_next"].to_numpy(),
                        "change_true": window.test[config.TARGET].to_numpy(),
                        "change_pred": model.predict(window.test),
                        "window": window.name,
                    }
                )
            )
            log_rows.append(
                {
                    "window": window.name,
                    "seed": seed,
                    "n_train": len(window.train),
                    "n_test": len(window.test),
                    "epochs_trained": model.epochs_trained,
                    "fit_seconds": fit_seconds,
                    "n_parameters": model.n_parameters(),
                }
            )
            print(f"  ziarno {seed}, {window.name}: {len(window.train)} dni uczących, {len(window.test)} testowych, "
                  f"{model.epochs_trained} epok, {fit_seconds:.1f} s")
    return pd.concat(prediction_frames, ignore_index=True), pd.DataFrame(log_rows)


def add_price_forecast(predictions: pd.DataFrame) -> pd.DataFrame:
    """Dopisuje prognozowaną cenę: cena dnia prognozy powiększona o prognozowaną zmianę."""
    predictions = predictions.copy()
    predictions["price_pred"] = forecast_price(predictions["close"], predictions["change_pred"])
    return predictions


def average_seeds(seed_predictions: pd.DataFrame) -> pd.DataFrame:
    """Prognoza końcowa na dany dzień to średnia prognoz ze wszystkich ziaren."""
    averaged = seed_predictions.groupby(["date", "window"], as_index=False).agg(
        close=("close", "first"),
        close_next=("close_next", "first"),
        change_true=("change_true", "first"),
        change_pred=("change_pred", "mean"),
    )
    averaged = add_price_forecast(averaged)
    return averaged[["date", "close", "close_next", "price_pred", "change_true", "change_pred", "window"]]


def metrics_by_group(predictions: pd.DataFrame, group_column: str) -> pd.DataFrame:
    """Liczy miary osobno dla każdej wartości wskazanej kolumny (np. dla każdego roku albo ziarna)."""
    rows = []
    for value, part in predictions.groupby(group_column):
        rows.append({group_column: value, **compute_metrics(part["close"], part["close_next"], part["price_pred"]),
                     **daily_move(part)})
    return pd.DataFrame(rows)


def daily_move(predictions: pd.DataFrame) -> dict:
    """Przeciętna wielkość dziennej zmiany ceny w danych. To punkt odniesienia dla błędów prognozy."""
    move = (predictions["close_next"] - predictions["close"]).abs()
    return {
        "daily_move_mean_usd": float(move.mean()),                              # w dolarach, jak MAE
        "daily_move_mean_pct": float((move / predictions["close_next"]).mean()),  # w ułamku ceny, jak MAPE
    }


def test_period_statistics(predictions: pd.DataFrame) -> dict:
    """Proste statystyki cen i zmian w okresie testowym (do opisu wyników)."""
    return {
        **daily_move(predictions),
        "close_first": float(predictions["close"].iloc[0]),
        "close_last": float(predictions["close_next"].iloc[-1]),
        "change_true_mean": float(predictions["change_true"].mean()),
        "change_true_std": float(predictions["change_true"].std(ddof=0)),
        "change_true_min": float(predictions["change_true"].min()),
        "change_true_max": float(predictions["change_true"].max()),
        "unchanged_days": int((predictions["close_next"] == predictions["close"]).sum()),
        "change_pred_mean": float(predictions["change_pred"].mean()),
        "change_pred_std": float(predictions["change_pred"].std(ddof=0)),
        "change_pred_min": float(predictions["change_pred"].min()),
        "change_pred_max": float(predictions["change_pred"].max()),
    }


def library_versions() -> dict:
    """Wersje bibliotek, którymi policzono wyniki."""
    import keras
    import numpy
    import sklearn
    import tensorflow
    import yfinance

    return {
        "python": platform.python_version(),
        "numpy": numpy.__version__,
        "pandas": pd.__version__,
        "scikit-learn": sklearn.__version__,
        "tensorflow": tensorflow.__version__,
        "keras": keras.__version__,
        "yfinance": yfinance.__version__,
    }


def save_json(data: dict, path) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Prognozowanie ceny akcji NVIDIA siecią LSTM.")
    parser.add_argument("--quick", action="store_true", help="szybkie sprawdzenie działania")
    parser.add_argument("--refresh", action="store_true", help="pobierz dane ponownie")
    args = parser.parse_args()

    start_time = time.perf_counter()
    results_dir = config.QUICK_RESULTS_DIR if args.quick else config.RESULTS_DIR
    results_dir.mkdir(parents=True, exist_ok=True)

    # 1. Dane i tabela cech.
    feature_table = build_feature_table(get_prices(refresh=args.refresh))
    windows = make_windows(feature_table)
    seeds, tuning_seeds, max_epochs = config.SEEDS, config.TUNING_SEEDS, config.MAX_EPOCHS
    if args.quick:
        windows = windows[: config.QUICK_WINDOWS]
        seeds, tuning_seeds, max_epochs = config.QUICK_SEEDS, config.QUICK_SEEDS, config.QUICK_MAX_EPOCHS
    print(f"Tabela cech: {len(feature_table)} dni, {feature_table.index.min().date()} – {feature_table.index.max().date()}")

    # 2. Dobór ustawień sieci.
    print("Dobór ustawień sieci:")
    tuning = run_tuning(feature_table, tuning_seeds, max_epochs)
    settings = chosen_settings(tuning)
    tuning.to_csv(results_dir / "tuning.csv", index=False, float_format="%.8f")
    save_json(settings, results_dir / "chosen_config.json")
    print(f"Wybrane ustawienia: {settings}")

    # 3 i 4. Uczenie i prognozy w kwartałach okresu testowego, potem średnia z ziaren.
    print(f"Test: {len(windows)} kwartałów ({windows[0].name} – {windows[-1].name}), ziarna {seeds}")
    seed_predictions, training_log = run_test(windows, settings, seeds, max_epochs)
    predictions = average_seeds(seed_predictions)
    predictions.to_csv(results_dir / "predictions.csv", index=False, float_format="%.8f")
    seed_predictions = add_price_forecast(seed_predictions)
    seed_predictions.to_csv(results_dir / "predictions_seeds.csv", index=False, float_format="%.8f")
    training_log.to_csv(results_dir / "training_log.csv", index=False, float_format="%.8f")

    # 5. Miary: cały okres, każdy rok osobno, każde ziarno osobno.
    metrics = compute_metrics(predictions["close"], predictions["close_next"], predictions["price_pred"])
    metrics.update(test_period_statistics(predictions))
    save_json(metrics, results_dir / "metrics.json")
    predictions["year"] = pd.to_datetime(predictions["date"]).dt.year
    metrics_by_group(predictions, "year").to_csv(results_dir / "metrics_by_year.csv", index=False, float_format="%.8f")
    metrics_by_group(seed_predictions, "seed").to_csv(results_dir / "metrics_seeds.csv", index=False, float_format="%.8f")

    run_info = {
        "mode": "quick" if args.quick else "full",
        "finished_at": datetime.now().isoformat(timespec="seconds"),
        "duration_seconds": round(time.perf_counter() - start_time, 1),
        "n_windows": len(windows),
        "n_test_days": len(predictions),
        "feature_table_days": len(feature_table),
        "feature_table_first_day": str(feature_table.index.min().date()),
        "feature_table_last_day": str(feature_table.index.max().date()),
        "seeds": seeds,
        "tuning_seeds": tuning_seeds,
        "max_epochs": max_epochs,
        "chosen_config": settings,
        "platform": platform.platform(),
        "libraries": library_versions(),
    }
    save_json(run_info, results_dir / "run_info.json")
    print(f"MAE = {metrics['mae_usd']:.3f} USD, RMSE = {metrics['rmse_usd']:.3f} USD, "
          f"MAPE = {100 * metrics['mape']:.2f}%, trafność kierunku = {100 * metrics['accuracy']:.1f}%")
    print(f"Gotowe. Czas: {run_info['duration_seconds']} s. Wyniki w {results_dir}")


if __name__ == "__main__":
    main()
