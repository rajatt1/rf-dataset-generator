import numpy as np
from numbers import Real


class IQInputValidator:
    """Validate complex baseband I/Q signals and optional metadata."""

    @staticmethod
    def validate_signal(iq_samples, name="iq_samples") -> np.ndarray:
        """
        Convert input to a NumPy array and validate complex I/Q samples.

        The supplied waveform is not modified.
        """

        try:
            iq_samples = np.asarray(iq_samples)
        except (TypeError, ValueError) as exc:
            raise TypeError(
                f"{name} must be convertible to a NumPy array."
            ) from exc

        if iq_samples.ndim != 1:
            raise ValueError(
                f"{name} must be one-dimensional."
            )

        if iq_samples.size == 0:
            raise ValueError(
                f"{name} cannot be empty."
            )

        if not np.iscomplexobj(iq_samples):
            raise TypeError(
                f"{name} must contain complex I/Q samples."
            )

        if not np.all(np.isfinite(iq_samples)):
            raise ValueError(
                f"{name} must contain finite values."
            )

        return iq_samples

    @staticmethod
    def validate_sample_rate(sample_rate):
        """
        Validate an optional sampling frequency in samples per second.

        Returns None when the sample rate is unavailable.
        """

        if sample_rate is None:
            return None

        if (
            not isinstance(sample_rate, Real)
            or isinstance(sample_rate, (bool, np.bool_))
        ):
            raise TypeError(
                "sample_rate must be a numeric value or None."
            )

        if not np.isfinite(sample_rate) or sample_rate <= 0:
            raise ValueError(
                "sample_rate must be positive and finite."
            )

        return float(sample_rate)
