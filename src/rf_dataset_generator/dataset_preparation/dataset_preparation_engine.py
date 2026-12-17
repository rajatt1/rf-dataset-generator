
from copy import deepcopy
from typing import Any, Dict, List, Optional

import numpy as np

from rf_dataset_generator.dataset_preparation.segmentation import SignalSegmenter
from rf_dataset_generator.dataset_preparation.label_generator import LabelGenerator
from rf_dataset_generator.dataset_preparation.normalization import SignalNormalizer
from rf_dataset_generator.dataset_preparation.dataset_splitter import DatasetSplitter
from rf_dataset_generator.dataset_preparation.dataset_validator import DatasetValidator
from rf_dataset_generator.dataset_preparation.iq_converter import ComplexToRealIQConverter


class DatasetPreparationEngine:
    """
    Coordinate the complete RF dataset preparation pipeline.

    Pipeline:
        Raw I/Q signals
            -> Segmentation
            -> Label generation
            -> Signal normalization
            -> Dataset splitting
            -> Dataset validation

    Each input signal must have:
        signal: 1D complex NumPy array
        modulation: Supported modulation name
        signal_id: Unique signal identifier

    Optional fields:
        experiment_id: Experiment identifier
        metadata: Additional signal information
    """

    def __init__(
        self,
        window_length: int = 128,
        stride: int = 64,
        normalization_method: str = "rms",
        train_ratio: float = 0.70,
        validation_ratio: float = 0.15,
        test_ratio: float = 0.15,
        random_state: int = 42,
        modulation_mapping: Optional[Dict[str, int]] = None,
        imbalance_threshold: float = 1.5,
    ) -> None:

        # 1. Initialize label generator and class mapping.
        self.label_generator = LabelGenerator(
            modulation_mapping=modulation_mapping
        )

        class_mapping = self.label_generator.get_class_mapping()

        # 2. Initialize segmentation component.
        self.segmenter = SignalSegmenter(
            window_length=window_length,
            stride=stride,
        )

        # 3. Initialize normalization component.
        self.normalizer = SignalNormalizer(
            method=normalization_method
        )

        # Initialize complex-to-real I/Q converter.
        self.iq_converter = ComplexToRealIQConverter()

        # 4. Initialize dataset splitter.
        self.splitter = DatasetSplitter(
            train_ratio=train_ratio,
            validation_ratio=validation_ratio,
            test_ratio=test_ratio,
            random_state=random_state,
        )

        # 5. Initialize dataset validator.
        self.validator = DatasetValidator(
            expected_window_length=window_length,
            expected_classes=list(class_mapping.keys()),
            class_mapping=class_mapping,
            imbalance_threshold=imbalance_threshold,
        )

        # 6. Store configuration.
        self.config = {
            "window_length": window_length,
            "stride": stride,
            "normalization_method": normalization_method,
            "split_ratios": {
                "train": train_ratio,
                "validation": validation_ratio,
                "test": test_ratio,
            },
            "random_state": random_state,
            "modulation_mapping": class_mapping,
            "imbalance_threshold": imbalance_threshold,
        }

        # 7. Initialize pipeline state.
        self.signal_records: List[Dict[str, Any]] = []

        self.processed_windows: Optional[np.ndarray] = None
        self.processed_labels: Optional[List[Dict[str, Any]]] = None

        self.prepared_dataset: Optional[Dict[str, Any]] = None
        self.validation_report: Optional[Dict[str, Any]] = None

    # ---------------------------------------------------------
    # Configuration
    # ---------------------------------------------------------

    def get_config(self) -> Dict[str, Any]:
        """Return an independent copy of the engine configuration."""
        return deepcopy(self.config)

    # ---------------------------------------------------------
    # Signal registration
    # ---------------------------------------------------------

    def add_signal(self, record: Dict[str, Any]) -> int:
        """
        Validate and register one received I/Q signal.

        Returns:
            int: Total number of registered signals.
        """

        if not isinstance(record, dict):
            raise TypeError("record must be a dictionary.")

        required_fields = {"signal", "modulation", "signal_id"}
        missing_fields = required_fields - record.keys()

        if missing_fields:
            raise ValueError(
                f"Missing required fields: {sorted(missing_fields)}"
            )

        signal = record["signal"]
        modulation = record["modulation"]
        signal_id = record["signal_id"]

        experiment_id = record.get("experiment_id", "EXP_001")
        metadata = record.get("metadata", {})

        # Validate I/Q signal.
        if not isinstance(signal, np.ndarray):
            raise TypeError("signal must be a NumPy array.")

        if signal.ndim != 1:
            raise ValueError("signal must be a 1D array.")

        if signal.size == 0:
            raise ValueError("signal cannot be empty.")

        if not np.iscomplexobj(signal):
            raise TypeError("signal must contain complex I/Q samples.")

        if not np.all(np.isfinite(signal)):
            raise ValueError("signal contains NaN or infinite values.")

        # Validate modulation.
        class_mapping = self.label_generator.get_class_mapping()

        if not isinstance(modulation, str) or modulation not in class_mapping:
            raise ValueError(
                f"Unsupported modulation '{modulation}'. "
                f"Supported modulations: {list(class_mapping.keys())}"
            )

        # Validate identifiers.
        if not isinstance(signal_id, str) or not signal_id.strip():
            raise ValueError("signal_id must be a non-empty string.")

        if not isinstance(experiment_id, str) or not experiment_id.strip():
            raise ValueError("experiment_id must be a non-empty string.")

        if not isinstance(metadata, dict):
            raise TypeError("metadata must be a dictionary.")

        # Prevent duplicate signal identifiers.
        existing_ids = {
            item["signal_id"] for item in self.signal_records
        }

        if signal_id in existing_ids:
            raise ValueError(
                f"Duplicate signal_id '{signal_id}'. "
                "Each signal must have a unique ID."
            )

        # Store independent copies.
        stored_record = {
            "signal": signal.copy(),
            "modulation": modulation,
            "signal_id": signal_id,
            "experiment_id": experiment_id,
            "metadata": deepcopy(metadata),
        }

        self.signal_records.append(stored_record)

        # New input makes all previous processing results stale.
        self._invalidate_processed_data()

        return len(self.signal_records)

    # ---------------------------------------------------------
    # Internal state management
    # ---------------------------------------------------------

    def _invalidate_processed_data(self) -> None:
        """Clear all results derived from registered input signals."""

        self.processed_windows = None
        self.processed_labels = None
        self.prepared_dataset = None
        self.validation_report = None

    # ---------------------------------------------------------
    # Signal processing
    # ---------------------------------------------------------

    def process_signals(self) -> Dict[str, Any]:
        """
        Segment, label, and normalize all registered signals.

        Returns:
            dict:
                windows: Processed I/Q windows
                labels: Corresponding metadata and labels
        """

        if not self.signal_records:
            raise ValueError("No signals available. Add signals first.")

        # Invalidate old results before starting a new processing run.
        self._invalidate_processed_data()

        all_windows = []
        all_labels = []

        for record in self.signal_records:

            signal = record["signal"]

            # 1. Segment the received I/Q signal.
            windows = self.segmenter.segment(signal)

            # 2. Generate one label for each window.
            labels = self.label_generator.generate_labels(
                num_windows=len(windows),
                modulation=record["modulation"],
                signal_id=record["signal_id"],
                experiment_id=record["experiment_id"],
                metadata=record["metadata"],
            )

            # 3. Preserve original power before normalization.
            for window, label in zip(windows, labels):
                label["original_average_power"] = float(
                    np.mean(np.abs(window) ** 2)
                )

            # 4. Normalize each window independently.
            normalized_windows = self.normalizer.normalize_windows(windows)

            # 5. Aggregate windows and labels.
            all_windows.extend(normalized_windows)
            all_labels.extend(labels)

        # Store processed data only after successful processing.
        self.processed_windows = np.asarray(all_windows)
        self.processed_labels = all_labels

        return {
            "windows": self.processed_windows,
            "labels": self.processed_labels,
        }

    # ---------------------------------------------------------
    # Dataset splitting and validation
    # ---------------------------------------------------------

    def prepare_dataset(self) -> Dict[str, Any]:
        """
        Split processed windows and validate the resulting dataset.

        Returns:
            dict: Prepared train, validation, and test datasets.
        """

        if self.processed_windows is None or self.processed_labels is None:
            raise ValueError(
                "No processed signals available. "
                "Call process_signals() first."
            )

        if len(self.processed_windows) == 0:
            raise ValueError("Processed dataset is empty.")

        # Invalidate any previous preparation result.
        self.prepared_dataset = None
        self.validation_report = None

        # 1. Split dataset.
        splits = self.splitter.split(
            self.processed_windows,
            self.processed_labels,
        )

        # 2. Generate ML-ready I/Q arrays and modulation targets.
        class_mapping = self.label_generator.get_class_mapping()

        for split_name in ("train", "validation", "test"):
            split = splits[split_name]

            # Preserve complex windows; create a separate real I/Q array.
            split["X_iq"] = self.iq_converter.convert(
                split["windows"]
            )

            # Generate integer targets using the existing class mapping.
            split["y_modulation"] = np.asarray(
                [
                    class_mapping[label["modulation"]]
                    for label in split["labels"]
                ],
                dtype=np.int64,
            )

        # 3. Validate the splits.
        validation_report = self.validator.validate(splits)
        self.validation_report = validation_report

        # 3. Stop if validation reports errors.
        if validation_report["overall_status"] == "ERROR":
            raise ValueError(
                "Dataset validation failed. "
                f"Report: {validation_report}"
            )

        # 4. Construct final dataset.
        self.prepared_dataset = {
            "train": splits["train"],
            "validation": splits["validation"],
            "test": splits["test"],
            "class_mapping": self.label_generator.get_class_mapping(),
            "validation_report": validation_report,
            "metadata": {
                "config": self.get_config(),
                "total_signals": len(self.signal_records),
                "total_windows": len(self.processed_windows),
            },
        }

        return deepcopy(self.prepared_dataset)

    # ---------------------------------------------------------
    # Dataset retrieval
    # ---------------------------------------------------------

    def get_dataset(self) -> Dict[str, Any]:
        """Return an independent copy of the prepared dataset."""

        if self.prepared_dataset is None:
            raise ValueError(
                "Dataset is not prepared. Call prepare_dataset() first."
            )

        return deepcopy(self.prepared_dataset)

    # ---------------------------------------------------------
    # Dataset summary
    # ---------------------------------------------------------

    def get_summary(self) -> Dict[str, Any]:
        """Return dataset preparation statistics."""

        summary = {
            "total_signals": len(self.signal_records),
            "processed": self.processed_windows is not None,
            "prepared": self.prepared_dataset is not None,
            "window_length": self.config["window_length"],
            "stride": self.config["stride"],
            "normalization_method": self.config["normalization_method"],
        }

        if self.processed_windows is not None:
            summary["total_windows"] = len(self.processed_windows)

        if self.prepared_dataset is not None:

            summary["splits"] = {}

            for split_name in ["train", "validation", "test"]:

                split = self.prepared_dataset[split_name]

                class_distribution = {}

                for label in split["labels"]:
                    modulation = label["modulation"]

                    class_distribution[modulation] = (
                        class_distribution.get(modulation, 0) + 1
                    )

                summary["splits"][split_name] = {
                    "windows": len(split["windows"]),
                    "class_distribution": class_distribution,
                    "iq_shape": split["X_iq"].shape,
                    "modulation_target_shape": (
                        split["y_modulation"].shape
                    ),
                }

            summary["validation_status"] = (
                self.prepared_dataset["validation_report"]["overall_status"]
            )

        return summary

    # ---------------------------------------------------------
    # Reset
    # ---------------------------------------------------------

    def reset(self) -> bool:
        """
        Clear all registered signals and processing results.

        Configuration and initialized components are retained.
        """

        self.signal_records = []
        self._invalidate_processed_data()

        return True
