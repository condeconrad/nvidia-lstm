"""Aplikacja okienkowa pokazująca dane, prognozy ceny i ocenę modelu.

Aplikacja niczego nie uczy i niczego nie liczy od nowa. Czyta tylko pliki z katalogów data/ i results/,
które wcześniej zapisał eksperyment (python -m src.run_experiment).

Uruchomienie: python app/app.py
"""

import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import numpy as np
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.dates import DateFormatter
from matplotlib.figure import Figure

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"
RESULTS_DIR = PROJECT_DIR / "results"

# Kolory i czcionka całej aplikacji: białe tło, szarości i jeden kolor akcentu.
WHITE = "#FFFFFF"
PANEL = "#F5F6F8"
LINE = "#E2E5EA"
TEXT = "#1E2430"
MUTED = "#6B7280"
ACCENT = "#1F4E8C"
FONT = "Helvetica"
ALL_PERIOD = "cały okres"


# ---------------------------------------------------------------- czytanie plików

def load_results() -> dict:
    """Czyta wszystkie pliki potrzebne aplikacji i zwraca je w jednym słowniku."""
    with open(RESULTS_DIR / "metrics.json", encoding="utf-8") as handle:
        metrics = json.load(handle)
    with open(RESULTS_DIR / "run_info.json", encoding="utf-8") as handle:
        run_info = json.load(handle)
    return {
        "prices": pd.read_csv(DATA_DIR / "NVDA.csv", index_col="Date", parse_dates=["Date"]),
        "predictions": pd.read_csv(RESULTS_DIR / "predictions.csv", index_col="date", parse_dates=["date"]),
        "metrics": metrics,
        "metrics_by_year": pd.read_csv(RESULTS_DIR / "metrics_by_year.csv"),
        "run_info": run_info,
    }


def metrics_for_period(results: dict, period: str) -> dict:
    """Zwraca miary dla całego okresu testowego albo dla wybranego roku."""
    if period == ALL_PERIOD:
        return results["metrics"]
    by_year = results["metrics_by_year"]
    return by_year[by_year["year"] == int(period)].iloc[0].to_dict()


def select_period(table: pd.DataFrame, period: str) -> pd.DataFrame:
    """Zwraca wiersze tabeli z wybranego roku albo całą tabelę."""
    if period == ALL_PERIOD:
        return table
    return table[table.index.year == int(period)]


# ---------------------------------------------------------------- formatowanie liczb po polsku

def number(value: float, digits: int) -> str:
    return f"{value:.{digits}f}".replace(".", ",").replace("-", "−")


def percent(value: float, digits: int = 1) -> str:
    return number(100 * value, digits) + "%"


def dollars(value: float) -> str:
    return number(value, 2) + " USD"


def polish_date(text: str) -> str:
    """Zamienia datę zapisaną jako 2026-12-31 na 31.12.2026."""
    year, month, day = text[:10].split("-")
    return f"{day}.{month}.{year}"


# ---------------------------------------------------------------- elementy okna

def add_description(parent, text: str) -> None:
    """Jedno lub dwa zdania na górze zakładki: co na niej widać."""
    ttk.Label(parent, text=text, style="Description.TLabel", wraplength=1080, justify="left").pack(
        anchor="w", padx=28, pady=(18, 10)
    )


def add_period_selector(parent, periods: list[str], on_change) -> ttk.Combobox:
    """Lista rozwijana z wyborem okresu. Po zmianie wyboru wywołuje funkcję on_change."""
    row = ttk.Frame(parent)
    row.pack(anchor="w", padx=28, pady=(0, 10))
    ttk.Label(row, text="Okres", style="Caption.TLabel").pack(side="left", padx=(0, 10))
    selector = ttk.Combobox(row, values=periods, state="readonly", width=14, font=(FONT, 13))
    selector.set(periods[0])
    selector.bind("<<ComboboxSelected>>", lambda event: on_change())
    selector.pack(side="left")
    return selector


def add_tiles(parent, captions: list[str]) -> list[ttk.Label]:
    """Rząd kafelków z liczbami. Zwraca etykiety wartości, żeby dało się je później podmienić."""
    row = ttk.Frame(parent)
    row.pack(fill="x", padx=28, pady=(0, 12))
    values = []
    for position, caption in enumerate(captions):
        tile = tk.Frame(row, background=WHITE, highlightbackground=LINE, highlightthickness=1)
        tile.grid(row=0, column=position, sticky="nsew", padx=(0, 10))
        row.columnconfigure(position, weight=1, uniform="tiles")
        ttk.Label(tile, text=caption, style="TileCaption.TLabel").pack(anchor="w", padx=14, pady=(10, 0))
        value = ttk.Label(tile, text="–", style="TileValue.TLabel")
        value.pack(anchor="w", padx=14, pady=(2, 10))
        values.append(value)
    return values


def add_chart(parent, height: float):
    """Pusty wykres matplotlib osadzony w oknie. Zwraca osie i płótno."""
    figure = Figure(figsize=(10, height), dpi=100, facecolor=WHITE, layout="constrained")
    axes = figure.add_subplot()
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=(0, 8))
    return axes, canvas


def style_axes(axes, y_label: str) -> None:
    """Wspólny wygląd wykresów: bez górnej i prawej ramki, delikatna siatka pozioma."""
    for side in ("top", "right"):
        axes.spines[side].set_visible(False)
    axes.spines["left"].set_color(LINE)
    axes.spines["bottom"].set_color(LINE)
    axes.grid(axis="y", color=LINE, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(colors=MUTED, labelsize=9)
    axes.xaxis.set_major_formatter(DateFormatter("%m.%Y"))
    axes.set_ylabel(y_label, color=MUTED, fontsize=10)


def add_table(parent, headers: list[str], widths: list[int], height: int) -> ttk.Treeview:
    """Tabela z nagłówkami; liczby wyrównane do prawej strony."""
    table = ttk.Treeview(parent, columns=headers, show="headings", height=height)
    for header, width in zip(headers, widths):
        table.heading(header, text=header, anchor="e")
        table.column(header, width=width, anchor="e")
    return table


# ---------------------------------------------------------------- zakładka 1: dane

def build_data_tab(parent, results: dict) -> None:
    prices = results["prices"]
    add_description(parent, "Dzienne ceny zamknięcia akcji NVIDIA (symbol NVDA) pobrane z serwisu Yahoo Finance. "
                            "Ceny są skorygowane o podziały akcji i dywidendy.")
    years = [str(year) for year in sorted(prices.index.year.unique())]
    tiles = add_tiles(parent, ["Liczba sesji", "Pierwsza sesja", "Ostatnia sesja", "Cena najniższa", "Cena najwyższa"])
    selector = add_period_selector(parent, [ALL_PERIOD] + years, lambda: refresh())
    axes, canvas = add_chart(parent, 4.6)

    def refresh() -> None:
        part = select_period(prices, selector.get())
        tiles[0].config(text=str(len(part)))
        tiles[1].config(text=part.index.min().strftime("%d.%m.%Y"))
        tiles[2].config(text=part.index.max().strftime("%d.%m.%Y"))
        tiles[3].config(text=dollars(part["Close"].min()))
        tiles[4].config(text=dollars(part["Close"].max()))
        axes.clear()
        axes.plot(part.index, part["Close"], color=ACCENT, linewidth=1.4)
        style_axes(axes, "cena zamknięcia [USD]")
        canvas.draw()

    refresh()


# ---------------------------------------------------------------- zakładka 2: prognozy

def build_forecast_tab(parent, results: dict) -> None:
    predictions = results["predictions"]
    add_description(parent, "Prognoza ceny zamknięcia na następną sesję. Każdy wiersz tabeli to jeden dzień: cena z tego "
                            "dnia, cena prognozowana na następną sesję, cena, która faktycznie padła, i błąd prognozy.")
    years = [str(year) for year in sorted(predictions.index.year.unique(), reverse=True)]
    selector = add_period_selector(parent, years + [ALL_PERIOD], lambda: refresh())
    axes, canvas = add_chart(parent, 3.3)
    table = add_table(parent, ["Dzień prognozy", "Cena w tym dniu", "Prognoza na następną sesję",
                               "Cena rzeczywista", "Błąd [USD]", "Błąd [%]"], [140, 150, 210, 150, 120, 110], height=7)
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y", pady=(0, 16), padx=(0, 20))
    table.pack(fill="x", padx=(28, 0), pady=(0, 16))

    def refresh() -> None:
        part = select_period(predictions, selector.get())
        axes.clear()
        axes.plot(part.index, part["close_next"], color=MUTED, linewidth=1.2, label="cena rzeczywista")
        axes.plot(part.index, part["price_pred"], color=ACCENT, linewidth=1.2, label="cena prognozowana")
        style_axes(axes, "cena następnej sesji [USD]")
        axes.legend(frameon=False, fontsize=9, loc="upper left")
        canvas.draw()
        table.delete(*table.get_children())
        for day, row in part.iloc[::-1].iterrows():      # najnowsze dni na górze
            error = row["close_next"] - row["price_pred"]      # błąd: cena rzeczywista minus prognozowana
            table.insert("", "end", values=(day.strftime("%d.%m.%Y"), number(row["close"], 2),
                                            number(row["price_pred"], 2), number(row["close_next"], 2),
                                            number(error, 2), percent(abs(error) / row["close_next"], 2)))

    refresh()


# ---------------------------------------------------------------- zakładka 3: ocena modelu

def draw_confusion_matrix(axes, metrics: dict) -> None:
    """Rysuje macierz pomyłek 2 × 2. Wiersze: co się stało naprawdę. Kolumny: co wskazywała prognoza."""
    matrix = np.array([[metrics["true_up"], metrics["false_down"]],
                       [metrics["false_up"], metrics["true_down"]]])
    axes.imshow(matrix, cmap="Blues", vmin=0, vmax=matrix.max() * 1.6)
    axes.set_xticks([0, 1], ["prognoza:\nwzrost", "prognoza:\nspadek"])
    axes.set_yticks([0, 1], ["rzeczywiście:\nwzrost", "rzeczywiście:\nspadek"])
    axes.tick_params(length=0, labelsize=10, colors=TEXT)
    for row in range(2):
        for column in range(2):
            share = matrix[row, column] / matrix.sum()
            axes.text(column, row, f"{matrix[row, column]}\n{percent(share)}", ha="center", va="center",
                      fontsize=13, color=TEXT)
    for spine in axes.spines.values():
        spine.set_visible(False)


def build_evaluation_tab(parent, results: dict) -> None:
    add_description(parent, "Błędy prognozowanej ceny w okresie testowym 2020–2025 oraz, pomocniczo, kierunek: czy prognoza "
                            "wskazała cenę po właściwej stronie ceny z dnia prognozy. Typowa zmiana dzienna to przeciętna "
                            "różnica cen między sąsiednimi sesjami; służy jako punkt odniesienia dla błędów.")
    years = [str(year) for year in results["metrics_by_year"]["year"]]
    selector = add_period_selector(parent, [ALL_PERIOD] + years, lambda: refresh())
    tiles = add_tiles(parent, ["MAE", "RMSE", "MAPE", "Typowa zmiana dzienna", "Trafność kierunku"])

    columns = ttk.Frame(parent)
    columns.pack(fill="both", expand=True, padx=28, pady=(0, 16))
    left = ttk.Frame(columns)
    left.pack(side="left", fill="y")
    ttk.Label(left, text="Macierz pomyłek kierunku", style="Caption.TLabel").pack(anchor="w", pady=(4, 0))
    figure = Figure(figsize=(4.2, 3.5), dpi=100, facecolor=WHITE, layout="constrained")
    matrix_axes = figure.add_subplot()
    matrix_canvas = FigureCanvasTkAgg(figure, master=left)
    matrix_canvas.get_tk_widget().pack()

    right = ttk.Frame(columns)
    right.pack(side="left", fill="both", expand=True, padx=(24, 0))
    ttk.Label(right, text="Kolejne lata", style="Caption.TLabel").pack(anchor="w", pady=(4, 8))
    table = add_table(right, ["Rok", "Dni", "MAE [USD]", "MAPE", "Typowa zmiana", "Trafność kierunku",
                              "Prognozy wzrostu"], [50, 50, 90, 70, 115, 135, 125], height=6)
    for _, row in results["metrics_by_year"].iterrows():
        table.insert("", "end", values=(int(row["year"]), int(row["n_days"]), number(row["mae_usd"], 2),
                                        percent(row["mape"], 2), percent(row["daily_move_mean_pct"], 2),
                                        percent(row["accuracy"]), percent(row["share_up_pred"])))
    table.pack(anchor="w")
    metrics = results["metrics"]
    ttk.Label(right, style="Note.TLabel", wraplength=620, justify="left",
              text=f"W całym okresie testowym cena nie spadła w {percent(metrics['share_up_true'])} dni, a prognoza "
                   f"wskazywała wzrost w {percent(metrics['share_up_pred'])} dni. Trafność kierunku trzeba czytać razem "
                   f"z tymi dwiema liczbami.").pack(anchor="w", pady=(12, 0))

    def refresh() -> None:
        selected = metrics_for_period(results, selector.get())
        tiles[0].config(text=dollars(selected["mae_usd"]))
        tiles[1].config(text=dollars(selected["rmse_usd"]))
        tiles[2].config(text=percent(selected["mape"], 2))
        tiles[3].config(text=percent(selected["daily_move_mean_pct"], 2))
        tiles[4].config(text=percent(selected["accuracy"]))
        matrix_axes.clear()
        draw_confusion_matrix(matrix_axes, selected)
        matrix_canvas.draw()

    refresh()


# ---------------------------------------------------------------- zakładka 4: o projekcie

def build_about_tab(parent, results: dict) -> None:
    info = results["run_info"]
    settings = info["chosen_config"]
    sections = [
        ("Co jest prognozowane",
         "Cena zamknięcia akcji NVIDIA na następną sesję. Sieć wyznacza, o ile procent cena zmieni się względem ceny "
         "z dnia prognozy, a aplikacja przelicza tę zmianę na cenę w dolarach."),
        ("Dane",
         f"Notowania dzienne z lat 2015–2025. Po odrzuceniu pierwszej i ostatniej sesji zostaje "
         f"{info['feature_table_days']} dni, od {polish_date(info['feature_table_first_day'])} do "
         f"{polish_date(info['feature_table_last_day'])}."),
        ("Sieć",
         f"Sieć LSTM. Liczba warstw: {settings['layers']}, neuronów w warstwie: {settings['units']}. Na wejściu "
         f"{settings['window']} ostatnich sesji (dzienna zmiana ceny i dzienna zmiana wolumenu). Ustawienia wybrano "
         f"na danych z 2019 r."),
        ("Test",
         f"Lata 2020–2025: {info['n_test_days']} dni w {info['n_windows']} kwartałach. Przed każdym kwartałem sieć była "
         f"uczona od nowa na wszystkich wcześniejszych danych. Prognoza to średnia z {len(info['seeds'])} uczeń sieci."),
        ("Obliczenia",
         f"Wykonano {polish_date(info['finished_at'])}. Czas: {number(info['duration_seconds'] / 60, 1)} min. "
         f"TensorFlow {info['libraries']['tensorflow']}, Keras {info['libraries']['keras']}."),
    ]
    for caption, text in sections:
        ttk.Label(parent, text=caption, style="Caption.TLabel").pack(anchor="w", padx=28, pady=(18, 2))
        ttk.Label(parent, text=text, style="Body.TLabel", wraplength=1000, justify="left").pack(anchor="w", padx=28)


# ---------------------------------------------------------------- okno główne

def configure_styles(root) -> None:
    """Wygląd elementów okna: białe tło, płaskie zakładki, jedna czcionka."""
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background=WHITE, foreground=TEXT, font=(FONT, 13))
    style.configure("TFrame", background=WHITE)
    style.configure("Header.TFrame", background=ACCENT)
    style.configure("Title.TLabel", background=ACCENT, foreground=WHITE, font=(FONT, 20, "bold"))
    style.configure("Subtitle.TLabel", background=ACCENT, foreground="#D5E0EF", font=(FONT, 12))
    style.configure("Description.TLabel", font=(FONT, 13), foreground=TEXT)
    style.configure("Body.TLabel", font=(FONT, 13), foreground=TEXT)
    style.configure("Note.TLabel", font=(FONT, 12), foreground=MUTED)
    style.configure("Caption.TLabel", font=(FONT, 11, "bold"), foreground=MUTED)
    style.configure("TileCaption.TLabel", background=WHITE, font=(FONT, 11), foreground=MUTED)
    style.configure("TileValue.TLabel", background=WHITE, font=(FONT, 19, "bold"), foreground=TEXT)
    style.configure("TNotebook", background=WHITE, borderwidth=0, tabmargins=(20, 10, 0, 0))
    style.configure("TNotebook.Tab", background=WHITE, foreground=MUTED, padding=(18, 8), font=(FONT, 13),
                    borderwidth=0, focuscolor=WHITE)
    style.map("TNotebook.Tab", foreground=[("selected", ACCENT)], background=[("selected", PANEL)])
    style.configure("Treeview", background=WHITE, fieldbackground=WHITE, rowheight=26, font=(FONT, 12), borderwidth=0)
    style.configure("Treeview.Heading", background=PANEL, foreground=TEXT, font=(FONT, 11, "bold"), relief="flat")
    style.map("Treeview", background=[("selected", PANEL)], foreground=[("selected", TEXT)])


def build_window(results: dict):
    """Tworzy okno aplikacji z nagłówkiem i czterema zakładkami."""
    root = tk.Tk()
    root.title("Prognozowanie ceny akcji NVIDIA siecią LSTM")
    root.geometry("1180x800")
    root.configure(background=WHITE)
    configure_styles(root)

    header = ttk.Frame(root, style="Header.TFrame")
    header.pack(fill="x")
    ttk.Label(header, text="Prognozowanie ceny akcji NVIDIA siecią LSTM", style="Title.TLabel").pack(
        anchor="w", padx=28, pady=(16, 0))
    ttk.Label(header, text="Prognoza ceny zamknięcia na następną sesję i ocena jej dokładności w latach 2020–2025",
              style="Subtitle.TLabel").pack(anchor="w", padx=28, pady=(2, 14))

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)
    tabs = [("Dane", build_data_tab), ("Prognozy", build_forecast_tab),
            ("Ocena modelu", build_evaluation_tab), ("O projekcie", build_about_tab)]
    for title, build in tabs:
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=title)
        build(frame, results)
    return root, notebook


def main() -> None:
    root, _ = build_window(load_results())
    root.mainloop()


if __name__ == "__main__":
    main()
