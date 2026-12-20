import numpy as np
from numbers import Real


class SignalQualityAnalyzer:
    """Evaluate basic quality indicators of complex baseband I/Q signals."""

    @staticmethod
    def analyze(iq_samples, clipping_threshold=None):
        try:
            samples = np.asarray(iq_samples)
        except (TypeError, ValueError) as exc:
            raise TypeError(
                "iq_samples must be convertible to a NumPy array."
            ) from exc

        if samples.ndim != 1:
            raise ValueError("iq_samples must be one-dimensional.")

        if samples.size == 0:
            raise ValueError("iq_samples cannot be empty.")

        if not np.iscomplexobj(samples):
            raise TypeError("iq_samples must contain complex I/Q samples.")

        if clipping_threshold is not None:
            if (
                not isinstance(clipping_threshold, Real)
                or isinstance(clipping_threshold, (bool, np.bool_))
            ):
                raise TypeError(
                    "clipping_threshold must be a positive numeric value "
                    "or None."
                )

            if (
                not np.isfinite(clipping_threshold)
                or clipping_threshold <= 0
            ):
                raise ValueError(
                    "clipping_threshold must be positive and finite."
                )

            clipping_threshold = float(clipping_threshold)

        # Identify samples for which both I and Q are finite.
        finite_mask = np.isfinite(samples)
        finite_samples = samples[finite_mask]

        sample_count = int(samples.size)
        finite_sample_count = int(finite_samples.size)
        invalid_sample_count = sample_count - finite_sample_count

        invalid_sample_ratio = invalid_sample_count / sample_count

        warnings = []

        if finite_sample_count == 0:
            i_mean = None
            q_mean = None
            dc_offset_magnitude = None
            average_power = None
            peak_amplitude = None
            is_zero_power = None
            clipping_detected = None
            clipped_sample_count = None
            clipping_ratio = None

            quality_status = "error"
            warnings.append("No finite I/Q samples are available.")

        else:
            i_mean = float(np.mean(finite_samples.real))
            q_mean = float(np.mean(finite_samples.imag))

            dc_offset_magnitude = float(np.hypot(i_mean, q_mean))

            magnitude = np.abs(finite_samples)
            power = magnitude ** 2

            average_power = float(np.mean(power))
            peak_amplitude = float(np.max(magnitude))

            is_zero_power = average_power == 0.0

            if invalid_sample_count > 0:
                warnings.append(
                    f"{invalid_sample_count} non-finite sample(s) detected."
                )

            if is_zero_power:
                warnings.append("Signal has zero average power.")

            if clipping_threshold is None:
                clipping_detected = None
                clipped_sample_count = None
                clipping_ratio = None
            else:
                clipped_mask = magnitude >= clipping_threshold
                clipped_sample_count = int(np.count_nonzero(clipped_mask))
                clipping_ratio = (
                    clipped_sample_count / finite_sample_count
                )
                clipping_detected = clipped_sample_count > 0

                if clipping_detected:
                    warnings.append(
                        f"{clipped_sample_count} sample(s) meet or exceed "
                        "the clipping threshold."
                    )

            quality_status = (
                "warning" if warnings else "pass"
            )

        return {
            "sample_count": sample_count,
            "finite_sample_count": finite_sample_count,
            "invalid_sample_count": invalid_sample_count,
            "invalid_sample_ratio": float(invalid_sample_ratio),
            "i_mean": i_mean,
            "q_mean": q_mean,
            "dc_offset_magnitude": dc_offset_magnitude,
            "average_power": average_power,
            "peak_amplitude": peak_amplitude,
            "is_zero_power": is_zero_power,
            "clipping_threshold": clipping_threshold,
            "clipped_sample_count": clipped_sample_count,
            "clipping_ratio": clipping_ratio,
            "clipping_detected": clipping_detected,
            "quality_status": quality_status,
            "warnings": warnings,
        }
