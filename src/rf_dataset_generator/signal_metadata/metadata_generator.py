from copy import deepcopy
from dataclasses import asdict, is_dataclass
from numbers import Integral

import numpy as np


class MetadataGenerator:
    """
    Combine signal-level ground truth, waveform metadata,
    processing metadata and generation information.
    """

    def __init__(self):
        pass

    @staticmethod
    def _validate_dictionary(value, name):
        if not isinstance(value, dict):
            raise TypeError(f"{name} must be a dictionary.")

        return deepcopy(value)

    @staticmethod
    def _convert_processing_metadata(metadata):
        if metadata is None:
            return None

        if isinstance(metadata, dict):
            return deepcopy(metadata)

        if is_dataclass(metadata) and not isinstance(metadata, type):
            return asdict(metadata)

        raise TypeError(
            "processing_metadata must be a dictionary, "
            "dataclass instance, or None."
        )

    @staticmethod
    def _validate_random_seed(random_seed):
        if random_seed is None:
            return None

        if (
            not isinstance(random_seed, Integral)
            or isinstance(random_seed, (bool, np.bool_))
            or random_seed < 0
        ):
            raise ValueError(
                "random_seed must be a non-negative integer or None."
            )

        return int(random_seed)

    @staticmethod
    def _validate_generation_history(history):
        if history is None:
            return []

        if not isinstance(history, list):
            raise TypeError(
                "generation_history must be a list."
            )

        for step in history:
            if not isinstance(step, str) or not step.strip():
                raise ValueError(
                    "Every generation history entry must "
                    "be a non-empty string."
                )

        return list(history)

    def generate(
        self,
        ground_truth,
        signal_metadata,
        processing_metadata=None,
        random_seed=None,
        generation_history=None,
    ):
        """
        Generate one complete signal-level metadata record.

        Args:
            ground_truth: Output from GroundTruthGenerator.
            signal_metadata: Output from SignalMetadata.
            processing_metadata: Optional T03 ProcessingMetadata.
            random_seed: Experiment random seed.
            generation_history: Ordered list of generation steps.

        Returns:
            Complete signal-level metadata dictionary.
        """

        ground_truth = self._validate_dictionary(
            ground_truth,
            "ground_truth",
        )

        signal_metadata = self._validate_dictionary(
            signal_metadata,
            "signal_metadata",
        )

        required_ground_truth = {
            "signal_id",
            "experiment_id",
            "modulation",
            "modulation_id",
            "source_type",
            "number_of_input_bits",
            "number_of_symbols",
        }

        missing_ground_truth = (
            required_ground_truth - set(ground_truth)
        )

        if missing_ground_truth:
            raise ValueError(
                "Ground truth is missing required fields: "
                f"{sorted(missing_ground_truth)}"
            )

        for field in ("signal_id", "experiment_id"):
            value = ground_truth[field]

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"ground_truth {field} must be a non-empty string."
                )

        required_signal_metadata = {
            "representation",
            "generation_stage",
            "sample_count",
            "dtype",
            "samples_per_symbol",
            "waveform_metrics",
            "pulse_shaping",
            "channel_conditions",
        }

        missing_signal_metadata = (
            required_signal_metadata - set(signal_metadata)
        )

        if missing_signal_metadata:
            raise ValueError(
                "Signal metadata is missing required fields: "
                f"{sorted(missing_signal_metadata)}"
            )

        processing_info = self._convert_processing_metadata(
            processing_metadata
        )

        seed = self._validate_random_seed(random_seed)

        history = self._validate_generation_history(
            generation_history
        )

        return {
            "schema_version": "1.0",
            "signal_id": ground_truth["signal_id"],
            "experiment_id": ground_truth["experiment_id"],
            "ground_truth": {
                key: value
                for key, value in ground_truth.items()
                if key not in {"signal_id", "experiment_id"}
            },
            "signal_metadata": signal_metadata,
            "processing_metadata": processing_info,
            "generation": {
                "random_seed": seed,
                "history": history,
            },
        }
