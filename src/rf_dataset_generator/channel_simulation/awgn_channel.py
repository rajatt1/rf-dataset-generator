
import numpy as np
from .base_channel import BaseChannel


class AWGNChannel(BaseChannel):
    """Additive White Gaussian Noise channel model."""

    def __init__(self, snr_db: float, seed: int | None = None):
        if isinstance(snr_db, (bool, np.bool_)):
            raise TypeError("snr_db must be numeric.")

        if not isinstance(
            snr_db,
            (int, float, np.integer, np.floating)
        ):
            raise TypeError("snr_db must be numeric.")

        if not np.isfinite(snr_db):
            raise ValueError("snr_db must be finite.")

        self.snr_db = float(snr_db)
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.last_info = {}

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply AWGN to the input complex I/Q signal."""

        if not isinstance(signal, np.ndarray):
            raise TypeError("signal must be a NumPy array.")

        if signal.ndim != 1 or signal.size == 0:
            raise ValueError("signal must be a non-empty 1D array.")

        if not np.iscomplexobj(signal):
            raise TypeError("signal must contain complex I/Q samples.")

        if not np.all(np.isfinite(signal)):
            raise ValueError("signal must contain finite values.")

        signal_power = float(np.mean(np.abs(signal) ** 2))

        if signal_power == 0:
            raise ValueError("signal must have non-zero power.")

        snr_linear = 10 ** (self.snr_db / 10)
        noise_power = signal_power / snr_linear
        noise_std = np.sqrt(noise_power / 2)

        noise_i = self.rng.normal(
            0, noise_std, size=signal.size
        )
        noise_q = self.rng.normal(
            0, noise_std, size=signal.size
        )

        noise = noise_i + 1j * noise_q
        received_signal = signal + noise

        self.last_info = {
            "snr_db": self.snr_db,
            "signal_power": signal_power,
            "noise_power": float(noise_power),
            "noise_std": float(noise_std),
            "sample_count": int(signal.size),
        }

        return received_signal.astype(np.complex64)

    def get_info(self) -> dict:
        """Return AWGN channel configuration and execution details."""

        return {
            "channel": "AWGN",
            "seed": self.seed,
            **self.last_info,
        }
