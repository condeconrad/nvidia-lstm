"""Sieć LSTM prognozująca zmianę ceny akcji na następny dzień.

Klasa LstmModel ma dwie metody:
- fit(train_data): uczy sieć na dniach uczących,
- predict(test_data): zwraca prognozowaną zmianę ceny dla każdego dnia testowego.

Prognozowaną cenę wylicza się z tej zmiany funkcją forecast_price z modułu features.

Budowa sieci: wejście (okno dni × liczba cech) -> 1 lub 2 warstwy LSTM -> Dropout -> jeden neuron wyjściowy.
"""

import numpy as np
import pandas as pd

from src import config


def set_seed(seed: int) -> None:
    """Ustawia ziarno losowości. To samo ziarno daje te same wagi początkowe, a więc ten sam wynik uczenia."""
    import keras
    import tensorflow as tf

    keras.utils.set_random_seed(seed)                 # ziarno dla modułów random, numpy i tensorflow
    tf.config.experimental.enable_op_determinism()    # obliczenia TensorFlow w powtarzalnej kolejności


def make_sequences(features: np.ndarray, window_size: int) -> np.ndarray:
    """Tnie tabelę cech na okna o długości window_size.

    Okno numer i zawiera wiersze od i do i + window_size - 1, czyli dany dzień i dni wcześniejsze.
    Wynik ma wymiary: liczba okien × window_size × liczba cech.
    """
    n_sequences = len(features) - window_size + 1
    return np.stack([features[i : i + window_size] for i in range(n_sequences)])


class LstmModel:
    """Sieć LSTM z biblioteki Keras razem ze skalowaniem danych."""

    def __init__(self, window_size: int, units: int, n_layers: int, seed: int, max_epochs: int = config.MAX_EPOCHS):
        self.window_size = window_size   # ile ostatnich dni widzi sieć
        self.units = units               # liczba neuronów w warstwie LSTM
        self.n_layers = n_layers         # liczba warstw LSTM
        self.seed = seed
        self.max_epochs = max_epochs
        self.feature_scaler = None
        self.target_scaler = None
        self.network = None
        self.train_tail = None           # ostatnie dni uczące, potrzebne do pierwszych okien testowych
        self.epochs_trained = 0

    def build_network(self):
        """Tworzy sieć: warstwy LSTM, Dropout i jeden neuron wyjściowy z prognozą."""
        import keras

        layers = [keras.layers.Input(shape=(self.window_size, len(config.FEATURES)))]
        for layer_number in range(self.n_layers):
            is_last = layer_number == self.n_layers - 1
            # Warstwa LSTM, po której jest kolejna warstwa LSTM, musi oddać wynik dla każdego dnia okna.
            layers.append(keras.layers.LSTM(self.units, return_sequences=not is_last))
        layers.append(keras.layers.Dropout(config.DROPOUT))
        layers.append(keras.layers.Dense(1))
        network = keras.Sequential(layers)
        network.compile(optimizer="adam", loss="mae")
        return network

    def fit(self, train_data: pd.DataFrame) -> None:
        """Uczy sieć. Ostatnie 20% dni uczących służy tylko do wczesnego zatrzymania."""
        import keras
        from sklearn.preprocessing import StandardScaler

        set_seed(self.seed)

        # Podział w kolejności czasu: pierwsze 80% dni do uczenia wag, ostatnie 20% do walidacji.
        n_fit_rows = int(round(len(train_data) * (1 - config.VALIDATION_FRACTION)))
        fit_rows = train_data.iloc[:n_fit_rows]

        # Skalowanie (odjęcie średniej, podzielenie przez odchylenie) wyznaczamy tylko z pierwszych 80% dni.
        self.feature_scaler = StandardScaler().fit(fit_rows[config.FEATURES].to_numpy())
        self.target_scaler = StandardScaler().fit(fit_rows[[config.TARGET]].to_numpy())
        features_scaled = self.feature_scaler.transform(train_data[config.FEATURES].to_numpy())
        target_scaled = self.target_scaler.transform(train_data[[config.TARGET]].to_numpy()).ravel()

        # Okno numer i kończy się na wierszu i + window_size - 1 i ma za cel target tego wiersza.
        sequences = make_sequences(features_scaled, self.window_size)
        targets = target_scaled[self.window_size - 1 :]
        n_fit_sequences = n_fit_rows - self.window_size + 1
        x_fit, y_fit = sequences[:n_fit_sequences], targets[:n_fit_sequences]
        x_val, y_val = sequences[n_fit_sequences:], targets[n_fit_sequences:]

        self.network = self.build_network()
        early_stopping = keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=config.PATIENCE, restore_best_weights=True
        )
        history = self.network.fit(
            x_fit,
            y_fit,
            validation_data=(x_val, y_val),
            epochs=self.max_epochs,
            batch_size=config.BATCH_SIZE,
            shuffle=True,
            callbacks=[early_stopping],
            verbose=0,
        )
        self.epochs_trained = len(history.history["loss"])
        # Pierwszy dzień testowy potrzebuje okna, które sięga do ostatnich dni uczących (to dane z przeszłości).
        self.train_tail = train_data.iloc[-(self.window_size - 1) :]

    def predict(self, test_data: pd.DataFrame) -> np.ndarray:
        """Zwraca prognozowaną zmianę ceny dla każdego dnia testowego, jako ułamek (0,01 oznacza 1%)."""
        combined = pd.concat([self.train_tail, test_data])
        features_scaled = self.feature_scaler.transform(combined[config.FEATURES].to_numpy())
        sequences = make_sequences(features_scaled, self.window_size)
        scaled_predictions = self.network.predict(sequences, batch_size=config.BATCH_SIZE, verbose=0)
        return self.target_scaler.inverse_transform(scaled_predictions).ravel()

    def n_parameters(self) -> int:
        """Liczba wag sieci."""
        return int(self.network.count_params())
