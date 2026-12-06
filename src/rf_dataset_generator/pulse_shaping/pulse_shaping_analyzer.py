
import numpy as np


class PulseShapingAnalyzer:
    """
    Analyzes pulse-shaped complex I/Q signals and RRC filters.
    """

    @staticmethod
    def _validate_signal(iq_samples: np.ndarray):
        if not isinstance(iq_samples, np.ndarray):
            raise TypeError("iq_samples must be a NumPy array.")

        if iq_samples.ndim != 1:
            raise ValueError("iq_samples must be one-dimensional.")

        if iq_samples.size == 0:
            raise ValueError("iq_samples cannot be empty.")

        if not np.iscomplexobj(iq_samples):
            raise TypeError("iq_samples must contain complex values.")

        if not np.all(np.isfinite(iq_samples)):
            raise ValueError("iq_samples must contain finite values.")

    @staticmethod
    def analyze_signal(iq_samples: np.ndarray) -> dict:
        """
        Calculate time-domain metrics for a complex I/Q signal.
        """

        PulseShapingAnalyzer._validate_signal(iq_samples)

        power = np.abs(iq_samples) ** 2

        average_power = float(np.mean(power))
        peak_power = float(np.max(power))

        peak_amplitude = float(np.max(np.abs(iq_samples)))
        rms_amplitude = float(np.sqrt(average_power))

        if average_power > 0:
            papr_db = float(
                10 * np.log10(peak_power / average_power)
            )
        else:
            papr_db = 0.0

        return {
            "sample_count": int(iq_samples.size),
            "i_mean": float(np.mean(iq_samples.real)),
            "q_mean": float(np.mean(iq_samples.imag)),
            "average_power": average_power,
            "rms_amplitude": rms_amplitude,
            "peak_amplitude": peak_amplitude,
            "papr_db": papr_db,
        }

    @staticmethod
    def analyze_filter(
        coefficients: np.ndarray,
        group_delay_samples: int
    ) -> dict:
        """
        Calculate RRC filter properties.
        """

        if not isinstance(coefficients, np.ndarray):
            raise TypeError("coefficients must be a NumPy array.")

        if coefficients.ndim != 1 or coefficients.size == 0:
            raise ValueError(
                "coefficients must be a non-empty 1D array."
            )

        if not np.all(np.isfinite(coefficients)):
            raise ValueError("coefficients must be finite.")

        if (
            not isinstance(group_delay_samples, (int, np.integer))
            or isinstance(group_delay_samples, (bool, np.bool_))
        ):
            raise TypeError("group_delay_samples must be an integer.")

        if group_delay_samples < 0:
            raise ValueError(
                "group_delay_samples cannot be negative."
            )

        energy = float(np.sum(np.abs(coefficients) ** 2))

        return {
            "filter_length": int(coefficients.size),
            "filter_energy": energy,
            "group_delay_samples": int(group_delay_samples),
            "is_symmetric": bool(
                np.allclose(
                    coefficients,
                    coefficients[::-1],
                    atol=1e-6
                )
            ),
        }
