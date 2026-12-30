# Arkusz analizy źródeł

Arkusz pokazuje dla każdego źródła użytego w pracy: jaką tezę z niego zaczerpnięto i w którym miejscu źródła
się ona znajduje. W tekście pracy tezy są podane własnymi słowami, z odnośnikiem w nawiasie (nazwisko, rok).
Źródła spoza tej listy nie są używane.

## Publikacje książkowe i rozprawy

### Hyndman R.J., Athanasopoulos G. (2021). Forecasting: principles and practice (wyd. 3). OTexts.

https://otexts.com/fpp3/ (dostęp: 30.12.2026). Wersja internetowa nie ma numerów stron, dlatego podano sekcje.

| Teza w pracy | Miejsce w źródle |
|---|---|
| Dokładność prognoz ocenia się na danych, których nie użyto do dopasowania modelu; dane dzieli się na uczące i testowe | sekcja 5.8, część „Training and test sets” |
| Błąd prognozy to różnica między wartością rzeczywistą a prognozowaną | sekcja 5.8, część „Forecast errors” |
| Wzory MAE i RMSE; obie miary są w jednostkach danych | sekcja 5.8, część „Scale-dependent errors” |
| Wzór MAPE; miary nie da się policzyć przy wartości zero, daje skrajne wartości blisko zera i wymaga skali z sensownym zerem | sekcja 5.8, część „Percentage errors” |
| Dane uczące zawierają tylko obserwacje wcześniejsze niż testowe | sekcja 5.10 |
| Definicja szeregu stacjonarnego | sekcja 9.1 |
| Dzienna zmiana ceny akcji Google jest w zasadzie losowa i nie zależy od zmian z poprzednich dni | sekcja 9.1, część „Differencing” |

### Malczewski J. (2023). Modele i algorytmy głębokiego uczenia w analizie szeregów czasowych cen mleka w proszku.

Rozprawa doktorska, Federacja Naukowa WSB-DSW Merito. https://bip.federacja.merito.pl/attachments/115/download
(dostęp: 8.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Dropout to losowe pomijanie części neuronów w trakcie uczenia | s. 85 |
| Sieci rekurencyjne przekazują wynik z poprzedniego kroku na wejście | podrozdział 1.4.7.4, s. 101–102 |
| Komórka LSTM ma trzy bramki | s. 132 |
| Wzory RMSE i MAE | s. 39 i 93 |

### Morkowski J. (2022). Metoda neuronowo-rozmyta w prognozowaniu kierunku zmian wybranych kursów walutowych.

Rozprawa doktorska, Uniwersytet Ekonomiczny w Poznaniu. https://wbc.poznan.pl/dlibra/publication/edition/519279
(dostęp: 8.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Trafność to odsetek poprawnych prognoz kierunku | s. 88 |
| Komórka LSTM ma trzy bramki; bramka nadaje informacji wagę od 0 do 1 | podrozdział 2.5.3, s. 58–60 |
| Wzory na stan komórki i wyjście komórki | s. 58–61 |

### Sowiński R., Pawłowski P. (2023). Metodyka projektu dyplomowego. Uniwersytet WSB Merito.

Materiały dydaktyczne do przedmiotu.

| Teza w pracy | Miejsce w źródle |
|---|---|
| Podział na metody, techniki i narzędzia badawcze oraz ich przyporządkowanie | rozdział 4 |
| Cele formułowane zgodnie z zasadą S.M.A.R.T.; rodzaje celów | rozdział 3 |

### Tadeusiewicz R., Gąciarz T., Borowik B., Leper B. (2007). Odkrywanie właściwości sieci neuronowych przy użyciu programów w języku C#.

Polska Akademia Umiejętności. https://bibliotekanauki.pl/books/1377771.pdf (dostęp: 9.11.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| W uczeniu z nauczycielem sieć dostaje pary: dane wejściowe i poprawną odpowiedź; wagi są stopniowo poprawiane na podstawie błędu | podrozdziały 3.1 i 3.3 |

### Tadeusiewicz R., Szaleniec M. (2015). Leksykon sieci neuronowych.

Wydawnictwo Fundacji Projekt Nauka. https://jbc.bj.uj.edu.pl/Content/340901 (dostęp: 8.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Neuron to element przetwarzający informacje, z wieloma wejściami i jednym wyjściem | hasło „Neuron”, s. 56 |
| Sieć uczy się na przykładach i uogólnia | hasło „Sieć neuronowa”, s. 94 |
| Epoka to jednorazowe użycie wszystkich przypadków uczących | hasło „Epoka”, s. 31 |
| Przeuczenie | hasło „Przeuczenie”, s. 78 |
| Zbiór walidacyjny to około 20% zbioru uczącego; wzrost błędu walidacyjnego kończy uczenie | hasło „Zbiór walidacyjny”, s. 131 |

## Artykuły i rozdziały

### Fama E.F. (1970). Efficient Capital Markets: A Review of Theory and Empirical Work.

The Journal of Finance, 25(2), 383–417.

| Teza w pracy | Miejsce w źródle |
|---|---|
| Rynek jest efektywny, gdy ceny w pełni odzwierciedlają dostępną informację | s. 383 |
| W słabej formie zbiorem informacji są tylko ceny historyczne | s. 383 i 388 |
| Model rynku efektywnego jest hipotezą skrajną i nie musi być dosłownie prawdziwy | s. 388 |

### Fischer T., Krauss C. (2017). Deep learning with long short-term memory networks for financial market predictions.

FAU Discussion Papers in Economics, 11/2017. https://www.iwf.rw.fau.de/files/2015/12/11-2017.pdf (dostęp: 8.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Średnią i odchylenie do standaryzacji wyznacza się tylko z danych uczących | sekcja 3.2.1 |
| Sieć uczono z wczesnym zatrzymaniem | sekcja 3.3 |
| Dane: akcje z indeksu S&P 500, lata 1992–2015; wejściem są standaryzowane dzienne zmiany cen | sekcje 2.1 i 3.2.1 |
| Po 2010 r. strategia po kosztach tylko utrzymywała kapitał | sekcja 4.1.4 |

### Gers F.A., Schmidhuber J., Cummins F. (2000). Learning to Forget: Continual Prediction with LSTM.

Neural Computation, 12(10), 2451–2471. https://doi.org/10.1162/089976600300015015 (streszczenie, dostęp: 30.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Bramka zapominania pozwala komórce LSTM nauczyć się usuwać informację, która przestała być potrzebna | streszczenie |

### Hochreiter S., Schmidhuber J. (1997). Long Short-Term Memory.

Neural Computation, 9(8), 1735–1780. http://www.bioinf.jku.at/publications/older/2604.pdf (dostęp: 8.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| W sieciach rekurencyjnych sygnał błędu przenoszony wstecz zanika | streszczenie |
| LSTM ma komórkę pamięci ze stałym przepływem błędu i bramki otwierające oraz zamykające dostęp do niej | streszczenie |
| Pierwotna komórka miała bramkę wejściową i wyjściową | opis architektury |

### Kingma D.P., Ba J. (2015). Adam: A Method for Stochastic Optimization.

3rd International Conference on Learning Representations (ICLR). https://arxiv.org/abs/1412.6980 (dostęp: 30.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Adam dostosowuje wielkość kroku na podstawie oszacowań momentów gradientu i wymaga niewielu ustawień | streszczenie |

### Kozdraj T. (2009). Using Artificial Neural Networks to Predict Stock Prices.

Acta Universitatis Lodziensis. Folia Oeconomica, 225. https://dspace.uni.lodz.pl/handle/11089/7700 (dostęp: 9.11.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Autor prognozował poziom cen 30 spółek z warszawskiej giełdy sieciami jednokierunkowymi | część empiryczna |
| Wśród wad sieci wymienił wrażliwość na szum i przeuczenie | wnioski |

### Srivastava N., Hinton G., Krizhevsky A., Sutskever I., Salakhutdinov R. (2014). Dropout: A Simple Way to Prevent Neural Networks from Overfitting.

Journal of Machine Learning Research, 15(56), 1929–1958. https://jmlr.org/papers/v15/srivastava14a.html
(streszczenie, dostęp: 30.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Losowe wyłączanie neuronów w trakcie uczenia zapobiega ich nadmiernemu dostosowaniu się do siebie nawzajem | streszczenie |

### Świercz W., Szostak R. (2024). Comparative Analysis of Predictive Models in Stock Market Price Forecasting.

W: M. Pauka, T. Słoński (red.), Finanse (s. 60–78). Wydawnictwo Uniwersytetu Ekonomicznego we Wrocławiu.
https://doi.org/10.15611/2024.90.1.05 (dostęp: 9.11.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Model uzyskał współczynnik determinacji 0,99996 na cenach minutowych S&P 500, a kierunek wskazywał poprawnie w 19% przypadków | tabela 4 i s. 75–76 |
| Wysokie dopasowanie do poziomu ceny nie oznacza użytecznej prognozy | s. 75–76 |

## Źródła internetowe i dokumentacja

### Keras (2026). Keras 3 API documentation.

https://keras.io/api/ (dostęp: 8.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Wczesne zatrzymanie ma parametr określający liczbę epok bez poprawy i może przywrócić najlepsze wagi | Callbacks: EarlyStopping |
| Domyślne tempo uczenia algorytmu Adam to 0,001 | Optimizers: Adam |

### NVIDIA Corporation (2024). Form 8-K, Current Report, 7 June 2024.

https://www.sec.gov/Archives/edgar/data/1045810/000104581024000144/nvda-20240607.htm (dostęp: 30.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Akcje są notowane na giełdzie Nasdaq pod symbolem NVDA | strona tytułowa raportu |
| Podział akcji dziesięć do jednego wszedł w życie 7 czerwca 2024 r.; notowanie po podziale od 10 czerwca 2024 r. | treść raportu |

### scikit-learn (2026). User Guide.

https://scikit-learn.org/stable/ (dostęp: 30.12.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Pole (i, j) macierzy pomyłek to liczba obserwacji z klasy i zaliczonych do klasy j | Metrics and scoring: Confusion matrix |
| Wzór standaryzacji | StandardScaler |

### Yahoo Finance (2026). NVIDIA Corporation (NVDA): Historical Data.

https://finance.yahoo.com/quote/NVDA/history/ (dostęp: 9.11.2026).

| Teza w pracy | Miejsce w źródle |
|---|---|
| Dzienne notowania akcji NVIDIA użyte w projekcie | dane pobrane biblioteką yfinance |
