import numpy as np
import pytest

from rf_dataset_generator.signal_analysis.signal_comparison_analyzer import (
    SignalComparisonAnalyzer,
)


def test_identical_signals():
    signal = np.array(
        [1 + 1j, 2 + 2j, -1 - 1j, -2 - 2j],
        dtype=np.complex128,
    )

    result = SignalComparisonAnalyzer.compare(signal, signal.copy())

    assert result["sample_count"] == 4
    assert result["original_average_power"] == pytest.approx(
        result["received_average_power"]
    )
    assert result["power_difference"] == pytest.approx(0.0)
    assert result["error_power"] == pytest.approx(0.0)
    assert result["relative_error_rms"] == pytest.approx(0.0)
    assert abs(result["correlation_coefficient"]) == pytest.approx(1.0)
    assert result["estimated_snr_db"] is None


def test_power_and_amplitude_comparison():
    original = np.array([1 + 0j, 1 + 0j])
    received = np.array([2 + 0j, 2 + 0j])

    result = SignalComparisonAnalyzer.compare(original, received)

    assert result["original_average_power"] == pytest.approx(1.0)
    assert result["received_average_power"] == pytest.approx(4.0)
    assert result["power_difference"] == pytest.approx(3.0)
    assert result["original_rms_amplitude"] == pytest.approx(1.0)
    assert result["received_rms_amplitude"] == pytest.approx(2.0)
    assert result["amplitude_difference"] == pytest.approx(1.0)


def test_error_power_for_known_difference():
    original = np.array([1 + 0j, 1 + 0j])
    received = np.array([1.1 + 0j, 0.9 + 0j])

    result = SignalComparisonAnalyzer.compare(original, received)

    assert result["error_power"] == pytest.approx(0.01)
    assert result["relative_error_rms"] == pytest.approx(0.1)


def test_snr_unavailable_without_explicit_assumption():
    original = np.array([1 + 0j, -1 + 0j])
    received = np.array([1.1 + 0j, -0.9 + 0j])

    result = SignalComparisonAnalyzer.compare(original, received)

    assert result["estimated_snr_db"] is None
    assert result["snr_status"] == "unavailable"
    assert result["additive_noise_only_assumption"] is False


def test_snr_estimation_with_additive_noise_assumption():
    original = np.array([1 + 0j, 1 + 0j])
    received = np.array([1.1 + 0j, 0.9 + 0j])

    result = SignalComparisonAnalyzer.compare(
        original,
        received,
        additive_noise_only=True,
    )

    # Signal power = 1, error power = 0.01.
    assert result["estimated_snr_db"] == pytest.approx(20.0)
    assert result["snr_status"] == (
        "estimated_under_additive_noise_assumption"
    )


def test_zero_error_gives_infinite_snr_under_assumption():
    original = np.array([1 + 0j, -1 + 0j])

    result = SignalComparisonAnalyzer.compare(
        original,
        original.copy(),
        additive_noise_only=True,
    )

    assert result["estimated_snr_db"] == float("inf")
    assert result["snr_status"] == "valid_no_measurable_error"


def test_zero_power_reference_makes_snr_unavailable():
    original = np.zeros(4, dtype=np.complex128)
    received = np.ones(4, dtype=np.complex128)

    result = SignalComparisonAnalyzer.compare(
        original,
        received,
        additive_noise_only=True,
    )

    assert result["estimated_snr_db"] is None
    assert result["snr_status"] == "unavailable_zero_power_reference"


def test_zero_variance_signal_has_unavailable_correlation():
    original = np.ones(4, dtype=np.complex128)
    received = np.ones(4, dtype=np.complex128) * 2

    result = SignalComparisonAnalyzer.compare(original, received)

    assert result["correlation_coefficient"] is None


def test_different_lengths_are_rejected():
    original = np.array([1 + 0j, 2 + 0j])
    received = np.array([1 + 0j])

    with pytest.raises(ValueError, match="same number"):
        SignalComparisonAnalyzer.compare(original, received)


def test_invalid_assumption_flag_is_rejected():
    signal = np.array([1 + 0j, 2 + 0j])

    with pytest.raises(TypeError):
        SignalComparisonAnalyzer.compare(
            signal,
            signal,
            additive_noise_only="yes",
        )


@pytest.mark.parametrize(
    "signal",
    [
        np.array([], dtype=np.complex128),
        np.array([1.0, 2.0]),
        np.array([[1 + 1j, 2 + 2j]]),
        np.array([complex(1, float("inf"))]),
    ],
)
def test_invalid_original_signal_is_rejected(signal):
    valid = np.array([1 + 1j, 2 + 2j])

    with pytest.raises((TypeError, ValueError)):
        SignalComparisonAnalyzer.compare(signal, valid)


@pytest.mark.parametrize(
    "signal",
    [
        np.array([], dtype=np.complex128),
        np.array([1.0, 2.0]),
        np.array([[1 + 1j, 2 + 2j]]),
        np.array([complex(1, float("inf"))]),
    ],
)
def test_invalid_received_signal_is_rejected(signal):
    valid = np.array([1 + 1j, 2 + 2j])

    with pytest.raises((TypeError, ValueError)):
        SignalComparisonAnalyzer.compare(valid, signal)


def test_inputs_are_not_modified():
    original = np.array([1 + 1j, 2 + 2j], dtype=np.complex128)
    received = np.array([1.1 + 1j, 1.9 + 2j], dtype=np.complex128)

    original_copy = original.copy()
    received_copy = received.copy()

    SignalComparisonAnalyzer.compare(original, received)

    np.testing.assert_array_equal(original, original_copy)
    np.testing.assert_array_equal(received, received_copy)
