
import numpy as np


class ChannelAnalyzer:
    """Analyze and compare complex RF I/Q signals."""

    @staticmethod
    def _validate_signal(signal, name="signal"):
        if not isinstance(signal, np.ndarray):
            raise TypeError(f"{name} must be a NumPy array.")

        if signal.ndim != 1 or signal.size == 0:
            raise ValueError(
                f"{name} must be a non-empty 1D array."
            )

        if not np.iscomplexobj(signal):
            raise TypeError(
                f"{name} must contain complex I/Q samples."
            )

        if not np.all(np.isfinite(signal)):
            raise ValueError(
                f"{name} must contain finite values."
            )

    def analyze_signal(self, signal: np.ndarray) -> dict:
        """Calculate basic power and amplitude statistics."""

        self._validate_signal(signal)

        power = np.abs(signal) ** 2

        average_power = float(np.mean(power))
        peak_power = float(np.max(power))

        rms_amplitude = float(np.sqrt(average_power))

        if average_power > 0:
            papr_db = float(
                10 * np.log10(peak_power / average_power)
            )
        else:
            papr_db = 0.0

        return {
            "sample_count": int(signal.size),
            "average_power": average_power,
            "peak_power": peak_power,
            "rms_amplitude": rms_amplitude,
            "papr_db": papr_db,
        }

    def calculate_snr(
        self,
        original_signal: np.ndarray,
        received_signal: np.ndarray,
    ) -> float:
        """
        Estimate SNR using the reference signal.

        Valid when received_signal = original_signal + noise.
        Other channel impairments must not be present.
        """

        self._validate_signal(original_signal, "original_signal")
        self._validate_signal(received_signal, "received_signal")

        if original_signal.shape != received_signal.shape:
            raise ValueError(
                "Original and received signals must have equal lengths."
            )

        signal_power = float(
            np.mean(np.abs(original_signal) ** 2)
        )

        noise = received_signal - original_signal

        noise_power = float(
            np.mean(np.abs(noise) ** 2)
        )

        if signal_power == 0:
            raise ValueError("Original signal must have non-zero power.")

        if noise_power == 0:
            return float("inf")

        return float(
            10 * np.log10(signal_power / noise_power)
        )

    def compare_signals(
        self,
        original_signal: np.ndarray,
        received_signal: np.ndarray,
    ) -> dict:
        """Compare basic statistics of two complex signals."""

        original = self.analyze_signal(original_signal)
        received = self.analyze_signal(received_signal)

        return {
            "original": original,
            "received": received,
            "sample_count_difference": (
                received["sample_count"] - original["sample_count"]
            ),
            "average_power_difference": (
                received["average_power"] - original["average_power"]
            ),
        }
