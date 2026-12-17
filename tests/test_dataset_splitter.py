
import numpy as np
import pytest

from rf_dataset_generator.dataset_preparation.dataset_splitter import (
    DatasetSplitter,
)


MODULATIONS = ["BPSK", "QPSK", "8PSK", "16QAM"]


def make_grouped_dataset():
    """Create signals where two signals belong to one source recording."""
    rng = np.random.default_rng(42)
    windows = []
    labels = []

    for modulation in MODULATIONS:
        for group_num in range(6):
            source_group_id = f"{modulation}_REC_{group_num}"

            for signal_num in range(2):
                signal_id = (
                    f"{modulation}_REC_{group_num}_SIG_{signal_num}"
                )

                for window_num in range(4):
                    windows.append(
                        rng.normal(size=128)
                        + 1j * rng.normal(size=128)
                    )

                    labels.append({
                        "signal_id": signal_id,
                        "source_group_id": source_group_id,
                        "modulation": modulation,
                        "window_id": window_num,
                    })

    return np.asarray(windows), labels


def make_legacy_dataset():
    """Create records without source_group_id."""
    rng = np.random.default_rng(42)
    windows = []
    labels = []

    for modulation in MODULATIONS:
        for signal_num in range(6):
            signal_id = f"{modulation}_SIG_{signal_num}"

            for window_num in range(2):
                windows.append(
                    rng.normal(size=128)
                    + 1j * rng.normal(size=128)
                )

                labels.append({
                    "signal_id": signal_id,
                    "modulation": modulation,
                    "window_id": window_num,
                })

    return np.asarray(windows), labels


def assert_no_overlap(splits, field):
    values = {
        name: {label[field] for label in data["labels"]}
        for name, data in splits.items()
    }

    assert not values["train"] & values["validation"]
    assert not values["train"] & values["test"]
    assert not values["validation"] & values["test"]


def assert_all_indices_assigned_once(splits, expected_count):
    indices = np.concatenate([
        data["indices"] for data in splits.values()
    ])

    assert len(indices) == expected_count
    assert len(np.unique(indices)) == expected_count
    assert set(indices) == set(range(expected_count))


def test_source_groups_never_cross_splits():
    windows, labels = make_grouped_dataset()

    splitter = DatasetSplitter(random_state=42)
    splits = splitter.split(windows, labels)

    assert_no_overlap(splits, "source_group_id")
    assert_no_overlap(splits, "signal_id")
    assert_all_indices_assigned_once(splits, len(windows))


def test_legacy_records_fall_back_to_signal_grouping():
    windows, labels = make_legacy_dataset()

    assert all("source_group_id" not in x for x in labels)

    splitter = DatasetSplitter(random_state=42)
    splits = splitter.split(windows, labels)

    assert_no_overlap(splits, "signal_id")
    assert_all_indices_assigned_once(splits, len(windows))


def test_splitting_is_reproducible():
    windows, labels = make_grouped_dataset()

    splitter1 = DatasetSplitter(random_state=42)
    splitter2 = DatasetSplitter(random_state=42)

    splits1 = splitter1.split(windows, labels)
    splits2 = splitter2.split(windows, labels)

    for name in ["train", "validation", "test"]:
        np.testing.assert_array_equal(
            splits1[name]["indices"],
            splits2[name]["indices"],
        )


def test_same_signal_cannot_belong_to_multiple_source_groups():
    windows = np.ones((3, 128), dtype=np.complex128)

    labels = [
        {
            "signal_id": "SIG_001",
            "source_group_id": "REC_001",
            "modulation": "BPSK",
        },
        {
            "signal_id": "SIG_001",
            "source_group_id": "REC_002",
            "modulation": "BPSK",
        },
        {
            "signal_id": "SIG_002",
            "source_group_id": "REC_001",
            "modulation": "BPSK",
        },
    ]

    splitter = DatasetSplitter()

    with pytest.raises(ValueError, match="multiple source groups"):
        splitter.split(windows, labels)


def test_source_group_cannot_contain_multiple_modulations():
    windows = np.ones((3, 128), dtype=np.complex128)

    labels = [
        {
            "signal_id": "SIG_001",
            "source_group_id": "REC_001",
            "modulation": "BPSK",
        },
        {
            "signal_id": "SIG_002",
            "source_group_id": "REC_001",
            "modulation": "QPSK",
        },
        {
            "signal_id": "SIG_003",
            "source_group_id": "REC_002",
            "modulation": "BPSK",
        },
    ]

    splitter = DatasetSplitter()

    with pytest.raises(ValueError, match="multiple modulation classes"):
        splitter.split(windows, labels)


def test_each_modulation_requires_at_least_three_independent_groups():
    windows = np.ones((2, 128), dtype=np.complex128)

    labels = [
        {
            "signal_id": "SIG_001",
            "source_group_id": "REC_001",
            "modulation": "BPSK",
        },
        {
            "signal_id": "SIG_002",
            "source_group_id": "REC_002",
            "modulation": "BPSK",
        },
    ]

    splitter = DatasetSplitter()

    with pytest.raises(ValueError, match="at least three"):
        splitter.split(windows, labels)
