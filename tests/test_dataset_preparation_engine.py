import numpy as np
import pytest

from rf_dataset_generator.dataset_preparation.dataset_preparation_engine import (
    DatasetPreparationEngine,
)


MODULATIONS = ["BPSK", "QPSK", "8PSK", "16QAM"]


def create_engine():
    engine = DatasetPreparationEngine(
        window_length=128,
        stride=64,
        normalization_method="rms",
        random_state=42,
    )

    rng = np.random.default_rng(123)

    for modulation in MODULATIONS:
        for group_number in range(6):
            signal_id = f"{modulation}_SIGNAL_{group_number}"
            source_group_id = f"{modulation}_GROUP_{group_number}"

            signal = (
                rng.normal(size=256)
                + 1j * rng.normal(size=256)
            ).astype(np.complex64)

            engine.add_signal({
                "signal": signal,
                "modulation": modulation,
                "signal_id": signal_id,
                "experiment_id": "TEST_EXP",
                "metadata": {
                    "source_group_id": source_group_id,
                    "snr_db": 20.0,
                    "synthetic_test": True,
                },
            })

    return engine


def test_engine_initialization():
    engine = DatasetPreparationEngine()

    assert engine.iq_converter is not None
    assert engine.processed_windows is None
    assert engine.prepared_dataset is None


def test_signal_processing_produces_aligned_windows_and_labels():
    engine = create_engine()

    result = engine.process_signals()

    assert result["windows"].shape == (72, 128)
    assert np.iscomplexobj(result["windows"])
    assert len(result["labels"]) == 72

    for label in result["labels"]:
        assert label["experiment_id"] == "TEST_EXP"
        assert label["source_group_id"]
        assert label["snr_db"] == 20.0
        assert label["synthetic_test"] is True
        assert label["original_average_power"] > 0


def test_prepare_dataset_creates_ml_representations():
    engine = create_engine()
    engine.process_signals()

    dataset = engine.prepare_dataset()

    assert dataset["validation_report"]["overall_status"] == "PASS"

    for split_name in ("train", "validation", "test"):
        split = dataset[split_name]

        windows = split["windows"]
        X_iq = split["X_iq"]
        y = split["y_modulation"]
        labels = split["labels"]

        assert X_iq.shape == (len(windows), 2, 128)
        assert X_iq.dtype == np.float32

        assert y.shape == (len(windows),)
        assert y.dtype == np.int64

        assert len(labels) == len(windows)
        assert len(split["indices"]) == len(windows)

        np.testing.assert_allclose(X_iq[:, 0, :], windows.real)
        np.testing.assert_allclose(X_iq[:, 1, :], windows.imag)

        expected_targets = np.array([
            dataset["class_mapping"][label["modulation"]]
            for label in labels
        ], dtype=np.int64)

        np.testing.assert_array_equal(y, expected_targets)


def test_source_groups_never_cross_splits():
    engine = create_engine()
    engine.process_signals()
    dataset = engine.prepare_dataset()

    groups = {}

    for split_name in ("train", "validation", "test"):
        groups[split_name] = {
            label["source_group_id"]
            for label in dataset[split_name]["labels"]
        }

    assert groups["train"].isdisjoint(groups["validation"])
    assert groups["train"].isdisjoint(groups["test"])
    assert groups["validation"].isdisjoint(groups["test"])


def test_all_modulation_classes_appear_in_every_split():
    engine = create_engine()
    engine.process_signals()
    dataset = engine.prepare_dataset()

    for split_name in ("train", "validation", "test"):
        observed = {
            label["modulation"]
            for label in dataset[split_name]["labels"]
        }

        assert observed == set(MODULATIONS)


def test_validation_failure_does_not_create_prepared_dataset(monkeypatch):
    engine = create_engine()
    engine.process_signals()

    def fake_validation(splits):
        return {
            "overall_status": "ERROR",
            "checks": [],
            "summary": {
                "total_checks": 1,
                "passed": 0,
                "warnings": 0,
                "errors": 1,
            },
        }

    monkeypatch.setattr(engine.validator, "validate", fake_validation)

    with pytest.raises(ValueError, match="Dataset validation failed"):
        engine.prepare_dataset()

    assert engine.prepared_dataset is None
    assert engine.validation_report["overall_status"] == "ERROR"


def test_adding_signal_invalidates_previous_results():
    engine = create_engine()
    engine.process_signals()
    engine.prepare_dataset()

    new_signal = np.ones(256, dtype=np.complex64)

    engine.add_signal({
        "signal": new_signal,
        "modulation": "BPSK",
        "signal_id": "NEW_SIGNAL",
        "metadata": {
            "source_group_id": "NEW_GROUP",
        },
    })

    assert engine.processed_windows is None
    assert engine.processed_labels is None
    assert engine.prepared_dataset is None
    assert engine.validation_report is None


def test_prepare_dataset_requires_processing_first():
    engine = create_engine()

    with pytest.raises(ValueError, match="No processed signals"):
        engine.prepare_dataset()
