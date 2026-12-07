
from collections import Counter, defaultdict

import numpy as np


class DatasetSplitter:
    """
    Stratified group-based splitting for RF datasets.

    All windows belonging to one signal_id remain in the same split.
    Class proportions are maintained as closely as possible.
    """

    def __init__(
        self,
        train_ratio=0.70,
        validation_ratio=0.15,
        test_ratio=0.15,
        random_state=42,
    ):
        ratios = [
            train_ratio,
            validation_ratio,
            test_ratio,
        ]

        for ratio in ratios:
            if (
                not isinstance(
                    ratio,
                    (int, float, np.integer, np.floating)
                )
                or isinstance(ratio, (bool, np.bool_))
                or not np.isfinite(ratio)
                or ratio <= 0
            ):
                raise ValueError(
                    "All ratios must be positive finite numbers."
                )

        if not np.isclose(sum(ratios), 1.0):
            raise ValueError("Split ratios must sum to 1.")

        if (
            not isinstance(random_state, (int, np.integer))
            or isinstance(random_state, (bool, np.bool_))
        ):
            raise TypeError("random_state must be an integer.")

        self.ratios = {
            "train": float(train_ratio),
            "validation": float(validation_ratio),
            "test": float(test_ratio),
        }

        self.random_state = int(random_state)

    @staticmethod
    def _validate_inputs(windows, labels):
        if not isinstance(windows, np.ndarray):
            raise TypeError("windows must be a NumPy array.")

        if windows.ndim != 2:
            raise ValueError("windows must be a 2D array.")

        if windows.shape[0] == 0 or windows.shape[1] == 0:
            raise ValueError("windows cannot be empty.")

        if not np.all(np.isfinite(windows)):
            raise ValueError("windows contain NaN or infinite values.")

        if not isinstance(labels, list):
            raise TypeError("labels must be a list.")

        if len(labels) != len(windows):
            raise ValueError(
                "Number of labels must equal number of windows."
            )

        for index, label in enumerate(labels):
            if not isinstance(label, dict):
                raise TypeError(
                    f"Label at index {index} must be a dictionary."
                )

            for field in ("signal_id", "modulation"):
                value = label.get(field)

                if not isinstance(value, str) or not value.strip():
                    raise ValueError(
                        f"Label at index {index} has an invalid {field}."
                    )

    def _allocate_groups(self, group_ids, rng):
        """
        Allocate signal groups according to configured ratios.

        Uses the largest-remainder method so the total number
        of allocated groups exactly equals the input group count.
        """

        group_count = len(group_ids)

        if group_count < 3:
            raise ValueError(
                "Each modulation class needs at least three "
                "unique signal groups."
            )

        split_names = list(self.ratios.keys())

        exact_counts = np.array([
            group_count * self.ratios[name]
            for name in split_names
        ])

        allocated_counts = np.floor(exact_counts).astype(int)

        remaining = group_count - allocated_counts.sum()

        fractional_parts = exact_counts - allocated_counts

        # Randomize tie-breaking while keeping reproducibility.
        tie_break = rng.random(len(split_names))

        order = sorted(
            range(len(split_names)),
            key=lambda i: (
                -fractional_parts[i],
                tie_break[i],
            ),
        )

        for index in order[:remaining]:
            allocated_counts[index] += 1

        if np.any(allocated_counts == 0):
            raise ValueError(
                "The selected ratios and number of signal groups "
                "would leave at least one split empty for a class. "
                "Increase the number of signals or adjust the ratios."
            )

        shuffled_groups = np.array(group_ids, dtype=object)
        rng.shuffle(shuffled_groups)

        assignments = {}
        start = 0

        for name, count in zip(split_names, allocated_counts):
            selected_groups = shuffled_groups[
                start:start + count
            ]

            assignments[name] = set(selected_groups.tolist())
            start += count

        return assignments

    def split(self, windows, labels):
        """
        Split windows and labels into train, validation and test.

        Returns a dictionary containing:
            windows: split window array
            labels: corresponding label list
            indices: original window indices
        """

        self._validate_inputs(windows, labels)

        rng = np.random.default_rng(self.random_state)

        # Group original signal IDs by modulation class.
        class_groups = defaultdict(set)
        group_to_class = {}

        for label in labels:
            signal_id = label["signal_id"]
            modulation = label["modulation"]

            if (
                signal_id in group_to_class
                and group_to_class[signal_id] != modulation
            ):
                raise ValueError(
                    f"Signal {signal_id} has multiple modulation labels."
                )

            group_to_class[signal_id] = modulation
            class_groups[modulation].add(signal_id)

        # Allocate groups independently for each modulation class.
        split_groups = {
            name: set()
            for name in self.ratios
        }

        for modulation, group_ids in sorted(class_groups.items()):
            assignments = self._allocate_groups(
                list(group_ids),
                rng,
            )

            for split_name, selected_groups in assignments.items():
                split_groups[split_name].update(selected_groups)

        # Convert signal group assignments into window indices.
        result = {}

        for split_name in self.ratios:
            indices = np.array([
                index
                for index, label in enumerate(labels)
                if label["signal_id"] in split_groups[split_name]
            ], dtype=int)

            result[split_name] = {
                "windows": windows[indices].copy(),
                "labels": [
                    labels[index].copy()
                    for index in indices
                ],
                "indices": indices,
            }

        self._validate_group_separation(result)

        return result

    @staticmethod
    def _validate_group_separation(splits):
        """Ensure no original signal occurs in multiple splits."""

        split_groups = {
            name: {
                label["signal_id"]
                for label in data["labels"]
            }
            for name, data in splits.items()
        }

        names = list(split_groups)

        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                if split_groups[names[i]] & split_groups[names[j]]:
                    raise RuntimeError(
                        f"Data leakage between {names[i]} "
                        f"and {names[j]}."
                    )

    @staticmethod
    def get_split_summary(splits):
        """Return window, signal and modulation counts."""

        summary = {}

        for split_name, data in splits.items():
            labels = data["labels"]

            summary[split_name] = {
                "num_windows": len(labels),
                "num_signals": len({
                    label["signal_id"] for label in labels
                }),
                "class_distribution": dict(
                    Counter(
                        label["modulation"] for label in labels
                    )
                ),
            }

        return summary

    def get_info(self):
        return {
            **self.ratios,
            "random_state": self.random_state,
            "strategy": "stratified_group_largest_remainder",
        }
