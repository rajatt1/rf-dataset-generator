from numbers import Integral

import numpy as np


class GroundTruthGenerator:
    """
    Generate signal-level ground-truth information.

    This component describes the known properties of a generated
    signal. It does not modify the I/Q waveform.
    """

    DEFAULT_MODULATION_MAPPING = {
        "BPSK": 0,
        "QPSK": 1,
        "8PSK": 2,
        "16QAM": 3,
    }

    def __init__(self, modulation_mapping=None):
        mapping = (
            self.DEFAULT_MODULATION_MAPPING
            if modulation_mapping is None
            else modulation_mapping
        )

        self._validate_mapping(mapping)
        self.modulation_mapping = dict(mapping)

    @staticmethod
    def _validate_mapping(mapping):
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError(
                "modulation_mapping must be a non-empty dictionary."
            )

        if len(mapping) != len(set(mapping)):
            raise ValueError("Duplicate modulation names found.")

        class_ids = list(mapping.values())

        if len(class_ids) != len(set(class_ids)):
            raise ValueError("Modulation IDs must be unique.")

        for name, class_id in mapping.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError(
                    "Modulation names must be non-empty strings."
                )

            if (
                not isinstance(class_id, Integral)
                or isinstance(class_id, (bool, np.bool_))
                or class_id < 0
            ):
                raise ValueError(
                    "Modulation IDs must be non-negative integers."
                )

    @staticmethod
    def _validate_identifier(value, name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{name} must be a non-empty string."
            )

    @staticmethod
    def _validate_non_negative_integer(value, name):
        if (
            not isinstance(value, Integral)
            or isinstance(value, (bool, np.bool_))
            or value < 0
        ):
            raise ValueError(
                f"{name} must be a non-negative integer."
            )

    def generate(
        self,
        modulation,
        signal_id,
        experiment_id,
        source_type,
        number_of_input_bits,
        number_of_symbols,
    ):
        """
        Generate ground truth for one complete RF signal.
        """

        self._validate_identifier(signal_id, "signal_id")
        self._validate_identifier(experiment_id, "experiment_id")
        self._validate_identifier(modulation, "modulation")
        self._validate_identifier(source_type, "source_type")

        self._validate_non_negative_integer(
            number_of_input_bits,
            "number_of_input_bits",
        )

        self._validate_non_negative_integer(
            number_of_symbols,
            "number_of_symbols",
        )

        if modulation not in self.modulation_mapping:
            raise ValueError(
                f"Unsupported modulation: {modulation}. "
                f"Supported modulations: "
                f"{list(self.modulation_mapping.keys())}"
            )

        return {
            "signal_id": signal_id,
            "experiment_id": experiment_id,
            "modulation": modulation,
            "modulation_id": int(
                self.modulation_mapping[modulation]
            ),
            "source_type": source_type,
            "number_of_input_bits": int(number_of_input_bits),
            "number_of_symbols": int(number_of_symbols),
        }

    def get_class_mapping(self):
        """Return a copy of the modulation-to-class-ID mapping."""

        return self.modulation_mapping.copy()
