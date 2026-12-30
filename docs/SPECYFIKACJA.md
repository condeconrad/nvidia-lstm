# Specyfikacja projektu

Prognozowanie ceny akcji NVIDIA siecią LSTM. Projekt dyplomowy (informatyka, Uniwersytet WSB Merito), autorzy:
Konrad Kowalewski, Stanisław Kucia, Kacper Langa. Ten plik zbiera ustalenia o projekcie.

## Cel projektu

Opracować aplikację, która siecią neuronową LSTM prognozuje cenę zamknięcia akcji NVIDIA (NVDA) na następną sesję,
oraz ocenić dokładność tych prognoz na sesjach z lat 2020–2025 miarami MAE, RMSE i MAPE. Miarą pomocniczą jest
kierunek (macierz pomyłek).

## Co jest prognozowane

- Prognozowana wielkość: cena zamknięcia następnej sesji, w dolarach.
- Sieć wyznacza zmianę procentową ceny z dnia t na dzień t+1: (C_{t+1} − C_t) / C_t.
- Cena prognozowana: C_t × (1 + prognozowana zmiana).
- Wielkości wejściowe: dzienna zmiana ceny i dzienna zmiana wolumenu z ostatnich sesji (do dnia t włącznie).
- Kierunek: wzrost, gdy cena prognozowana jest nie niższa niż cena z dnia prognozy; w przeciwnym razie spadek.

## Zasady projektu

1. Każda liczba pochodzi z uruchomienia kodu i jest zapisana w katalogu `results/`.
2. Źródła: wyłącznie pozycje z `docs/BIBLIOGRAFIA.md`.
3. Bez danych z przyszłości: prognoza na dzień t+1 korzysta wyłącznie z notowań do dnia t. Standaryzacja i wybór
   ustawień opierają się tylko na danych uczących.
4. Prostota: krótkie moduły, komentarze po polsku, wszystkie parametry w `src/config.py`.

## Dane i podział w czasie

- Notowania dzienne NVDA z serwisu Yahoo Finance, ceny skorygowane o podziały akcji i dywidendy.
- 2015–2018: uczenie przy wyborze ustawień sieci; 2019: porównanie 8 wariantów; 2020–2025: okres testowy.
- Okres testowy dzieli się na 24 kwartały. Przed każdym kwartałem sieć uczy się od nowa na wszystkich
  wcześniejszych sesjach.

## Sieć

- Warstwy: wejście (ciąg sesji × 2 wielkości), 1 lub 2 warstwy LSTM, dropout 0,2, jeden neuron wyjściowy.
- Uczenie: Adam, funkcja straty MAE, porcje po 32 przykłady, najwyżej 50 epok, wczesne zatrzymanie po 5 epokach
  bez poprawy; zbiór walidacyjny to ostatnie 20% dni uczących.
- Pięć uczeń z ziarnami 0–4; prognoza końcowa to średnia.

## Konwencje

- Python 3.12, środowisko `.venv`, obliczenia na procesorze (laptop bez karty graficznej).
- Nazwy w kodzie po angielsku; komentarze, dokumentacja i interfejs aplikacji po polsku.
- Biblioteki: pandas, numpy, yfinance, scikit-learn, tensorflow (Keras), matplotlib. Aplikacja: tkinter
  (biblioteka standardowa Pythona) i matplotlib.

## Struktura repozytorium

```
README.md
requirements.txt
src/
  config.py           # wszystkie parametry
  data.py             # pobranie i zapis notowań, kontrola kompletności pliku
  features.py         # wielkości wejściowe, wartość docelowa, przeliczenie zmiany na cenę
  model.py            # sieć LSTM (klasa LstmModel)
  windows.py          # podział na dane uczące i testowe, kwartał po kwartale
  tuning.py           # wybór ustawień sieci na danych z 2019 r.
  metrics.py          # MAE, RMSE, MAPE, macierz pomyłek, trafność, czułość
  run_experiment.py   # uruchamia całość i zapisuje results/
app/
  app.py              # aplikacja okienkowa (tylko czyta data/ i results/)
data/raw/             # NVDA.csv, metadata.json
results/              # wyniki w CSV i JSON
docs/
  SPECYFIKACJA.md     # ten plik
  ARCHITEKTURA.md     # moduły i przepływ danych
  BIBLIOGRAFIA.md     # arkusz analizy źródeł
```
