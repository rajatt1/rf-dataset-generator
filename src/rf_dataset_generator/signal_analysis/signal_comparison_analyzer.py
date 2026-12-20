import numpy as np

from .input_validator import IQInputValidator


class SignalComparisonAnalyzer:
    """Compare aligned original and received complex I/Q signals."""

    @staticmethod
    def compare(
        original_signal,
        received_signal,
        additive_noise_only=False,
    ):
        original = IQInputValidator.validate_signal(
            original_signal,
            name="original_signal",
        )
        received = IQInputValidator.validate_signal(
            received_signal,
            name="received_signal",
        )

        if not isinstance(additive_noise_only, (bool, np.bool_)):
            raise TypeError("additive_noise_only must be a boolean.")

        if original.size != received.size:
            raise ValueError(
                "Original and received signals must have the same "
                "number of samples. Align and crop them before comparison."
            )

        original_power = np.abs(original) ** 2
        received_power = np.abs(received) ** 2

        original_average_power = float(np.mean(original_power))
        received_average_power = float(np.mean(received_power))

        original_rms = float(np.sqrt(original_average_power))
        received_rms = float(np.sqrt(received_average_power))

        power_difference = (
            received_average_power - original_average_power
        )

        amplitude_difference = received_rms - original_rms

        # Complex correlation coefficient after removing each signal's mean.
        original_centered = original - np.mean(original)
        received_centered = received - np.mean(received)

        original_norm = float(np.linalg.norm(original_centered))
        received_norm = float(np.linalg.norm(received_centered))

        if original_norm == 0.0 or received_norm == 0.0:
            correlation = None
        else:
            correlation = complex(
                np.vdot(original_centered, received_centered)
                / (original_norm * received_norm)
            )

        error = received - original
        error_power = float(np.mean(np.abs(error) ** 2))

        if original_average_power > 0.0:
            relative_error_rms = float(
                np.sqrt(error_power / original_average_power)
            )
        else:
            relative_error_rms = None

        estimated_snr_db = None
        snr_status = "unavailable"

        if additive_noise_only:
            if original_average_power == 0.0:
                snr_status = "unavailable_zero_power_reference"
            elif error_power == 0.0:
                estimated_snr_db = float("inf")
                snr_status = "valid_no_measurable_error"
            else:
                estimated_snr_db = float(
                    10.0 * np.log10(original_average_power / error_power)
                )
                snr_status = "estimated_under_additive_noise_assumption"

        return {
            "sample_count": int(original.size),
            "original_average_power": original_average_power,
            "received_average_power": received_average_power,
            "power_difference": float(power_difference),
            "original_rms_amplitude": original_rms,
            "received_rms_amplitude": received_rms,
            "amplitude_difference": float(amplitude_difference),
            "correlation_coefficient": correlation,
            "error_power": error_power,
            "relative_error_rms": relative_error_rms,
            "additive_noise_only_assumption": bool(additive_noise_only),
            "estimated_snr_db": estimated_snr_db,
            "snr_status": snr_status,
        }
