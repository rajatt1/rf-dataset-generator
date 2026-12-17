
import numpy as np

from copy import deepcopy

from rf_dataset_generator.dataset_preparation.dataset_splitter import (
    DatasetSplitter,
)

from rf_dataset_generator.dataset_preparation.dataset_validator import (
    DatasetValidator,
)


MODULATIONS = ["BPSK", "QPSK", "8PSK", "16QAM"]


def make_grouped_dataset(include_source_group=True):
    """Generate valid complex windows and complete metadata labels."""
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

                    label = {
                        "experiment_id": "EXP_001",
                        "signal_id": signal_id,
                        "window_id": window_num,
                        "modulation": modulation,
                        "modulation_id": MODULATIONS.index(modulation),
                    }

                    if include_source_group:
                        label["source_group_id"] = source_group_id

                    labels.append(label)

    return np.asarray(windows), labels


def make_splits(include_source_group=True):
    windows, labels = make_grouped_dataset(include_source_group)

    splitter = DatasetSplitter(random_state=42)
    return splitter.split(windows, labels)


def make_validator():
    return DatasetValidator(
        expected_window_length=128,
        expected_classes=MODULATIONS,
        class_mapping={
            "BPSK": 0,
            "QPSK": 1,
            "8PSK": 2,
            "16QAM": 3,
        },
    )


def get_check(report, name):
    return next(
        check for check in report["checks"]
        if check["name"] == name
    )


def test_valid_dataset_passes_validation():
    splits = make_splits()

    report = make_validator().validate(splits)

    assert report["overall_status"] == "PASS"
    assert report["summary"]["errors"] == 0

    assert get_check(
        report, "signal_leakage"
    )["status"] == "PASS"

    assert get_check(
        report, "source_group_leakage"
    )["status"] == "PASS"


def test_signal_leakage_is_detected():
    splits = make_splits()

    leaked_label = deepcopy(splits["train"]["labels"][0])

    splits["validation"]["windows"] = np.concatenate([
        splits["validation"]["windows"],
        splits["train"]["windows"][:1],
    ])

    splits["validation"]["labels"].append(leaked_label)
    splits["validation"]["indices"] = np.append(
        splits["validation"]["indices"], 999999
    )

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"

    assert get_check(
        report, "signal_leakage"
    )["status"] == "ERROR"


def test_source_group_leakage_with_different_signal_ids():
    splits = make_splits()

    original = deepcopy(splits["train"]["labels"][0])

    leaked_label = deepcopy(original)
    leaked_label["signal_id"] = "ARTIFICIAL_LEAK_TEST_SIGNAL"
    leaked_label["window_id"] = 999

    splits["validation"]["windows"] = np.concatenate([
        splits["validation"]["windows"],
        splits["train"]["windows"][:1],
    ])

    splits["validation"]["labels"].append(leaked_label)
    splits["validation"]["indices"] = np.append(
        splits["validation"]["indices"], 999999
    )

    report = make_validator().validate(splits)

    # Different signal IDs mean signal-level leakage must not be detected.
    assert get_check(
        report, "signal_leakage"
    )["status"] == "PASS"

    # The shared source_group_id must still be detected.
    assert get_check(
        report, "source_group_leakage"
    )["status"] == "ERROR"

    assert report["overall_status"] == "ERROR"


def test_legacy_dataset_without_source_group_passes():
    splits = make_splits(include_source_group=False)

    report = make_validator().validate(splits)

    assert report["overall_status"] == "PASS"

    assert get_check(
        report, "signal_leakage"
    )["status"] == "PASS"

    assert get_check(
        report, "source_group_leakage"
    )["status"] == "PASS"


def test_invalid_window_dimensions_are_detected():
    splits = make_splits()

    for name in ("train", "validation", "test"):
        splits[name]["windows"] = splits[name]["windows"][:, :64]

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"

    for name in ("train", "validation", "test"):
        assert get_check(
            report, f"{name}_window_shape"
        )["status"] == "ERROR"


def test_missing_required_label_field_is_detected():
    splits = make_splits()

    del splits["train"]["labels"][0]["experiment_id"]

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"

    assert get_check(
        report, "train_labels"
    )["status"] == "ERROR"


def test_empty_source_group_id_is_rejected():
    splits = make_splits()

    splits["train"]["labels"][0]["source_group_id"] = ""

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(report, "train_labels")["status"] == "ERROR"


def test_non_string_source_group_id_is_rejected_without_crashing():
    splits = make_splits()

    splits["train"]["labels"][0]["source_group_id"] = [
        "INVALID", "GROUP"
    ]

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(report, "train_labels")["status"] == "ERROR"

    # Leakage validation should still complete safely.
    assert get_check(
        report, "source_group_leakage"
    )["status"] in ("PASS", "ERROR")



# ---------------------------------------------------------
# ML representation validation tests
# ---------------------------------------------------------

CLASS_MAPPING = {
    "BPSK": 0,
    "QPSK": 1,
    "8PSK": 2,
    "16QAM": 3,
}


def add_ml_representations(splits):
    """Generate correctly aligned ML arrays for every split."""

    for name in ("train", "validation", "test"):
        windows = splits[name]["windows"]
        labels = splits[name]["labels"]

        splits[name]["X_iq"] = np.stack(
            [windows.real, windows.imag],
            axis=1,
        ).astype(np.float32)

        splits[name]["y_modulation"] = np.asarray(
            [CLASS_MAPPING[label["modulation"]] for label in labels],
            dtype=np.int64,
        )

    return splits


def test_valid_ml_representation_passes_validation():
    splits = add_ml_representations(make_splits())

    report = make_validator().validate(splits)

    assert report["overall_status"] == "PASS"

    for name in ("train", "validation", "test"):
        assert get_check(
            report, f"{name}_ml_representation"
        )["status"] == "PASS"


def test_invalid_iq_shape_is_detected():
    splits = add_ml_representations(make_splits())

    splits["train"]["X_iq"] = splits["train"]["X_iq"][:, :, :64]

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "train_ml_representation"
    )["status"] == "ERROR"


def test_invalid_iq_dtype_is_detected():
    splits = add_ml_representations(make_splits())

    splits["train"]["X_iq"] = (
        splits["train"]["X_iq"].astype(np.float64)
    )

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "train_ml_representation"
    )["status"] == "ERROR"


def test_non_finite_iq_values_are_detected():
    splits = add_ml_representations(make_splits())

    splits["train"]["X_iq"][0, 0, 0] = np.nan

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "train_ml_representation"
    )["status"] == "ERROR"


def test_iq_channel_mismatch_is_detected():
    splits = add_ml_representations(make_splits())

    splits["train"]["X_iq"][0, 0, 0] += 10.0

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "train_ml_representation"
    )["status"] == "ERROR"


def test_invalid_target_shape_is_detected():
    splits = add_ml_representations(make_splits())

    splits["train"]["y_modulation"] = (
        splits["train"]["y_modulation"][:-1]
    )

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "train_ml_representation"
    )["status"] == "ERROR"


def test_invalid_target_dtype_is_detected():
    splits = add_ml_representations(make_splits())

    splits["train"]["y_modulation"] = (
        splits["train"]["y_modulation"].astype(np.int32)
    )

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "train_ml_representation"
    )["status"] == "ERROR"


def test_target_label_mismatch_is_detected():
    splits = add_ml_representations(make_splits())

    original_target = splits["train"]["y_modulation"][0]

    splits["train"]["y_modulation"][0] = (
        1 if original_target != 1 else 0
    )

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "train_ml_representation"
    )["status"] == "ERROR"


def test_missing_ml_array_in_one_split_is_detected():
    splits = add_ml_representations(make_splits())

    del splits["validation"]["X_iq"]

    report = make_validator().validate(splits)

    assert report["overall_status"] == "ERROR"
    assert get_check(
        report, "validation_ml_representation"
    )["status"] == "ERROR"
