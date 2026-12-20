import numpy as np
from numbers import Real

from .input_validator import IQInputValidator


class PulseFilterAnalyzer:
    """Analyze FIR filter coefficients and complex I/Q pulse waveforms."""

    @staticmethod
    def analyze_filter(coefficients, group_delay_samples=None):
        try:
            coefficients = np.asarray(coefficients)
        except (TypeError, ValueError) as exc:
            raise TypeError(
                "coefficients must be convertible to a NumPy array."
            ) from exc

        if coefficients.ndim != 1:
            raise ValueError("coefficients must be one-dimensional.")

        if coefficients.size == 0:
            raise ValueError("coefficients cannot be empty.")

        if not (
            np.issubdtype(coefficients.dtype, np.number)
        ):
            raise TypeError("coefficients must be numeric.")

        if not np.all(np.isfinite(coefficients)):
            raise ValueError("coefficients must contain finite values.")

        if group_delay_samples is not None:
            if (
                not isinstance(group_delay_samples, Real)
                or isinstance(group_delay_samples, (bool, np.bool_))
            ):
                raise TypeError(
                    "group_delay_samples must be numeric or None."
                )

            if (
                not np.isfinite(group_delay_samples)
                or group_delay_samples < 0
            ):
                raise ValueError(
                    "group_delay_samples must be finite and non-negative."
                )

            group_delay_samples = float(group_delay_samples)

        magnitudes = np.abs(coefficients)
        energy = float(np.sum(magnitudes ** 2))
        peak_magnitude = float(np.max(magnitudes))

        normalized_energy = (
            float(energy / peak_magnitude ** 2)
            if peak_magnitude > 0.0
            else 0.0
        )

        is_symmetric = bool(
            np.allclose(
                coefficients,
                coefficients[::-1],
                rtol=1e-7,
                atol=1e-12,
            )
        )

        return {
            "filter_length": int(coefficients.size),
            "filter_energy": energy,
            "peak_coefficient_magnitude": peak_magnitude,
            "normalized_energy": normalized_energy,
            "is_symmetric": is_symmetric,
            "group_delay_samples": group_delay_samples,
        }

    @staticmethod
    def analyze_pulse(iq_samples):
        samples = IQInputValidator.validate_signal(iq_samples)

        magnitude = np.abs(samples)
        power = magnitude ** 2

        total_energy = float(np.sum(power))
        average_power = float(np.mean(power))
        peak_amplitude = float(np.max(magnitude))

        peak_sample_index = int(np.argmax(magnitude))

        if total_energy > 0.0:
            sample_indices = np.arange(samples.size)
            energy_centroid = float(
                np.sum(sample_indices * power) / total_energy
            )
        else:
            energy_centroid = None

        return {
            "sample_count": int(samples.size),
            "total_energy": total_energy,
            "average_power": average_power,
            "rms_amplitude": float(np.sqrt(average_power)),
            "peak_amplitude": peak_amplitude,
            "peak_sample_index": peak_sample_index,
            "energy_centroid_samples": energy_centroid,
        }
