
from collections import Counter

import numpy as np


class DatasetValidator:
    """
    Validate prepared RF datasets.

    Checks:
        1. Split structure
        2. Window shape
        3. Numerical values
        4. Label validity
        5. Class distribution
        6. Signal leakage
        7. Dataset integrity
    """

    def __init__(
        self,
        expected_window_length=128,
        expected_classes=None,
        class_mapping=None,
        imbalance_threshold=1.5,
    ):
        if (
            not isinstance(expected_window_length, (int, np.integer))
            or isinstance(expected_window_length, (bool, np.bool_))
            or expected_window_length <= 0
        ):
            raise ValueError(
                "expected_window_length must be a positive integer."
            )

        if (
            not isinstance(imbalance_threshold, (int, float))
            or isinstance(imbalance_threshold, (bool, np.bool_))
            or not np.isfinite(imbalance_threshold)
            or imbalance_threshold < 1
        ):
            raise ValueError(
                "imbalance_threshold must be a finite number >= 1."
            )

        self.expected_window_length = int(expected_window_length)
        self.expected_classes = (
            set(expected_classes) if expected_classes is not None else None
        )
        self.class_mapping = class_mapping
        self.imbalance_threshold = float(imbalance_threshold)

        if class_mapping is not None:
            if not isinstance(class_mapping, dict) or not class_mapping:
                raise ValueError("class_mapping must be a non-empty dictionary.")

            if len(set(class_mapping.values())) != len(class_mapping):
                raise ValueError("Class IDs must be unique.")

    @staticmethod
    def _add_check(report, name, status, message, details=None):
        report["checks"].append({
            "name": name,
            "status": status,
            "message": message,
            "details": details or {},
        })

    def _validate_split_structure(self, splits, report):
        required_splits = {"train", "validation", "test"}

        if not isinstance(splits, dict):
            self._add_check(
                report, "split_structure", "ERROR",
                "Splits must be a dictionary."
            )
            return False

        missing = required_splits - set(splits.keys())

        if missing:
            self._add_check(
                report, "split_structure", "ERROR",
                "Required dataset splits are missing.",
                {"missing_splits": sorted(missing)},
            )
            return False

        for name in required_splits:
            data = splits[name]

            if not isinstance(data, dict):
                self._add_check(
                    report, "split_structure", "ERROR",
                    f"{name} must contain a dictionary."
                )
                return False

            for field in ("windows", "labels", "indices"):
                if field not in data:
                    self._add_check(
                        report, "split_structure", "ERROR",
                        f"{name} is missing '{field}'."
                    )
                    return False

        self._add_check(
            report, "split_structure", "PASS",
            "Train, validation and test structures are present."
        )
        return True

    def _validate_window_data(self, splits, report):
        all_valid = True

        for name in ("train", "validation", "test"):
            windows = splits[name]["windows"]

            if not isinstance(windows, np.ndarray):
                all_valid = False
                self._add_check(
                    report, f"{name}_window_shape", "ERROR",
                    "Windows must be a NumPy array."
                )
                continue

            if windows.ndim != 2:
                all_valid = False
                self._add_check(
                    report, f"{name}_window_shape", "ERROR",
                    "Windows must have two dimensions."
                )
                continue

            if windows.shape[0] == 0:
                all_valid = False
                self._add_check(
                    report, f"{name}_window_shape", "ERROR",
                    "Dataset split is empty."
                )
                continue

            if windows.shape[1] != self.expected_window_length:
                all_valid = False
                self._add_check(
                    report, f"{name}_window_shape", "ERROR",
                    "Unexpected window length.",
                    {
                        "expected": self.expected_window_length,
                        "actual": windows.shape[1],
                    },
                )
                continue

            self._add_check(
                report, f"{name}_window_shape", "PASS",
                "Window dimensions are correct.",
                {"shape": windows.shape},
            )

            if not np.issubdtype(windows.dtype, np.number):
                all_valid = False
                self._add_check(
                    report, f"{name}_numerical_values", "ERROR",
                    "Window data must have a numerical data type."
                )
            elif not np.all(np.isfinite(windows)):
                all_valid = False
                self._add_check(
                    report, f"{name}_numerical_values", "ERROR",
                    "NaN or infinite values detected."
                )
            else:
                self._add_check(
                    report, f"{name}_numerical_values", "PASS",
                    "All numerical values are finite."
                )

            if not np.iscomplexobj(windows):
                all_valid = False
                self._add_check(
                    report, f"{name}_complex_data", "ERROR",
                    "RF windows must contain complex I/Q samples."
                )
            else:
                self._add_check(
                    report, f"{name}_complex_data", "PASS",
                    "Complex I/Q samples detected."
                )

        return all_valid

    def _validate_labels(self, splits, report):
        all_valid = True
        observed_classes = set()
        observed_mapping = {}

        for name in ("train", "validation", "test"):
            windows = splits[name]["windows"]
            labels = splits[name]["labels"]

            if not isinstance(labels, list):
                all_valid = False
                self._add_check(
                    report, f"{name}_labels", "ERROR",
                    "Labels must be a list."
                )
                continue

            if len(labels) != len(windows):
                all_valid = False
                self._add_check(
                    report, f"{name}_labels", "ERROR",
                    "Window and label counts do not match.",
                    {
                        "windows": len(windows),
                        "labels": len(labels),
                    },
                )
                continue

            split_valid = True

            for index, label in enumerate(labels):
                if not isinstance(label, dict):
                    split_valid = False
                    break

                required = (
                    "experiment_id",
                    "signal_id",
                    "window_id",
                    "modulation",
                )

                if any(
                    not isinstance(label.get(field), str)
                    or not label[field].strip()
                    for field in required
                    if field != "window_id"
                ):
                    split_valid = False
                    break

                if (
                    "window_id" not in label
                    or not isinstance(
                        label["window_id"], (int, np.integer)
                    )
                    or isinstance(label["window_id"], (bool, np.bool_))
                    or label["window_id"] < 0
                ):
                    split_valid = False
                    break

                source_group_id = label.get("source_group_id")

                if source_group_id is not None and (
                    not isinstance(source_group_id, str)
                    or not source_group_id.strip()
                ):
                    split_valid = False
                    break

                modulation = label["modulation"]
                observed_classes.add(modulation)

                if "modulation_id" in label:
                    modulation_id = label["modulation_id"]

                    if (
                        not isinstance(modulation_id, (int, np.integer))
                        or isinstance(modulation_id, (bool, np.bool_))
                        or modulation_id < 0
                    ):
                        split_valid = False
                        break

                    if modulation in observed_mapping:
                        if observed_mapping[modulation] != modulation_id:
                            split_valid = False
                            break
                    else:
                        observed_mapping[modulation] = modulation_id

                    if self.class_mapping is not None:
                        if self.class_mapping.get(modulation) != modulation_id:
                            split_valid = False
                            break

            if split_valid:
                self._add_check(
                    report, f"{name}_labels", "PASS",
                    "Labels are valid and aligned with windows."
                )
            else:
                all_valid = False
                self._add_check(
                    report, f"{name}_labels", "ERROR",
                    "Invalid or inconsistent label information detected."
                )

        if self.expected_classes is not None:
            missing_classes = self.expected_classes - observed_classes
            unexpected_classes = observed_classes - self.expected_classes

            if missing_classes or unexpected_classes:
                all_valid = False
                self._add_check(
                    report, "expected_classes", "ERROR",
                    "Observed modulation classes do not match expectations.",
                    {
                        "missing": sorted(missing_classes),
                        "unexpected": sorted(unexpected_classes),
                    },
                )
            else:
                self._add_check(
                    report, "expected_classes", "PASS",
                    "All expected modulation classes are present."
                )

        return all_valid

    def _validate_class_distribution(self, splits, report):
        for name in ("train", "validation", "test"):
            labels = splits[name]["labels"]

            if not labels:
                continue

            distribution = Counter(
                label["modulation"]
                for label in labels
            )

            if self.expected_classes is not None:
                for modulation in self.expected_classes:
                    distribution.setdefault(modulation, 0)

            positive_counts = [
                count for count in distribution.values()
                if count > 0
            ]

            if len(positive_counts) < 2:
                self._add_check(
                    report, f"{name}_class_distribution", "WARNING",
                    "Insufficient classes to assess class balance.",
                    {"distribution": dict(distribution)},
                )
                continue

            imbalance_ratio = (
                max(positive_counts) / min(positive_counts)
            )

            status = (
                "WARNING"
                if imbalance_ratio > self.imbalance_threshold
                else "PASS"
            )

            message = (
                "Potential class imbalance detected."
                if status == "WARNING"
                else "Class distribution is within the configured threshold."
            )

            self._add_check(
                report,
                f"{name}_class_distribution",
                status,
                message,
                {
                    "distribution": dict(distribution),
                    "imbalance_ratio": round(imbalance_ratio, 3),
                    "threshold": self.imbalance_threshold,
                },
            )

    def _validate_leakage(self, splits, report):
        """Check both signal-level and source-group-level leakage."""

        signal_groups = {}
        source_groups = {}

        for name in ("train", "validation", "test"):
            labels = splits[name]["labels"]

            signal_groups[name] = {
                label["signal_id"]
                for label in labels
                if isinstance(label, dict)
                and isinstance(label.get("signal_id"), str)
            }

            source_groups[name] = {
                (
                    "source_group",
                    label["source_group_id"]
                )
                if (
                    isinstance(label.get("source_group_id"), str)
                    and label["source_group_id"].strip()
                )
                else (
                    "signal",
                    label["signal_id"]
                )
                for label in labels
                if isinstance(label, dict)
                and isinstance(label.get("signal_id"), str)
            }

        names = list(source_groups)
        signal_overlaps = {}
        source_overlaps = {}

        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                first, second = names[i], names[j]

                signal_overlap = (
                    signal_groups[first] & signal_groups[second]
                )

                source_overlap = (
                    source_groups[first] & source_groups[second]
                )

                if signal_overlap:
                    signal_overlaps[
                        f"{first}_{second}"
                    ] = sorted(signal_overlap)

                if source_overlap:
                    source_overlaps[
                        f"{first}_{second}"
                    ] = sorted(map(str, source_overlap))

        signal_leakage = bool(signal_overlaps)
        source_leakage = bool(source_overlaps)

        self._add_check(
            report,
            "signal_leakage",
            "ERROR" if signal_leakage else "PASS",
            "Signal leakage detected."
            if signal_leakage
            else "No signal appears in multiple splits.",
            {"overlaps": signal_overlaps},
        )

        self._add_check(
            report,
            "source_group_leakage",
            "ERROR" if source_leakage else "PASS",
            "Source-group leakage detected."
            if source_leakage
            else "No source group appears in multiple splits.",
            {"overlaps": source_overlaps},
        )


    def _validate_ml_representation(self, splits, report):
        """Validate ML-ready I/Q arrays and modulation targets."""

        ml_fields = {"X_iq", "y_modulation"}

        # Preserve compatibility with legacy datasets.
        has_ml_data = any(
            ml_fields.intersection(splits[name].keys())
            for name in ("train", "validation", "test")
        )

        if not has_ml_data:
            self._add_check(
                report,
                "ml_representation",
                "PASS",
                "No ML arrays supplied; legacy dataset validation applied."
            )
            return

        for name in ("train", "validation", "test"):
            data = splits[name]
            windows = data.get("windows")
            labels = data.get("labels")
            x_iq = data.get("X_iq")
            y_modulation = data.get("y_modulation")

            errors = []

            if x_iq is None:
                errors.append("X_iq is missing.")
            elif not isinstance(x_iq, np.ndarray):
                errors.append("X_iq must be a NumPy array.")
            else:
                expected_shape = (
                    len(windows) if isinstance(windows, np.ndarray) else None,
                    2,
                    self.expected_window_length,
                )

                if x_iq.ndim != 3 or x_iq.shape != expected_shape:
                    errors.append(
                        f"X_iq must have shape {expected_shape}; "
                        f"received {x_iq.shape}."
                    )
                elif x_iq.dtype != np.float32:
                    errors.append("X_iq must have dtype float32.")
                elif not np.all(np.isfinite(x_iq)):
                    errors.append("X_iq contains NaN or infinite values.")
                elif (
                    isinstance(windows, np.ndarray)
                    and windows.ndim == 2
                    and np.iscomplexobj(windows)
                    and windows.shape == (
                        x_iq.shape[0],
                        self.expected_window_length,
                    )
                ):
                    if not np.allclose(
                        x_iq[:, 0, :],
                        windows.real,
                        rtol=1e-5,
                        atol=1e-6,
                    ):
                        errors.append(
                            "X_iq I channel does not match windows.real."
                        )

                    if not np.allclose(
                        x_iq[:, 1, :],
                        windows.imag,
                        rtol=1e-5,
                        atol=1e-6,
                    ):
                        errors.append(
                            "X_iq Q channel does not match windows.imag."
                        )

            if y_modulation is None:
                errors.append("y_modulation is missing.")
            elif not isinstance(y_modulation, np.ndarray):
                errors.append(
                    "y_modulation must be a NumPy array."
                )
            else:
                expected_count = (
                    len(windows) if isinstance(windows, np.ndarray) else None
                )

                if (
                    y_modulation.ndim != 1
                    or y_modulation.shape != (expected_count,)
                ):
                    errors.append(
                        f"y_modulation must have shape ({expected_count},); "
                        f"received {y_modulation.shape}."
                    )
                elif y_modulation.dtype != np.int64:
                    errors.append(
                        "y_modulation must have dtype int64."
                    )
                elif not np.all(np.isfinite(y_modulation)):
                    errors.append(
                        "y_modulation contains non-finite values."
                    )

            # Verify target IDs against the original modulation labels.
            if (
                isinstance(y_modulation, np.ndarray)
                and y_modulation.ndim == 1
                and y_modulation.dtype == np.int64
                and isinstance(labels, list)
                and len(y_modulation) == len(labels)
            ):
                expected_targets = []
                mapping_valid = True

                for label in labels:
                    if not isinstance(label, dict):
                        mapping_valid = False
                        break

                    modulation = label.get("modulation")

                    if self.class_mapping is not None:
                        target = self.class_mapping.get(modulation)
                    else:
                        target = label.get("modulation_id")

                    if (
                        not isinstance(target, (int, np.integer))
                        or isinstance(target, (bool, np.bool_))
                        or target < 0
                    ):
                        mapping_valid = False
                        break

                    expected_targets.append(int(target))

                if not mapping_valid:
                    errors.append(
                        "Could not derive valid target IDs from labels."
                    )
                elif not np.array_equal(
                    y_modulation,
                    np.asarray(expected_targets, dtype=np.int64),
                ):
                    errors.append(
                        "y_modulation does not match modulation labels."
                    )

            self._add_check(
                report,
                f"{name}_ml_representation",
                "ERROR" if errors else "PASS",
                "; ".join(errors)
                if errors
                else "I/Q arrays and modulation targets are valid and aligned.",
                {"errors": errors},
            )

    def _validate_integrity(self, splits, report):
        all_indices = []
        index_error = False

        for name in ("train", "validation", "test"):
            indices = splits[name]["indices"]

            if not isinstance(indices, np.ndarray):
                index_error = True
                continue

            if indices.ndim != 1 or not np.issubdtype(
                indices.dtype, np.integer
            ):
                index_error = True
                continue

            if len(indices) != len(splits[name]["windows"]):
                index_error = True

            if len(indices) != len(splits[name]["labels"]):
                index_error = True

            all_indices.extend(indices.tolist())

        if len(all_indices) != len(set(all_indices)):
            index_error = True

        self._add_check(
            report,
            "window_indices",
            "ERROR" if index_error else "PASS",
            "Invalid, duplicated or misaligned window indices detected."
            if index_error
            else "Window indices are unique and aligned.",
        )

        if not index_error:
            self._add_check(
                report,
                "sample_count",
                "PASS",
                "All split indices are unique across the three datasets.",
                {"total_windows": len(all_indices)},
            )

    def validate(self, splits):
        """
        Run all dataset validation checks.

        Returns a structured report with PASS, WARNING and ERROR results.
        """

        report = {
            "overall_status": "PASS",
            "checks": [],
            "summary": {},
        }

        if not self._validate_split_structure(splits, report):
            report["overall_status"] = "ERROR"
            report["summary"] = {
                "total_checks": len(report["checks"]),
                "passed": 0,
                "warnings": 0,
                "errors": 1,
            }
            return report

        self._validate_window_data(splits, report)
        self._validate_labels(splits, report)
        self._validate_ml_representation(splits, report)
        self._validate_class_distribution(splits, report)
        self._validate_leakage(splits, report)
        self._validate_integrity(splits, report)

        statuses = [
            check["status"]
            for check in report["checks"]
        ]

        report["summary"] = {
            "total_checks": len(statuses),
            "passed": statuses.count("PASS"),
            "warnings": statuses.count("WARNING"),
            "errors": statuses.count("ERROR"),
        }

        if report["summary"]["errors"] > 0:
            report["overall_status"] = "ERROR"
        elif report["summary"]["warnings"] > 0:
            report["overall_status"] = "WARNING"

        return report
