import numpy as np
import pytest

from rf_dataset_generator.signal_analysis.signal_quality_analyzer import (
    SignalQualityAnalyzer,
)


def test_clean_signal_passes():
    signal = np.array(
        [1 + 1j, -1 + 1j, 1 - 1j, -1 - 1j],
        dtype=np.complex128,
    )

    result = SignalQualityAnalyzer.analyze(signal)

    assert result["quality_status"] == "pass"
    assert result["invalid_sample_count"] == 0
    assert result["is_zero_power"] is False
    assert result["warnings"] == []


def test_non_finite_samples_are_reported():
    signal = np.array(
        [1 + 1j, complex(float("nan"), 2), complex(3, float("inf"))],
        dtype=np.complex128,
    )

    result = SignalQualityAnalyzer.analyze(signal)

    assert result["sample_count"] == 3
    assert result["finite_sample_count"] == 1
    assert result["invalid_sample_count"] == 2
    assert result["invalid_sample_ratio"] == pytest.approx(2 / 3)
    assert result["quality_status"] == "warning"


def test_all_non_finite_samples_produce_error():
    signal = np.array(
        [complex(float("nan"), 1), complex(2, float("inf"))],
        dtype=np.complex128,
    )

    result = SignalQualityAnalyzer.analyze(signal)

    assert result["finite_sample_count"] == 0
    assert result["quality_status"] == "error"
    assert result["average_power"] is None
    assert result["i_mean"] is None


def test_zero_power_signal_is_reported():
    signal = np.zeros(8, dtype=np.complex128)

    result = SignalQualityAnalyzer.analyze(signal)

    assert result["is_zero_power"] is True
    assert result["average_power"] == 0.0
    assert result["quality_status"] == "warning"


def test_dc_offset_is_measured():
    signal = np.array(
        [2 + 3j, 2 + 3j, 2 + 3j],
        dtype=np.complex128,
    )

    result = SignalQualityAnalyzer.analyze(signal)

    assert result["i_mean"] == pytest.approx(2.0)
    assert result["q_mean"] == pytest.approx(3.0)
    assert result["dc_offset_magnitude"] == pytest.approx(
        np.sqrt(13.0)
    )


def test_clipping_is_unavailable_without_threshold():
    signal = np.array([1 + 1j, 2 + 2j], dtype=np.complex128)

    result = SignalQualityAnalyzer.analyze(signal)

    assert result["clipping_detected"] is None
    assert result["clipped_sample_count"] is None
    assert result["clipping_ratio"] is None


def test_clipping_is_detected_with_threshold():
    signal = np.array(
        [0.5 + 0j, 1.0 + 0j, 1.5 + 0j],
        dtype=np.complex128,
    )

    result = SignalQualityAnalyzer.analyze(
        signal,
        clipping_threshold=1.0,
    )

    assert result["clipping_detected"] is True
    assert result["clipped_sample_count"] == 2
    assert result["clipping_ratio"] == pytest.approx(2 / 3)
    assert result["quality_status"] == "warning"


def test_no_clipping_below_threshold():
    signal = np.array([0.2 + 0j, 0.5 + 0j], dtype=np.complex128)

    result = SignalQualityAnalyzer.analyze(
        signal,
        clipping_threshold=1.0,
    )

    assert result["clipping_detected"] is False
    assert result["clipped_sample_count"] == 0


def test_invalid_signal_shapes_and_types_are_rejected():
    with pytest.raises(ValueError):
        SignalQualityAnalyzer.analyze(np.array([]))

    with pytest.raises(ValueError):
        SignalQualityAnalyzer.analyze(
            np.array([[1 + 1j, 2 + 2j]])
        )

    with pytest.raises(TypeError):
        SignalQualityAnalyzer.analyze(np.array([1.0, 2.0]))


@pytest.mark.parametrize(
    "threshold",
    [0, -1, float("inf"), float("nan")],
)
def test_invalid_clipping_threshold_is_rejected(threshold):
    signal = np.array([1 + 1j], dtype=np.complex128)

    with pytest.raises(ValueError):
        SignalQualityAnalyzer.analyze(
            signal,
            clipping_threshold=threshold,
        )


def test_boolean_clipping_threshold_is_rejected():
    signal = np.array([1 + 1j], dtype=np.complex128)

    with pytest.raises(TypeError):
        SignalQualityAnalyzer.analyze(
            signal,
            clipping_threshold=True,
        )


def test_input_is_not_modified():
    signal = np.array(
        [1 + 1j, complex(float("nan"), 2)],
        dtype=np.complex128,
    )
    original = signal.copy()

    SignalQualityAnalyzer.analyze(signal)

    np.testing.assert_equal(signal, original)
