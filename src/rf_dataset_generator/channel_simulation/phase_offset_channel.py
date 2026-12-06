
import numpy as np
from .base_channel import BaseChannel


class PhaseOffsetChannel(BaseChannel):
    """Apply a constant phase rotation to a complex I/Q signal."""

    def __init__(self, phase_offset_degrees: float):
        if isinstance(phase_offset_degrees, (bool, np.bool_)):
            raise TypeError("phase_offset_degrees must be numeric.")

        if not isinstance(
            phase_offset_degrees,
            (int, float, np.integer, np.floating)
        ):
            raise TypeError("phase_offset_degrees must be numeric.")

        if not np.isfinite(phase_offset_degrees):
            raise ValueError("phase_offset_degrees must be finite.")

        self.phase_offset_degrees = float(phase_offset_degrees)
        self.phase_offset_radians = np.deg2rad(
            self.phase_offset_degrees
        )

    def apply(self, signal: np.ndarray) -> np.ndarray:
        if not isinstance(signal, np.ndarray):
            raise TypeError("signal must be a NumPy array.")

        if signal.ndim != 1 or signal.size == 0:
            raise ValueError("signal must be a non-empty 1D array.")

        if not np.iscomplexobj(signal):
            raise TypeError("signal must contain complex I/Q samples.")

        if not np.all(np.isfinite(signal)):
            raise ValueError("signal must contain finite values.")

        rotation = np.exp(1j * self.phase_offset_radians)
        output = signal * rotation

        return output.astype(np.complex64)

    def get_info(self) -> dict:
        return {
            "channel": "Phase Offset",
            "phase_offset_degrees": self.phase_offset_degrees,
            "phase_offset_radians": float(self.phase_offset_radians),
        }
