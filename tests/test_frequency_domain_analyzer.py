import numpy as np
import pytest

from rf_dataset_generator.signal_analysis.frequency_domain_analyzer import (
    FrequencyDomainAnalyzer,
)


def make_tone(normalized_frequency, sample_count=128):
    n = np.arange(sample_count)
    return np.exp(2j * np.pi * normalized_frequency * n)


def test_frequency_axis_without_sample_rate():
    signal = make_tone(0.125)

    result = FrequencyDomainAnalyzer.analyze(signal)

    assert len(result["frequency_axis_normalized"]) == 128
    assert result["frequency_axis_hz"] is None
    assert result["psd"] is None
    assert result["dominant_frequency_peaks_hz"] is None
    assert result["occupied_bandwidth_hz"] is None


def test_detects_dominant_frequency_in_normalized_units():
    signal = make_tone(0.125)

    result = FrequencyDomainAnalyzer.analyze(signal)

    assert result["dominant_frequency_peaks_normalized"][0] == pytest.approx(
        0.125
    )


def test_detects_dominant_frequency_in_hz():
    signal = make_tone(0.125)

    result = FrequencyDomainAnalyzer.analyze(
        signal,
        sample_rate=1000.0,
    )

    assert result["dominant_frequency_peaks_hz"][0] == pytest.approx(
        125.0
    )
    assert result["frequency_axis_hz"] is not None
    assert result["psd"] is not None


def test_power_spectrum_matches_average_signal_power():
    signal = make_tone(0.125)

    result = FrequencyDomainAnalyzer.analyze(signal)

    # Sum of the normalized power spectrum equals mean sample power.
    assert np.sum(result["power_spectrum"]) == pytest.approx(
        np.mean(np.abs(signal) ** 2)
    )


def test_psd_integrates_to_average_signal_power():
    signal = make_tone(0.125)
    sample_rate = 1000.0

    result = FrequencyDomainAnalyzer.analyze(
        signal,
        sample_rate=sample_rate,
    )

    frequency_spacing = sample_rate / len(signal)
    integrated_power = np.sum(result["psd"]) * frequency_spacing

    assert integrated_power == pytest.approx(
        np.mean(np.abs(signal) ** 2)
    )


def test_zero_signal():
    signal = np.zeros(32, dtype=np.complex128)

    result = FrequencyDomainAnalyzer.analyze(
        signal,
        sample_rate=1000.0,
    )

    assert result["total_spectral_power"] == 0.0
    assert result["occupied_bandwidth_normalized"] == 0.0
    assert result["occupied_bandwidth_hz"] == 0.0


def test_occupied_bandwidth_is_nonnegative():
    signal = make_tone(0.125)

    result = FrequencyDomainAnalyzer.analyze(signal)

    assert result["occupied_bandwidth_normalized"] >= 0.0


def test_requested_number_of_peaks_is_respected():
    n = np.arange(256)
    signal = (
        np.exp(2j * np.pi * 0.05 * n)
        + 0.5 * np.exp(2j * np.pi * 0.20 * n)
    )

    result = FrequencyDomainAnalyzer.analyze(signal, n_peaks=2)

    assert len(result["dominant_frequency_peaks_normalized"]) <= 2


def test_input_is_not_modified():
    signal = make_tone(0.125)
    original = signal.copy()

    FrequencyDomainAnalyzer.analyze(signal, sample_rate=1000.0)

    np.testing.assert_array_equal(signal, original)


@pytest.mark.parametrize(
    "signal",
    [
        np.array([], dtype=np.complex128),
        np.array([1.0, 2.0]),
        np.array([[1 + 1j, 2 + 2j]]),
        np.array([complex(1, float("inf"))]),
    ],
)
def test_invalid_signals_are_rejected(signal):
    with pytest.raises((TypeError, ValueError)):
        FrequencyDomainAnalyzer.analyze(signal)


@pytest.mark.parametrize("sample_rate", [0, -1, float("inf"), float("nan")])
def test_invalid_sample_rate_is_rejected(sample_rate):
    signal = make_tone(0.125)

    with pytest.raises((TypeError, ValueError)):
        FrequencyDomainAnalyzer.analyze(signal, sample_rate=sample_rate)


@pytest.mark.parametrize("n_peaks", [0, -1, 1.5, True])
def test_invalid_peak_count_is_rejected(n_peaks):
    signal = make_tone(0.125)

    with pytest.raises(ValueError):
        FrequencyDomainAnalyzer.analyze(signal, n_peaks=n_peaks)


@pytest.mark.parametrize(
    "fraction",
    [0.0, 1.0, -0.5, 1.5, float("nan"), True],
)
def test_invalid_occupied_bandwidth_fraction_is_rejected(fraction):
    signal = make_tone(0.125)

    with pytest.raises(ValueError):
        FrequencyDomainAnalyzer.analyze(
            signal,
            occupied_bandwidth_fraction=fraction,
        )
