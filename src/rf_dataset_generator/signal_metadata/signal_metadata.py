from copy import deepcopy
from numbers import Integral, Real

import numpy as np

from rf_dataset_generator.signal_generation.iq_signal_analyzer import (
    IQSignalAnalyzer,
)


class SignalMetadata:
    """
    Build signal-level metadata from an actual complex baseband
    I/Q waveform and its generation configuration.

    This component does not modify the supplied waveform.
    """

    CHANNEL_STATUS_VALUES = {
        "applied",
        "not_applied",
        "unknown",
    }

    DEFAULT_CHANNEL_CONDITIONS = {
        "awgn": "not_applied",
        "target_snr_db": None,
        "measured_snr_db": None,
        "multipath": "not_applied",
        "fading": "not_applied",
        "frequency_offset": "not_applied",
        "phase_offset": "not_applied",
        "timing_offset": "not_applied",
    }

    @staticmethod
    def _validate_identifier(value, name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{name} must be a non-empty string."
            )

    @staticmethod
    def _validate_positive_integer(value, name):
        if (
            not isinstance(value, Integral)
            or isinstance(value, (bool, np.bool_))
            or value <= 0
        ):
            raise ValueError(
                f"{name} must be a positive integer."
            )

    @staticmethod
    def _validate_positive_number(value, name):
        if (
            not isinstance(value, Real)
            or isinstance(value, (bool, np.bool_))
            or not np.isfinite(value)
            or value <= 0
        ):
            raise ValueError(
                f"{name} must be a positive finite number."
            )

    @classmethod
    def _validate_channel_conditions(cls, conditions):
        if conditions is None:
            return deepcopy(cls.DEFAULT_CHANNEL_CONDITIONS)

        if not isinstance(conditions, dict):
            raise TypeError(
                "channel_conditions must be a dictionary."
            )

        result = deepcopy(cls.DEFAULT_CHANNEL_CONDITIONS)

        for key, value in conditions.items():
            if key not in result:
                raise ValueError(
                    f"Unsupported channel metadata field: {key}"
                )

            result[key] = value

        status_fields = {
            "awgn",
            "multipath",
            "fading",
            "frequency_offset",
            "phase_offset",
            "timing_offset",
        }

        for field in status_fields:
            if result[field] not in cls.CHANNEL_STATUS_VALUES:
                raise ValueError(
                    f"Invalid status for {field}: {result[field]}"
                )

        for field in ("target_snr_db", "measured_snr_db"):
            value = result[field]

            if value is not None:
                if (
                    not isinstance(value, Real)
                    or isinstance(value, (bool, np.bool_))
                    or not np.isfinite(value)
                ):
                    raise ValueError(
                        f"{field} must be a finite number or None."
                    )

        if result["awgn"] == "not_applied":
            if (
                result["target_snr_db"] is not None
                or result["measured_snr_db"] is not None
            ):
                raise ValueError(
                    "SNR values cannot be recorded when AWGN "
                    "has not been applied."
                )

        return result

    @staticmethod
    def _validate_pulse_shaping(pulse_shaping):
        if pulse_shaping is None:
            return {"status": "unknown"}

        if not isinstance(pulse_shaping, dict):
            raise TypeError(
                "pulse_shaping must be a dictionary."
            )

        result = deepcopy(pulse_shaping)

        if "enabled" not in result:
            raise ValueError(
                "pulse_shaping must contain an enabled field."
            )

        if not isinstance(result["enabled"], bool):
            raise ValueError(
                "pulse_shaping enabled must be a boolean."
            )

        return result

    def __init__(self, analyzer=None):
        self.analyzer = (
            IQSignalAnalyzer()
            if analyzer is None
            else analyzer
        )

    def generate(
        self,
        iq_samples,
        samples_per_symbol,
        symbol_rate=None,
        pulse_shaping=None,
        channel_conditions=None,
        generation_stage="pulse_shaped_baseband",
    ):
        """
        Generate metadata from one complete I/Q waveform.

        Args:
            iq_samples: Actual complex baseband I/Q samples.
            samples_per_symbol: Samples used per modulation symbol.
            symbol_rate: Optional symbol rate in symbols/second.
            pulse_shaping: Actual pulse-shaping configuration/info.
            channel_conditions: Actual channel processing status.
            generation_stage: Stage represented by this waveform.

        Returns:
            Dictionary containing signal properties and measurements.
        """

        iq_samples = np.asarray(iq_samples)

        if iq_samples.ndim != 1:
            raise ValueError(
                "I/Q samples must be one-dimensional."
            )

        if iq_samples.size == 0:
            raise ValueError(
                "I/Q samples cannot be empty."
            )

        if not np.iscomplexobj(iq_samples):
            raise TypeError(
                "I/Q samples must be complex-valued."
            )

        if not np.all(np.isfinite(iq_samples)):
            raise ValueError(
                "I/Q samples must contain finite values."
            )

        self._validate_positive_integer(
            samples_per_symbol,
            "samples_per_symbol",
        )

        self._validate_identifier(
            generation_stage,
            "generation_stage",
        )

        if symbol_rate is not None:
            self._validate_positive_number(
                symbol_rate,
                "symbol_rate",
            )

            sample_rate = float(
                samples_per_symbol * symbol_rate
            )
        else:
            sample_rate = None

        waveform_metrics = self.analyzer.analyze(iq_samples)

        pulse_info = self._validate_pulse_shaping(
            pulse_shaping
        )

        channel_info = self._validate_channel_conditions(
            channel_conditions
        )

        return {
            "representation": "complex_baseband_iq",
            "generation_stage": generation_stage,
            "sample_count": int(iq_samples.size),
            "dtype": str(iq_samples.dtype),
            "samples_per_symbol": int(samples_per_symbol),
            "symbol_rate": (
                float(symbol_rate)
                if symbol_rate is not None
                else None
            ),
            "sample_rate": sample_rate,
            "waveform_metrics": waveform_metrics,
            "pulse_shaping": pulse_info,
            "channel_conditions": channel_info,
        }
