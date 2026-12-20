import numpy as np

from .input_validator import IQInputValidator


class TimeDomainAnalyzer:
    """Calculate time-domain measurements of complex baseband I/Q signals."""

    @staticmethod
    def analyze(iq_samples):
        samples = IQInputValidator.validate_signal(iq_samples)

        magnitude = np.abs(samples)
        power = magnitude ** 2

        average_power = float(np.mean(power))
        peak_power = float(np.max(power))
        peak_amplitude = float(np.max(magnitude))

        rms_amplitude = float(np.sqrt(average_power))

        if average_power == 0.0:
            papr_db = 0.0
        else:
            papr_db = float(
                10.0 * np.log10(peak_power / average_power)
            )

        return {
            "sample_count": int(samples.size),
            "i_mean": float(np.mean(samples.real)),
            "q_mean": float(np.mean(samples.imag)),
            "average_power": average_power,
            "peak_power": peak_power,
            "rms_amplitude": rms_amplitude,
            "peak_amplitude": peak_amplitude,
            "papr_db": papr_db,
        }
