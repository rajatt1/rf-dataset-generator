
import numpy as np
import pytest

from rf_dataset_generator.signal_generation.iq_signal_analyzer import (
    IQSignalAnalyzer
)

from rf_dataset_generator.pulse_shaping.pulse_shaping_analyzer import (
    PulseShapingAnalyzer
)


def test_iq_analyzer_known_signal():
    signal = np.array([
        1+1j,
        1-1j,
        -1+1j,
        -1-1j
    ], dtype=np.complex64)

    result = IQSignalAnalyzer().analyze(signal)

    assert result["sample_count"] == 4
    assert result["i_mean"] == pytest.approx(0)
    assert result["q_mean"] == pytest.approx(0)
    assert result["average_power"] == pytest.approx(2)
    assert result["rms_amplitude"] == pytest.approx(np.sqrt(2))
    assert result["peak_amplitude"] == pytest.approx(np.sqrt(2))
    assert result["papr_db"] == pytest.approx(0)


def test_iq_analyzer_zero_signal():
    signal = np.zeros(8, dtype=np.complex64)

    result = IQSignalAnalyzer().analyze(signal)

    assert result["average_power"] == 0
    assert result["rms_amplitude"] == 0
    assert result["peak_amplitude"] == 0
    assert result["papr_db"] == 0


def test_pulse_shaping_signal_analyzer():
    signal = np.array([
        1+1j,
        1-1j,
        -1+1j,
        -1-1j
    ], dtype=np.complex64)

    result = PulseShapingAnalyzer.analyze_signal(signal)

    assert result["sample_count"] == 4
    assert result["average_power"] == pytest.approx(2)
    assert result["rms_amplitude"] == pytest.approx(np.sqrt(2))
    assert result["papr_db"] == pytest.approx(0)


def test_filter_analyzer():
    coefficients = np.array([1, 2, 3, 2, 1], dtype=np.float32)

    result = PulseShapingAnalyzer.analyze_filter(
        coefficients,
        group_delay_samples=2
    )

    assert result["filter_length"] == 5
    assert result["filter_energy"] == pytest.approx(19)
    assert result["group_delay_samples"] == 2
    assert result["is_symmetric"] is True


def test_non_symmetric_filter():
    coefficients = np.array([1, 2, 3], dtype=np.float32)

    result = PulseShapingAnalyzer.analyze_filter(
        coefficients,
        group_delay_samples=1
    )

    assert result["is_symmetric"] is False


@pytest.mark.parametrize(
    "signal",
    [
        np.array([]),
        np.array([1.0, 2.0]),
        np.array([[1+1j, 2+2j]]),
        np.array([1+1j, np.nan+1j])
    ]
)
def test_iq_analyzer_invalid_inputs(signal):
    with pytest.raises((ValueError, TypeError)):
        IQSignalAnalyzer().analyze(signal)


@pytest.mark.parametrize(
    "signal",
    [
        [1+1j, 2+2j],
        np.array([]),
        np.array([1.0, 2.0]),
        np.array([[1+1j, 2+2j]]),
        np.array([1+1j, np.nan+1j])
    ]
)
def test_pulse_analyzer_invalid_inputs(signal):
    with pytest.raises((ValueError, TypeError)):
        PulseShapingAnalyzer.analyze_signal(signal)


def test_invalid_filter_coefficients():
    with pytest.raises(TypeError):
        PulseShapingAnalyzer.analyze_filter(
            [1, 2, 3],
            group_delay_samples=1
        )


def test_nonfinite_filter_coefficients():
    with pytest.raises(ValueError):
        PulseShapingAnalyzer.analyze_filter(
            np.array([1.0, np.nan, 1.0]),
            group_delay_samples=1
        )


def test_invalid_group_delay():
    coefficients = np.array([1, 2, 1], dtype=np.float32)

    with pytest.raises(ValueError):
        PulseShapingAnalyzer.analyze_filter(
            coefficients,
            group_delay_samples=-1
        )
