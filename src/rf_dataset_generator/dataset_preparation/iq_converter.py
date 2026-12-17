import numpy as np


class ComplexToRealIQConverter:
    """
    Convert complex RF windows into real-valued I/Q arrays.

    Input:
        Complex array: (num_windows, window_length)

    Output:
        Float32 array: (num_windows, 2, window_length)

        Channel 0: In-phase (I)
        Channel 1: Quadrature (Q)
    """

    def convert(self, windows: np.ndarray) -> np.ndarray:
        """Convert complex windows into separate I and Q channels."""

        if not isinstance(windows, np.ndarray):
            raise TypeError("windows must be a NumPy array.")

        if windows.ndim != 2:
            raise ValueError(
                "windows must have shape (num_windows, window_length)."
            )

        if windows.shape[0] == 0 or windows.shape[1] == 0:
            raise ValueError("windows cannot contain empty dimensions.")

        if not np.iscomplexobj(windows):
            raise TypeError("windows must contain complex I/Q samples.")

        if not np.all(np.isfinite(windows)):
            raise ValueError(
                "windows contain NaN or infinite values."
            )

        i_channel = windows.real
        q_channel = windows.imag

        iq_windows = np.stack(
            [i_channel, q_channel],
            axis=1,
        )

        return iq_windows.astype(np.float32, copy=False)
