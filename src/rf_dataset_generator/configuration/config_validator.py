
"""
M1-T01: Experiment Configuration Validator.

Validates configuration values and compatibility between
M1 signal-generation components.
"""

import math
from numbers import Integral, Real

from .experiment_config import M1ExperimentConfig


class ConfigValidator:
    """Validates M1 experiment configurations."""

    MODULATION_BITS = {
        "BPSK": 1,
        "QPSK": 2,
        "8PSK": 3,
        "16QAM": 4,
    }

    SUPPORTED_SOURCES = {"random_bit"}

    SUPPORTED_ENCODINGS = {"binary"}
    SUPPORTED_BIT_ORDERS = {"msb_first", "lsb_first"}
    SUPPORTED_PADDING_POLICIES = {"error", "zero_pad"}

    SUPPORTED_OUTPUT_DTYPES = {"complex64"}

    @staticmethod
    def _is_positive_integer(value):
        return (
            isinstance(value, Integral)
            and not isinstance(value, bool)
            and value > 0
        )

    @staticmethod
    def _is_non_negative_integer(value):
        return (
            isinstance(value, Integral)
            and not isinstance(value, bool)
            and value >= 0
        )

    @staticmethod
    def _is_positive_finite_number(value):
        return (
            isinstance(value, Real)
            and not isinstance(value, bool)
            and math.isfinite(value)
            and value > 0
        )

    @classmethod
    def validate(cls, config: M1ExperimentConfig) -> M1ExperimentConfig:
        """
        Validate an M1ExperimentConfig.

        Returns the same configuration object if valid.
        Raises ValueError with all detected validation errors otherwise.
        """

        if not isinstance(config, M1ExperimentConfig):
            raise TypeError(
                "config must be an M1ExperimentConfig instance."
            )

        errors = []

        # --------------------------------------------------
        # 1. Experiment validation
        # --------------------------------------------------

        exp = config.experiment

        if not isinstance(exp.experiment_id, str) or not exp.experiment_id.strip():
            errors.append("experiment.experiment_id must be a non-empty string.")

        if not isinstance(exp.name, str) or not exp.name.strip():
            errors.append("experiment.name must be a non-empty string.")

        if not isinstance(exp.description, str):
            errors.append("experiment.description must be a string.")

        if exp.random_seed is not None:
            if not cls._is_non_negative_integer(exp.random_seed):
                errors.append(
                    "experiment.random_seed must be a non-negative integer or None."
                )

        # --------------------------------------------------
        # 2. Source validation
        # --------------------------------------------------

        source = config.source

        if not isinstance(source.source_type, str):
            errors.append("source.source_type must be a string.")
        elif source.source_type.lower() not in cls.SUPPORTED_SOURCES:
            errors.append(
                f"Unsupported source type '{source.source_type}'. "
                f"Currently supported: {sorted(cls.SUPPORTED_SOURCES)}."
            )

        if isinstance(source.source_type, str) and source.source_type.lower() == "random_bit":
            if not cls._is_positive_integer(source.num_bits):
                errors.append(
                    "source.num_bits must be a positive integer for random_bit."
                )

            if source.num_symbols is not None:
                errors.append(
                    "source.num_symbols is not applicable to random_bit."
                )

            if source.text is not None:
                errors.append(
                    "source.text is not applicable to random_bit."
                )

        # --------------------------------------------------
        # 3. Information processing validation
        # --------------------------------------------------

        processing = config.processing

        if not isinstance(processing.encoding, str) or processing.encoding not in cls.SUPPORTED_ENCODINGS:
            errors.append(
                f"Unsupported encoding '{processing.encoding}'. "
                f"Currently supported: {sorted(cls.SUPPORTED_ENCODINGS)}."
            )

        if not isinstance(processing.bit_order, str) or processing.bit_order not in cls.SUPPORTED_BIT_ORDERS:
            errors.append(
                f"Unsupported bit_order '{processing.bit_order}'."
            )

        if not isinstance(processing.padding_policy, str) or processing.padding_policy not in cls.SUPPORTED_PADDING_POLICIES:
            errors.append(
                f"Unsupported padding_policy '{processing.padding_policy}'."
            )

        # --------------------------------------------------
        # 4. Modulation validation
        # --------------------------------------------------

        scheme = config.modulation.scheme

        if not isinstance(scheme, str):
            errors.append("modulation.scheme must be a string.")
            bits_per_symbol = None
        else:
            normalized_scheme = scheme.upper()

            bits_per_symbol = cls.MODULATION_BITS.get(normalized_scheme)

            if bits_per_symbol is None:
                errors.append(
                    f"Unsupported modulation '{scheme}'. "
                    f"Supported: {list(cls.MODULATION_BITS)}."
                )

        # Check bit grouping compatibility
        if (
            bits_per_symbol is not None
            and isinstance(source.num_bits, Integral)
            and not isinstance(source.num_bits, bool)
            and source.num_bits > 0
            and processing.padding_policy == "error"
        ):
            if source.num_bits % bits_per_symbol != 0:
                errors.append(
                    f"{source.num_bits} input bits cannot be grouped into "
                    f"{normalized_scheme} symbols ({bits_per_symbol} bits/symbol). "
                    "Use a divisible bit count or a supported padding policy."
                )

        # --------------------------------------------------
        # 5. Signal validation
        # --------------------------------------------------

        signal = config.signal

        if not cls._is_positive_integer(signal.samples_per_symbol):
            errors.append(
                "signal.samples_per_symbol must be a positive integer."
            )

        if signal.symbol_rate is not None:
            if not cls._is_positive_finite_number(signal.symbol_rate):
                errors.append(
                    "signal.symbol_rate must be a positive finite number or None."
                )

        # --------------------------------------------------
        # 6. Pulse shaping validation
        # --------------------------------------------------

        pulse = config.pulse_shaping

        if not isinstance(pulse.enabled, bool):
            errors.append("pulse_shaping.enabled must be a boolean.")

        if pulse.enabled:

            if not isinstance(pulse.filter_type, str):
                errors.append("pulse_shaping.filter_type must be a string.")
            elif pulse.filter_type.upper() != "RRC":
                errors.append(
                    "Only RRC pulse shaping is currently supported."
                )

            if (
                not isinstance(pulse.roll_off, Real)
                or isinstance(pulse.roll_off, bool)
                or not math.isfinite(pulse.roll_off)
                or not 0 <= pulse.roll_off <= 1
            ):
                errors.append(
                    "pulse_shaping.roll_off must be a finite number between 0 and 1."
                )

            if not cls._is_positive_integer(pulse.span_symbols):
                errors.append(
                    "pulse_shaping.span_symbols must be a positive integer."
                )

            # RRC filter designer requires an even span*SPS product.
            if (
                cls._is_positive_integer(pulse.span_symbols)
                and cls._is_positive_integer(signal.samples_per_symbol)
                and (pulse.span_symbols * signal.samples_per_symbol) % 2 != 0
            ):
                errors.append(
                    "pulse_shaping.span_symbols * signal.samples_per_symbol "
                    "must be even for the current RRC filter designer."
                )

        # --------------------------------------------------
        # 7. Output validation
        # --------------------------------------------------

        if not isinstance(config.output.dtype, str) or config.output.dtype not in cls.SUPPORTED_OUTPUT_DTYPES:
            errors.append(
                f"Unsupported output dtype '{config.output.dtype}'. "
                f"Currently supported: {sorted(cls.SUPPORTED_OUTPUT_DTYPES)}."
            )

        # --------------------------------------------------
        # Final result
        # --------------------------------------------------

        if errors:
            error_message = (
                "M1 experiment configuration validation failed:\n- "
                + "\n- ".join(errors)
            )
            raise ValueError(error_message)

        return config
