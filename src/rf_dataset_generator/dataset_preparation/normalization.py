
import numpy as np


class SignalNormalizer:
    """
    Normalize complex I/Q signals using configurable methods.

    Supported methods:
        - rms: Normalize average signal power to approximately 1.
        - peak: Normalize maximum signal magnitude to approximately 1.
        - none: Preserve the original signal.
    """

    SUPPORTED_METHODS = ("rms", "peak", "none")

    def __init__(self, method: str = "rms", epsilon: float = 1e-12):
        if not isinstance(method, str):
            raise TypeError("method must be a string.")

        method = method.lower()

        if method not in self.SUPPORTED_METHODS:
            raise ValueError(
                f"Unsupported normalization method: {method}. "
                f"Supported methods: {self.SUPPORTED_METHODS}"
            )

        if (
            not isinstance(epsilon, (int, float, np.integer, np.floating))
            or isinstance(epsilon, (bool, np.bool_))
            or not np.isfinite(epsilon)
            or epsilon <= 0
        ):
            raise ValueError("epsilon must be a positive finite number.")

        self.method = method
        self.epsilon = float(epsilon)

    @staticmethod
    def _validate_signal(signal):
        if not isinstance(signal, np.ndarray):
            raise TypeError("signal must be a NumPy array.")

        if signal.ndim != 1:
            raise ValueError("signal must be one-dimensional.")

        if signal.size == 0:
            raise ValueError("signal cannot be empty.")

        if not np.iscomplexobj(signal):
            raise TypeError("signal must contain complex I/Q samples.")

        if not np.all(np.isfinite(signal)):
            raise ValueError("signal contains NaN or infinite values.")

    def normalize(self, signal: np.ndarray) -> np.ndarray:
        """
        Normalize one complex I/Q signal.

        Returns:
            np.ndarray: Normalized complex signal.
        """

        self._validate_signal(signal)

        if self.method == "none":
            return signal.copy()

        magnitudes = np.abs(signal)

        if self.method == "rms":
            scale = np.sqrt(np.mean(magnitudes ** 2))

        elif self.method == "peak":
            scale = np.max(magnitudes)

        if scale <= self.epsilon:
            return np.zeros_like(signal)

        normalized_signal = signal / scale

        return normalized_signal.astype(signal.dtype, copy=False)

    def normalize_windows(self, windows: np.ndarray) -> np.ndarray:
        """
        Normalize each complex window independently.

        Args:
            windows: Complex array of shape (num_windows, window_length).

        Returns:
            np.ndarray: Normalized windows with the same shape.
        """

        if not isinstance(windows, np.ndarray):
            raise TypeError("windows must be a NumPy array.")

        if windows.ndim != 2:
            raise ValueError("windows must be a two-dimensional array.")

        if windows.shape[0] == 0 or windows.shape[1] == 0:
            raise ValueError("windows cannot contain empty dimensions.")

        if not np.iscomplexobj(windows):
            raise TypeError("windows must contain complex I/Q samples.")

        if not np.all(np.isfinite(windows)):
            raise ValueError("windows contain NaN or infinite values.")

        normalized_windows = np.empty_like(windows)

        for index, window in enumerate(windows):
            normalized_windows[index] = self.normalize(window)

        return normalized_windows

    def get_info(self) -> dict:
        """Return normalization configuration."""

        return {
            "method": self.method,
            "epsilon": self.epsilon,
        }
