
import numpy as np
from .base_channel import BaseChannel


class FrequencyOffsetChannel(BaseChannel):
    """Apply a frequency offset to a complex I/Q signal."""

    def __init__(
        self,
        frequency_offset_hz: float,
        sampling_frequency_hz: float
    ):
        # Validate frequency offset
        if isinstance(frequency_offset_hz, (bool, np.bool_)):
            raise TypeError("frequency_offset_hz must be numeric.")

        if not isinstance(
            frequency_offset_hz,
            (int, float, np.integer, np.floating)
        ):
            raise TypeError("frequency_offset_hz must be numeric.")

        if not np.isfinite(frequency_offset_hz):
            raise ValueError("frequency_offset_hz must be finite.")

        # Validate sampling frequency
        if isinstance(sampling_frequency_hz, (bool, np.bool_)):
            raise TypeError("sampling_frequency_hz must be numeric.")

        if not isinstance(
            sampling_frequency_hz,
            (int, float, np.integer, np.floating)
        ):
            raise TypeError("sampling_frequency_hz must be numeric.")

        if not np.isfinite(sampling_frequency_hz):
            raise ValueError("sampling_frequency_hz must be finite.")

        if sampling_frequency_hz <= 0:
            raise ValueError("sampling_frequency_hz must be positive.")

        self.frequency_offset_hz = float(frequency_offset_hz)
        self.sampling_frequency_hz = float(sampling_frequency_hz)

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply frequency offset to the input I/Q signal."""

        if not isinstance(signal, np.ndarray):
            raise TypeError("signal must be a NumPy array.")

        if signal.ndim != 1 or signal.size == 0:
            raise ValueError("signal must be a non-empty 1D array.")

        if not np.iscomplexobj(signal):
            raise TypeError("signal must contain complex I/Q samples.")

        if not np.all(np.isfinite(signal)):
            raise ValueError("signal must contain finite values.")

        # Generate sample indices
        sample_indices = np.arange(signal.size)

        # Calculate accumulated phase rotation
        phase_rotation = (
            2 * np.pi
            * self.frequency_offset_hz
            * sample_indices
            / self.sampling_frequency_hz
        )

        # Apply frequency offset
        rotation = np.exp(1j * phase_rotation)

        output = signal * rotation

        return output.astype(np.complex64)

    def get_info(self) -> dict:
        """Return frequency offset configuration."""

        return {
            "channel": "Frequency Offset",
            "frequency_offset_hz": self.frequency_offset_hz,
            "sampling_frequency_hz": self.sampling_frequency_hz,
            "phase_change_per_sample_degrees": (
                360
                * self.frequency_offset_hz
                / self.sampling_frequency_hz
            ),
        }
