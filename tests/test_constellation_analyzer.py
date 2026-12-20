import numpy as np
import pytest

from rf_dataset_generator.signal_analysis.constellation_analyzer import (
    ConstellationAnalyzer,
)


def test_qpsk_constellation_points_are_preserved():
    scale = 1 / np.sqrt(2)
    signal = np.array(
        [
            scale + 1j * scale,
            -scale + 1j * scale,
            -scale - 1j * scale,
            scale - 1j * scale,
        ],
        dtype=np.complex128,
    )

    result = ConstellationAnalyzer.analyze(
        signal,
        symbol_synchronized=True,
    )

    assert result["point_count"] == 4
    assert result["i_points"] == pytest.approx(signal.real)
    assert result["q_points"] == pytest.approx(signal.imag)
    assert result["analysis_status"] == "partial"


def test_constellation_centroid():
    signal = np.array(
        [1 + 1j, 3 + 1j, 1 + 3j, 3 + 3j],
        dtype=np.complex128,
    )

    result = ConstellationAnalyzer.analyze(signal)

    assert result["i_centroid"] == pytest.approx(2.0)
    assert result["q_centroid"] == pytest.approx(2.0)


def test_radial_statistics():
    signal = np.array([1 + 0j, 0 + 2j, -3 + 0j])

    result = ConstellationAnalyzer.analyze(signal)

    assert result["radial_minimum"] == pytest.approx(1.0)
    assert result["radial_maximum"] == pytest.approx(3.0)
    assert result["radial_mean"] == pytest.approx(2.0)


def test_unsynchronized_input_does_not_calculate_evm():
    signal = np.array([1 + 1j, -1 - 1j])
    reference = signal.copy()

    result = ConstellationAnalyzer.analyze(
        signal,
        symbol_synchronized=False,
        reference_symbols=reference,
    )

    assert result["evm_rms"] is None
    assert result["evm_percent"] is None
    assert result["evm_db"] is None
    assert result["analysis_status"] == "partial"
    assert len(result["warnings"]) == 2


def test_perfect_reference_has_zero_evm():
    reference = np.array(
        [1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j],
        dtype=np.complex128,
    )

    result = ConstellationAnalyzer.analyze(
        reference.copy(),
        symbol_synchronized=True,
        reference_symbols=reference,
    )

    assert result["evm_rms"] == pytest.approx(0.0)
    assert result["evm_percent"] == pytest.approx(0.0)
    assert result["evm_db"] == float("-inf")
    assert result["analysis_status"] == "complete"


def test_evm_for_known_error():
    reference = np.array([1 + 0j, 1 + 0j], dtype=np.complex128)
    received = np.array([1.1 + 0j, 0.9 + 0j], dtype=np.complex128)

    result = ConstellationAnalyzer.analyze(
        received,
        symbol_synchronized=True,
        reference_symbols=reference,
    )

    # RMS error = 0.1, reference RMS amplitude = 1.
    assert result["evm_rms"] == pytest.approx(0.1)
    assert result["evm_percent"] == pytest.approx(10.0)
    assert result["evm_db"] == pytest.approx(-20.0)


def test_evm_requires_matching_lengths():
    received = np.array([1 + 0j, 2 + 0j])
    reference = np.array([1 + 0j])

    with pytest.raises(ValueError, match="same number"):
        ConstellationAnalyzer.analyze(
            received,
            symbol_synchronized=True,
            reference_symbols=reference,
        )


def test_evm_rejects_zero_power_reference():
    received = np.array([1 + 0j, 2 + 0j])
    reference = np.zeros(2, dtype=np.complex128)

    with pytest.raises(ValueError, match="non-zero"):
        ConstellationAnalyzer.analyze(
            received,
            symbol_synchronized=True,
            reference_symbols=reference,
        )


def test_evm_rejects_invalid_reference():
    received = np.array([1 + 0j, 2 + 0j])
    reference = np.array([1.0, 2.0])

    with pytest.raises(TypeError):
        ConstellationAnalyzer.analyze(
            received,
            symbol_synchronized=True,
            reference_symbols=reference,
        )


def test_synchronized_input_without_reference_has_partial_status():
    signal = np.array([1 + 1j, -1 - 1j])

    result = ConstellationAnalyzer.analyze(
        signal,
        symbol_synchronized=True,
    )

    assert result["analysis_status"] == "partial"
    assert result["evm_rms"] is None
    assert result["reference_available"] is False


def test_invalid_synchronization_flag_is_rejected():
    signal = np.array([1 + 1j])

    with pytest.raises(TypeError):
        ConstellationAnalyzer.analyze(
            signal,
            symbol_synchronized="yes",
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
def test_invalid_received_signals_are_rejected(signal):
    with pytest.raises((TypeError, ValueError)):
        ConstellationAnalyzer.analyze(signal)


def test_input_arrays_are_not_modified():
    signal = np.array([1 + 1j, 2 + 2j], dtype=np.complex128)
    reference = np.array([1 + 1j, 2 + 2j], dtype=np.complex128)

    original_signal = signal.copy()
    original_reference = reference.copy()

    ConstellationAnalyzer.analyze(
        signal,
        symbol_synchronized=True,
        reference_symbols=reference,
    )

    np.testing.assert_array_equal(signal, original_signal)
    np.testing.assert_array_equal(reference, original_reference)
