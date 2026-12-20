import numpy as np
import pytest

from rf_dataset_generator.signal_analysis.pulse_filter_analyzer import (
    PulseFilterAnalyzer,
)


def test_filter_basic_measurements():
    coefficients = np.array([1.0, 2.0, 2.0, 1.0])

    result = PulseFilterAnalyzer.analyze_filter(
        coefficients,
        group_delay_samples=1.5,
    )

    assert result["filter_length"] == 4
    assert result["filter_energy"] == pytest.approx(10.0)
    assert result["peak_coefficient_magnitude"] == pytest.approx(2.0)
    assert result["normalized_energy"] == pytest.approx(2.5)
    assert result["is_symmetric"] is True
    assert result["group_delay_samples"] == pytest.approx(1.5)


def test_filter_group_delay_can_be_unavailable():
    coefficients = np.array([1.0, 2.0, 1.0])

    result = PulseFilterAnalyzer.analyze_filter(coefficients)

    assert result["group_delay_samples"] is None


def test_asymmetric_filter_is_detected():
    coefficients = np.array([1.0, 2.0, 3.0])

    result = PulseFilterAnalyzer.analyze_filter(coefficients)

    assert result["is_symmetric"] is False


def test_complex_filter_coefficients():
    coefficients = np.array(
        [1 + 1j, 2 + 0j, 1 - 1j],
        dtype=np.complex128,
    )

    result = PulseFilterAnalyzer.analyze_filter(coefficients)

    assert result["filter_length"] == 3
    assert result["filter_energy"] == pytest.approx(8.0)
    assert result["peak_coefficient_magnitude"] == pytest.approx(2.0)


def test_zero_filter():
    coefficients = np.zeros(5)

    result = PulseFilterAnalyzer.analyze_filter(coefficients)

    assert result["filter_energy"] == 0.0
    assert result["peak_coefficient_magnitude"] == 0.0
    assert result["normalized_energy"] == 0.0
    assert result["is_symmetric"] is True


def test_empty_filter_rejected():
    with pytest.raises(ValueError):
        PulseFilterAnalyzer.analyze_filter(np.array([]))


def test_multidimensional_filter_rejected():
    with pytest.raises(ValueError):
        PulseFilterAnalyzer.analyze_filter(
            np.array([[1.0, 2.0], [2.0, 1.0]])
        )


def test_non_numeric_filter_rejected():
    with pytest.raises(TypeError):
        PulseFilterAnalyzer.analyze_filter(
            np.array(["a", "b"])
        )


def test_non_finite_filter_rejected():
    with pytest.raises(ValueError):
        PulseFilterAnalyzer.analyze_filter(
            np.array([1.0, float("inf")])
        )


@pytest.mark.parametrize(
    "delay",
    [-1, float("inf"), float("nan")],
)
def test_invalid_group_delay_rejected(delay):
    with pytest.raises(ValueError):
        PulseFilterAnalyzer.analyze_filter(
            np.array([1.0, 2.0, 1.0]),
            group_delay_samples=delay,
        )


def test_boolean_group_delay_rejected():
    with pytest.raises(TypeError):
        PulseFilterAnalyzer.analyze_filter(
            np.array([1.0, 2.0, 1.0]),
            group_delay_samples=True,
        )


def test_pulse_basic_measurements():
    signal = np.array(
        [1 + 0j, 2 + 0j, 1 + 0j],
        dtype=np.complex128,
    )

    result = PulseFilterAnalyzer.analyze_pulse(signal)

    assert result["sample_count"] == 3
    assert result["total_energy"] == pytest.approx(6.0)
    assert result["average_power"] == pytest.approx(2.0)
    assert result["rms_amplitude"] == pytest.approx(np.sqrt(2.0))
    assert result["peak_amplitude"] == pytest.approx(2.0)
    assert result["peak_sample_index"] == 1
    assert result["energy_centroid_samples"] == pytest.approx(1.0)


def test_pulse_energy_centroid():
    signal = np.array(
        [1 + 0j, 0 + 0j, 2 + 0j],
        dtype=np.complex128,
    )

    result = PulseFilterAnalyzer.analyze_pulse(signal)

    expected_centroid = (0 * 1 + 2 * 4) / 5

    assert result["energy_centroid_samples"] == pytest.approx(
        expected_centroid
    )


def test_zero_pulse():
    signal = np.zeros(5, dtype=np.complex128)

    result = PulseFilterAnalyzer.analyze_pulse(signal)

    assert result["total_energy"] == 0.0
    assert result["average_power"] == 0.0
    assert result["rms_amplitude"] == 0.0
    assert result["peak_amplitude"] == 0.0
    assert result["energy_centroid_samples"] is None


@pytest.mark.parametrize(
    "signal",
    [
        np.array([], dtype=np.complex128),
        np.array([1.0, 2.0]),
        np.array([[1 + 1j, 2 + 2j]]),
        np.array([complex(1, float("inf"))]),
    ],
)
def test_invalid_pulse_signals_rejected(signal):
    with pytest.raises((TypeError, ValueError)):
        PulseFilterAnalyzer.analyze_pulse(signal)


def test_filter_and_pulse_inputs_are_not_modified():
    coefficients = np.array([1.0, 2.0, 1.0])
    signal = np.array([1 + 1j, 2 + 2j], dtype=np.complex128)

    original_coefficients = coefficients.copy()
    original_signal = signal.copy()

    PulseFilterAnalyzer.analyze_filter(coefficients)
    PulseFilterAnalyzer.analyze_pulse(signal)

    np.testing.assert_array_equal(coefficients, original_coefficients)
    np.testing.assert_array_equal(signal, original_signal)
