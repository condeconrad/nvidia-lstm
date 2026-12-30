# Architektura

Program składa się z ośmiu małych modułów w `src/` i jednej aplikacji w `app/`. Każdy moduł robi jedną rzecz.

```mermaid
flowchart LR
    YF[Yahoo Finance] --> data[data.py]
    data --> csv[(data/raw/NVDA.csv)]
    csv --> features[features.py]
    features --> tuning[tuning.py]
    features --> windows[windows.py]
    tuning --> run[run_experiment.py]
    windows --> run
    model[model.py] --> tuning
    model --> run
    metrics[metrics.py] --> tuning
    metrics --> run
    run --> results[(results/)]
    csv --> app[app/app.py]
    results --> app
```

| Moduł | Co robi | Najważniejsze funkcje |
|---|---|---|
| `src/config.py` | trzyma wszystkie parametry | stałe, np. `TEST_START`, `SEEDS`, `MAX_EPOCHS` |
| `src/data.py` | pobiera i zapisuje notowania, sprawdza kompletność pliku | `get_prices`, `validate_prices` |
| `src/features.py` | liczy wielkości wejściowe i wartość docelową, przelicza zmianę na cenę | `build_feature_table`, `forecast_price` |
| `src/model.py` | sieć LSTM ze standaryzacją danych | klasa `LstmModel` (`fit`, `predict`), `make_sequences` |
| `src/windows.py` | dzieli dane na uczące i testowe dla każdego kwartału | `make_windows` |
| `src/tuning.py` | wybiera ustawienia sieci na danych z 2019 r. | `run_tuning`, `chosen_settings` |
| `src/metrics.py` | liczy miary oceny | `compute_metrics` |
| `src/run_experiment.py` | uruchamia całość i zapisuje wyniki | `main`, `run_test`, `average_seeds` |
| `app/app.py` | pokazuje dane, prognozy i miary w oknie | `load_results`, `build_window`, cztery funkcje `build_..._tab` |

## Przepływ danych krok po kroku

1. `get_prices()` zwraca tabelę notowań: jeden wiersz na sesję, kolumny Open, High, Low, Close, Volume.
2. `build_feature_table()` zamienia ją na tabelę z kolumnami `close`, `price_change`, `volume_change`, `close_next`
   i `target`. Pierwsza sesja nie ma dnia poprzedniego, a ostatnia następnego, więc obie odpadają.
3. `run_tuning()` uczy 8 wariantów ustawień po 3 razy i wybiera ten o najniższym błędzie MAPE ceny na 2019 r.
4. `make_windows()` zwraca 24 okna. Okno to nazwa kwartału, dni uczące (wszystkie przed kwartałem) i dni testowe.
5. `run_test()` dla każdego ziarna i każdego okna tworzy nową sieć, uczy ją (`fit`) i prognozuje (`predict`).
6. `average_seeds()` uśrednia prognozowaną zmianę z pięciu uczeń i przelicza ją na cenę (`forecast_price`).
7. `compute_metrics()` liczy miary dla całości, dla lat i dla każdego uczenia.
8. Aplikacja czyta gotowe pliki. Nie importuje niczego z `src/` i nie potrzebuje TensorFlow.

## Co dzieje się w `LstmModel.fit`

1. Ustawienie ziarna losowości.
2. Podział dni uczących: pierwsze 80% do uczenia wag, ostatnie 20% do walidacji.
3. Standaryzacja wielkości wejściowych i wartości docelowej, z parametrami policzonymi tylko na pierwszych 80%.
4. Pocięcie tabeli na ciągi kolejnych sesji; odpowiedzią dla ciągu jest zmiana ceny po jego ostatnim dniu.
5. Zbudowanie sieci i uczenie z wczesnym zatrzymaniem.
6. Zapamiętanie ostatnich dni uczących, bo pierwszy dzień testowy potrzebuje pełnego ciągu wejściowego.
