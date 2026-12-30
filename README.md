# Prognozowanie ceny akcji NVIDIA siecią LSTM

Projekt dyplomowy (informatyka, Uniwersytet WSB Merito). Autorzy: Konrad Kowalewski, Stanisław Kucia, Kacper Langa.

Program uczy sieć neuronową LSTM na dziennych notowaniach akcji NVIDIA (NVDA), prognozuje cenę zamknięcia na następną
sesję, ocenia prognozy z lat 2020–2025 i pokazuje wyniki w aplikacji okienkowej.

## Instalacja (macOS)

```bash
cd praca-lstm
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uruchomienie

Wszystkie polecenia wpisujemy w katalogu projektu, przy włączonym środowisku `.venv`.

| Co | Polecenie |
|---|---|
| Szybkie sprawdzenie, że program działa (około 1 minuty) | `python -m src.run_experiment --quick` |
| Pełne obliczenia (około 20 minut) | `python -m src.run_experiment` |
| Aplikacja | `python app/app.py` |

Dane leżą w `data/raw/NVDA.csv` i nie są pobierane ponownie. Żeby pobrać je od nowa z Yahoo Finance, trzeba dodać
flagę `--refresh` (wtedy wyniki mogą się nieznacznie zmienić, bo dostawca koryguje ceny historyczne).

Tryb `--quick` zapisuje wyniki do `results_quick/` i nie zmienia katalogu `results/`.

## Co jest prognozowane

Prognozowaną wielkością jest cena zamknięcia następnej sesji. Sieć wyznacza, o ile procent cena zmieni się względem
ceny z dnia prognozy, a program przelicza tę zmianę na cenę:

    cena prognozowana = cena z dnia prognozy × (1 + prognozowana zmiana)

Sieć dostaje zmiany procentowe, a nie ceny w dolarach, ponieważ cena akcji wzrosła w badanym okresie z około 0,5 do
ponad 180 dolarów i jej poziom z różnych lat jest nieporównywalny.

## Jak działa program

1. `src/data.py` czyta notowania i sprawdza, czy plik jest kompletny.
2. `src/features.py` liczy dwie wielkości wejściowe (dzienną zmianę ceny i dzienną zmianę wolumenu) oraz wartość
   docelową (zmianę ceny na następną sesję).
3. `src/tuning.py` wybiera ustawienia sieci spośród 8 wariantów: uczenie na danych do końca 2018 r., ocena na 2019 r.
4. `src/windows.py` dzieli lata 2020–2025 na 24 kwartały. Przed każdym kwartałem sieć (`src/model.py`) uczy się
   od nowa na wszystkich wcześniejszych sesjach i prognozuje każdy dzień kwartału.
5. `src/metrics.py` liczy miary błędu ceny (MAE, RMSE, MAPE) oraz, pomocniczo, macierz pomyłek kierunku.
6. `src/run_experiment.py` uruchamia całość i zapisuje pliki w `results/`.
7. `app/app.py` czyta pliki z `data/` i `results/` i pokazuje je w czterech zakładkach.

Wszystkie parametry są w `src/config.py`.

## Pliki wyników (`results/`)

| Plik | Zawartość |
|---|---|
| `predictions.csv` | dla każdego dnia testowego: cena z dnia prognozy, cena następnej sesji, cena prognozowana |
| `predictions_seeds.csv` | prognozy każdego z pięciu uczeń sieci osobno |
| `metrics.json` | miary dla całego okresu testowego |
| `metrics_by_year.csv` | miary dla każdego roku |
| `metrics_seeds.csv` | miary dla każdego uczenia |
| `tuning.csv`, `chosen_config.json` | wybór ustawień sieci i wybrane ustawienia |
| `training_log.csv` | liczba epok i czas każdego uczenia |
| `run_info.json` | data obliczeń, czas trwania, wersje bibliotek |

## Dokumentacja

- `docs/SPECYFIKACJA.md`: ustalenia projektu,
- `docs/ARCHITEKTURA.md`: moduły i przepływ danych,
- `docs/BIBLIOGRAFIA.md`: arkusz analizy źródeł.
