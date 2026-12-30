"""Wszystkie parametry projektu w jednym miejscu.

Pozostałe moduły importują stąd daty, nazwy cech i ustawienia sieci. Dzięki temu zmiana jednej liczby
w tym pliku zmienia zachowanie całego programu.
"""

from pathlib import Path

# --- Katalogi ---------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"
RESULTS_DIR = PROJECT_DIR / "results"
QUICK_RESULTS_DIR = PROJECT_DIR / "results_quick"   # wyniki trybu --quick, żeby nie nadpisać właściwych

# --- Dane -------------------------------------------------------------------
TICKER = "NVDA"
DOWNLOAD_START = "2015-01-01"
# W yfinance dzień końcowy nie jest pobierany, więc podajemy 16 stycznia, żeby dostać dane do 15 stycznia.
# Kilka sesji z 2026 r. jest potrzebnych po to, żeby ostatni dzień 2025 r. miał znaną cenę następnej sesji.
DOWNLOAD_END = "2026-01-16"

# --- Cechy i wartość docelowa -----------------------------------------------
FEATURES = ["price_change", "volume_change"]   # wejście sieci: dzienna zmiana ceny i dzienna zmiana wolumenu
TARGET = "target"                              # czego uczy się sieć: zmiana ceny z dnia t na dzień t+1

# --- Okres testowy ----------------------------------------------------------
TEST_START = "2020-01-01"
TEST_END = "2025-12-31"

# --- Sieć LSTM --------------------------------------------------------------
BATCH_SIZE = 32             # ile przykładów sieć widzi przed jedną poprawką wag
MAX_EPOCHS = 50             # górny limit epok; zwykle uczenie kończy się wcześniej
PATIENCE = 5                # po tylu epokach bez poprawy na danych walidacyjnych uczenie się zatrzymuje
DROPOUT = 0.2               # odsetek losowo wyłączanych neuronów w czasie uczenia
VALIDATION_FRACTION = 0.2   # ostatnie 20% dni uczących służy tylko do wczesnego zatrzymania
SEEDS = [0, 1, 2, 3, 4]     # sieć uczymy 5 razy z różnymi ziarnami losowości i uśredniamy prognozy

# --- Dobór ustawień sieci (raz, przed testem) -------------------------------
TUNING_WINDOWS = [20, 60]   # długość okna: ile ostatnich dni widzi sieć
TUNING_UNITS = [32, 64]     # liczba neuronów w warstwie LSTM
TUNING_LAYERS = [1, 2]      # liczba warstw LSTM
TUNING_TRAIN_END = "2018-12-31"    # uczenie na danych do końca 2018 r.
TUNING_EVAL_START = "2019-01-01"   # ocena na roku 2019
TUNING_EVAL_END = "2019-12-31"
TUNING_SEEDS = [0, 1, 2]

# --- Tryb szybki (--quick): tylko sprawdzenie, że program działa -------------
QUICK_WINDOWS = 2
QUICK_SEEDS = [0]
QUICK_MAX_EPOCHS = 5
