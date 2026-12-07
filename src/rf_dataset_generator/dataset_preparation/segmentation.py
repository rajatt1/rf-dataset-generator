
import numpy as np


class SignalSegmenter:
    """
    Divide a continuous complex I/Q signal into fixed-length
    overlapping or non-overlapping windows.
    """

    def __init__(
        self,
        window_length: int = 128,
        stride: int = 64
    ):
        self._validate_positive_integer(
            window_length, "window_length"
        )
        self._validate_positive_integer(
            stride, "stride"
        )

        self.window_length = window_length
        self.stride = stride

    @staticmethod
    def _validate_positive_integer(value, name):
        if (
            not isinstance(value, (int, np.integer))
            or isinstance(value, (bool, np.bool_))
        ):
            raise TypeError(f"{name} must be an integer.")

        if value <= 0:
            raise ValueError(f"{name} must be greater than zero.")

    def segment(self, signal: np.ndarray) -> np.ndarray:
        """
        Segment a complex I/Q signal into fixed-length windows.

        Returns:
            np.ndarray: Complex array with shape
                        (number_of_windows, window_length).
        """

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

        if signal.size < self.window_length:
            raise ValueError(
                "Signal length must be at least window_length."
            )

        number_of_windows = (
            (signal.size - self.window_length)
            // self.stride
        ) + 1

        windows = np.empty(
            (number_of_windows, self.window_length),
            dtype=signal.dtype
        )

        for index in range(number_of_windows):
            start = index * self.stride
            end = start + self.window_length

            windows[index] = signal[start:end]

        return windows

    def get_info(self) -> dict:
        """Return segmentation configuration."""

        return {
            "window_length": self.window_length,
            "stride": self.stride,
            "overlap_samples": max(
                0, self.window_length - self.stride
            ),
        }
