
from copy import deepcopy
from numbers import Integral
from typing import Any

import numpy as np


class LabelGenerator:
    """
    Generate ground-truth labels and metadata for segmented
    RF signal windows.
    """

    DEFAULT_MODULATION_MAPPING = {
        "BPSK": 0,
        "QPSK": 1,
        "8PSK": 2,
        "16QAM": 3,
    }

    RESERVED_FIELDS = {
        "experiment_id",
        "signal_id",
        "window_id",
        "modulation",
        "modulation_id",
    }

    def __init__(self, modulation_mapping=None):
        """
        Initialize the label generator.

        Args:
            modulation_mapping: Optional custom modulation-to-ID mapping.
        """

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

        ids = list(mapping.values())

        if len(ids) != len(set(ids)):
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
    def _validate_metadata(metadata):
        if metadata is None:
            return {}

        if not isinstance(metadata, dict):
            raise TypeError("metadata must be a dictionary.")

        for key in metadata:
            if not isinstance(key, str) or not key.strip():
                raise ValueError(
                    "Metadata keys must be non-empty strings."
                )

            if key in LabelGenerator.RESERVED_FIELDS:
                raise ValueError(
                    f"Metadata cannot overwrite reserved field: {key}"
                )

        return metadata

    def generate_labels(
        self,
        num_windows: int,
        modulation: str,
        signal_id: str,
        experiment_id: str = "EXP_001",
        metadata: dict[str, Any] | None = None,
        start_window_id: int = 0,
    ) -> list[dict]:
        """
        Generate one metadata record for every signal window.

        Args:
            num_windows: Number of segmented windows.
            modulation: Ground-truth modulation scheme.
            signal_id: Identifier of the original RF signal.
            experiment_id: Identifier of the experiment.
            metadata: Additional signal/channel metadata.
            start_window_id: Starting window identifier.

        Returns:
            List of dictionaries, one for each window.
        """

        if (
            not isinstance(num_windows, Integral)
            or isinstance(num_windows, (bool, np.bool_))
            or num_windows <= 0
        ):
            raise ValueError(
                "num_windows must be a positive integer."
            )

        if (
            not isinstance(start_window_id, Integral)
            or isinstance(start_window_id, (bool, np.bool_))
            or start_window_id < 0
        ):
            raise ValueError(
                "start_window_id must be a non-negative integer."
            )

        self._validate_identifier(signal_id, "signal_id")
        self._validate_identifier(experiment_id, "experiment_id")
        self._validate_identifier(modulation, "modulation")

        if modulation not in self.modulation_mapping:
            raise ValueError(
                f"Unsupported modulation: {modulation}. "
                f"Supported modulations: "
                f"{list(self.modulation_mapping.keys())}"
            )

        metadata = self._validate_metadata(metadata)

        modulation_id = self.modulation_mapping[modulation]

        labels = []

        for index in range(num_windows):
            label = {
                "experiment_id": experiment_id,
                "signal_id": signal_id,
                "window_id": int(start_window_id + index),
                "modulation": modulation,
                "modulation_id": int(modulation_id),
            }

            label.update(deepcopy(metadata))
            labels.append(label)

        return labels

    def get_class_mapping(self) -> dict:
        """Return the modulation-to-class-ID mapping."""

        return self.modulation_mapping.copy()

    def get_info(self) -> dict:
        """Return label generator configuration."""

        return {
            "supported_modulations": list(
                self.modulation_mapping.keys()
            ),
            "num_classes": len(self.modulation_mapping),
            "modulation_mapping": self.get_class_mapping(),
        }
