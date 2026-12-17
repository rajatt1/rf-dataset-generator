from collections import Counter, defaultdict

import numpy as np


class DatasetSplitter:
    """
    Stratified group-based splitting for RF datasets.

    All windows from the same source_group_id remain in one split.
    If source_group_id is unavailable, signal_id is used instead.
    """

    def __init__(
        self,
        train_ratio=0.70,
        validation_ratio=0.15,
        test_ratio=0.15,
        random_state=42,
    ):
        ratios = [train_ratio, validation_ratio, test_ratio]

        for ratio in ratios:
            if (
                not isinstance(
                    ratio, (int, float, np.integer, np.floating)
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
    def _group_key(label):
        source_group_id = label.get("source_group_id")

        if source_group_id is not None:
            return ("source_group", source_group_id)

        return ("signal", label["signal_id"])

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
                        f"Label at index {index} has invalid {field}."
                    )

            source_group_id = label.get("source_group_id")

            if source_group_id is not None:
                if (
                    not isinstance(source_group_id, str)
                    or not source_group_id.strip()
                ):
                    raise ValueError(
                        f"Label at index {index} has invalid "
                        "source_group_id."
                    )

    def _allocate_groups(self, group_ids, rng):
        """Allocate complete groups using the largest-remainder method."""

        group_count = len(group_ids)

        if group_count < 3:
            raise ValueError(
                "Each modulation class needs at least three "
                "independent source groups."
            )

        split_names = list(self.ratios.keys())

        exact_counts = np.array([
            group_count * self.ratios[name]
            for name in split_names
        ])

        allocated_counts = np.floor(exact_counts).astype(int)
        remaining = group_count - allocated_counts.sum()
        fractional_parts = exact_counts - allocated_counts

        tie_break = rng.random(len(split_names))

        order = sorted(
            range(len(split_names)),
            key=lambda i: (-fractional_parts[i], tie_break[i]),
        )

        for index in order[:remaining]:
            allocated_counts[index] += 1

        if np.any(allocated_counts == 0):
            raise ValueError(
                "The group count and split ratios would leave a "
                "split without a group for a modulation class."
            )

        shuffled_groups = list(group_ids)
        rng.shuffle(shuffled_groups)

        assignments = {}
        start = 0

        for name, count in zip(split_names, allocated_counts):
            assignments[name] = set(
                shuffled_groups[start:start + count]
            )
            start += count

        return assignments

    def split(self, windows, labels):
        """
        Split windows into train, validation and test.

        Every window belonging to the same source group stays together.
        """

        self._validate_inputs(windows, labels)

        rng = np.random.default_rng(self.random_state)

        group_to_class = {}
        signal_to_group = {}
        class_groups = defaultdict(set)

        for label in labels:
            signal_id = label["signal_id"]
            modulation = label["modulation"]
            group_key = self._group_key(label)

            if (
                signal_id in signal_to_group
                and signal_to_group[signal_id] != group_key
            ):
                raise ValueError(
                    f"Signal {signal_id} is associated with "
                    "multiple source groups."
                )

            signal_to_group[signal_id] = group_key

            if (
                group_key in group_to_class
                and group_to_class[group_key] != modulation
            ):
                raise ValueError(
                    f"Source group {group_key} contains multiple "
                    "modulation classes. This splitter expects each "
                    "source group to represent one modulation class."
                )

            group_to_class[group_key] = modulation
            class_groups[modulation].add(group_key)

        split_groups = {
            name: set() for name in self.ratios
        }

        for modulation, group_ids in sorted(class_groups.items()):
            assignments = self._allocate_groups(
                list(group_ids), rng
            )

            for split_name, selected_groups in assignments.items():
                split_groups[split_name].update(selected_groups)

        result = {}

        for split_name in self.ratios:
            indices = np.array([
                index
                for index, label in enumerate(labels)
                if self._group_key(label) in split_groups[split_name]
            ], dtype=int)

            result[split_name] = {
                "windows": windows[indices].copy(),
                "labels": [
                    labels[index].copy() for index in indices
                ],
                "indices": indices,
            }

        self._validate_group_separation(result)

        return result

    @staticmethod
    def _validate_group_separation(splits):
        """Ensure source groups and signals do not cross splits."""

        group_sets = {}
        signal_sets = {}

        for name, data in splits.items():
            group_sets[name] = {
                DatasetSplitter._group_key(label)
                for label in data["labels"]
            }
            signal_sets[name] = {
                label["signal_id"] for label in data["labels"]
            }

        names = list(splits)

        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                first, second = names[i], names[j]

                if group_sets[first] & group_sets[second]:
                    raise RuntimeError(
                        f"Source-group leakage between {first} "
                        f"and {second}."
                    )

                if signal_sets[first] & signal_sets[second]:
                    raise RuntimeError(
                        f"Signal leakage between {first} "
                        f"and {second}."
                    )

    @staticmethod
    def get_split_summary(splits):
        """Return window, signal, source-group and class counts."""

        summary = {}

        for split_name, data in splits.items():
            labels = data["labels"]

            source_groups = {
                DatasetSplitter._group_key(label)
                for label in labels
            }

            summary[split_name] = {
                "num_windows": len(labels),
                "num_signals": len({
                    label["signal_id"] for label in labels
                }),
                "num_source_groups": len(source_groups),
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
            "strategy": "source_group_stratified_largest_remainder",
        }
