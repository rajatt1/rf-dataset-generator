import numpy as np
import pytest

from rf_dataset_generator.signal_analysis.time_domain_analyzer import (
    TimeDomainAnalyzer,
)


def test_known_constant_power_signal():
    signal = np.array([
        1 + 1j,
        1 - 1j,
        -1 + 1j,
        -1 - 1j,
    ], dtype=np.complex128)

    result = TimeDomainAnalyzer.analyze(signal)

    assert result["sample_count"] == 4
    assert result["average_power"] == pytest.approx(2.0)
    assert result["peak_power"] == pytest.approx(2.0)
    assert result["rms_amplitude"] == pytest.approx(np.sqrt(2.0))
    assert result["peak_amplitude"] == pytest.approx(np.sqrt(2.0))
    assert result["papr_db"] == pytest.approx(0.0)


def test_variable_power_signal():
    signal = np.array([1 + 0j, 2 + 0j], dtype=np.complex128)

    result = TimeDomainAnalyzer.analyze(signal)

    assert result["average_power"] == pytest.approx(2.5)
    assert result["peak_power"] == pytest.approx(4.0)
    assert result["rms_amplitude"] == pytest.approx(np.sqrt(2.5))
    assert result["peak_amplitude"] == pytest.approx(2.0)
    assert result["papr_db"] == pytest.approx(
        10.0 * np.log10(4.0 / 2.5)
    )


def test_i_and_q_means():
    signal = np.array([1 + 2j, 3 + 4j], dtype=np.complex128)

    result = TimeDomainAnalyzer.analyze(signal)

    assert result["i_mean"] == pytest.approx(2.0)
    assert result["q_mean"] == pytest.approx(3.0)


def test_zero_signal():
    signal = np.zeros(8, dtype=np.complex128)

    result = TimeDomainAnalyzer.analyze(signal)

    assert result["average_power"] == 0.0
    assert result["peak_power"] == 0.0
    assert result["rms_amplitude"] == 0.0
    assert result["peak_amplitude"] == 0.0
    assert result["papr_db"] == 0.0


def test_input_is_not_modified():
    signal = np.array([1 + 2j, 3 + 4j], dtype=np.complex128)
    original = signal.copy()

    TimeDomainAnalyzer.analyze(signal)

    np.testing.assert_array_equal(signal, original)


@pytest.mark.parametrize(
    "signal",
    [
        np.array([], dtype=np.complex128),
        np.array([1.0, 2.0]),
        np.array([[1 + 1j, 2 + 2j]]),
        np.array([1 + np.nan * 1j]),
        np.array([complex(1, float("inf"))]),
    ],
)
def test_invalid_signals_are_rejected(signal):
    with pytest.raises((TypeError, ValueError)):
        TimeDomainAnalyzer.analyze(signal)


def test_result_contains_compatible_metric_names():
    signal = np.array([1 + 1j, 2 + 2j], dtype=np.complex128)

    result = TimeDomainAnalyzer.analyze(signal)

    expected_keys = {
        "sample_count",
        "i_mean",
        "q_mean",
        "average_power",
        "peak_power",
        "rms_amplitude",
        "peak_amplitude",
        "papr_db",
    }

    assert set(result.keys()) == expected_keys
