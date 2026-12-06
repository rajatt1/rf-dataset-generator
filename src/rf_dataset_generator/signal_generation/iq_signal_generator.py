import numpy as np


class IQSignalGenerator:
    """Generate upsampled discrete-time I/Q samples."""

    def __init__(self, samples_per_symbol: int = 4):
        if not isinstance(samples_per_symbol, (int, np.integer)):
            raise TypeError("samples_per_symbol must be an integer.")

        if isinstance(samples_per_symbol, (bool, np.bool_)):
            raise TypeError("samples_per_symbol must be an integer.")

        if samples_per_symbol <= 0:
            raise ValueError("samples_per_symbol must be greater than zero.")

        self.samples_per_symbol = int(samples_per_symbol)

    def generate(self, symbols: np.ndarray) -> np.ndarray:
        symbols = np.asarray(symbols)

        if symbols.ndim != 1:
            raise ValueError("Input symbols must be one-dimensional.")

        if symbols.size == 0:
            raise ValueError("Input symbols cannot be empty.")

        if not np.iscomplexobj(symbols):
            raise TypeError("Input symbols must be complex-valued.")

        if not np.all(np.isfinite(symbols)):
            raise ValueError("Input symbols must be finite.")

        iq_samples = np.zeros(
            symbols.size * self.samples_per_symbol,
            dtype=np.complex64
        )

        iq_samples[::self.samples_per_symbol] = symbols

        return iq_samples
