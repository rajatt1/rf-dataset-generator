import numpy as np


class IQSignalAnalyzer:
    """
    Calculate basic statistical and power metrics for complex I/Q samples.
    """

    def analyze(self, iq_samples: np.ndarray) -> dict:
        """
        Analyze a one-dimensional complex I/Q sample sequence.

        Returns metrics calculated over all supplied samples.
        """

        iq_samples = np.asarray(iq_samples)

        if iq_samples.ndim != 1:
            raise ValueError("I/Q samples must be one-dimensional.")

        if iq_samples.size == 0:
            raise ValueError("I/Q samples cannot be empty.")

        if not np.iscomplexobj(iq_samples):
            raise TypeError("I/Q samples must be complex-valued.")

        if not np.all(np.isfinite(iq_samples)):
            raise ValueError("I/Q samples must contain finite values.")

        power = np.abs(iq_samples) ** 2

        average_power = float(np.mean(power))
        peak_power = float(np.max(power))
        peak_amplitude = float(np.max(np.abs(iq_samples)))

        if average_power > 0:
            papr_db = float(
                10.0 * np.log10(peak_power / average_power)
            )
        else:
            papr_db = 0.0

        return {
            "sample_count": int(iq_samples.size),
            "i_mean": float(np.mean(iq_samples.real)),
            "q_mean": float(np.mean(iq_samples.imag)),
            "average_power": average_power,
            "rms_amplitude": float(np.sqrt(average_power)),
            "peak_amplitude": peak_amplitude,
            "papr_db": papr_db,
        }
