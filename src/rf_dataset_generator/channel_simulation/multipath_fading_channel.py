
import numpy as np
from .base_channel import BaseChannel


class MultipathFadingChannel(BaseChannel):
    """Apply fixed multipath or Rayleigh fading to a complex I/Q signal."""

    def __init__(
        self,
        mode: str = "fixed",
        channel_taps=None,
        num_taps: int = 3,
        seed: int | None = None,
    ):
        if mode not in ("fixed", "rayleigh"):
            raise ValueError("mode must be 'fixed' or 'rayleigh'.")

        if isinstance(num_taps, (bool, np.bool_)) or not isinstance(
            num_taps, (int, np.integer)
        ):
            raise TypeError("num_taps must be an integer.")

        if num_taps <= 0:
            raise ValueError("num_taps must be positive.")

        self.mode = mode
        self.seed = seed
        self.rng = np.random.default_rng(seed)

        # Store the actual taps used in the latest application
        self.last_channel_taps = None

        if mode == "fixed":
            if channel_taps is None:
                channel_taps = [1.0 + 0j, 0.5 + 0j]

            taps = np.asarray(channel_taps)

            if taps.ndim != 1 or taps.size == 0:
                raise ValueError("channel_taps must be a non-empty 1D array.")

            if not np.iscomplexobj(taps):
                taps = taps.astype(np.complex64)

            if not np.all(np.isfinite(taps)):
                raise ValueError("channel_taps must contain finite values.")

            if np.sum(np.abs(taps) ** 2) == 0:
                raise ValueError("channel_taps must have non-zero energy.")

            self.channel_taps = taps.astype(np.complex64)
            self.num_taps = len(self.channel_taps)

        else:
            if channel_taps is not None:
                raise ValueError(
                    "Do not supply channel_taps in Rayleigh mode."
                )

            self.num_taps = int(num_taps)
            self.channel_taps = None

    def _generate_rayleigh_taps(self):
        """Generate normalized complex Rayleigh channel coefficients."""

        sigma = 1 / np.sqrt(2)

        real = self.rng.normal(0, sigma, self.num_taps)
        imag = self.rng.normal(0, sigma, self.num_taps)

        taps = real + 1j * imag

        # Normalize total channel energy
        taps = taps / np.sqrt(np.sum(np.abs(taps) ** 2))

        return taps.astype(np.complex64)

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply multipath channel to an input signal."""

        if not isinstance(signal, np.ndarray):
            raise TypeError("signal must be a NumPy array.")

        if signal.ndim != 1 or signal.size == 0:
            raise ValueError("signal must be a non-empty 1D array.")

        if not np.iscomplexobj(signal):
            raise TypeError("signal must contain complex I/Q samples.")

        if not np.all(np.isfinite(signal)):
            raise ValueError("signal must contain finite values.")

        if self.mode == "fixed":
            taps = self.channel_taps
        else:
            taps = self._generate_rayleigh_taps()

        # Save the exact taps used
        self.last_channel_taps = taps.copy()

        output = np.convolve(signal, taps, mode="full")

        return output.astype(np.complex64)

    def get_info(self) -> dict:
        """Return channel configuration and latest channel taps."""

        return {
            "channel": "Multipath Fading",
            "mode": self.mode,
            "num_taps": self.num_taps,
            "seed": self.seed,
            "channel_taps": (
                self.last_channel_taps.tolist()
                if self.last_channel_taps is not None
                else None
            ),
        }
