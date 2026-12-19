
import numpy as np
import pytest

from rf_dataset_generator.signal_generation.iq_signal_generator import (
    IQSignalGenerator
)


def test_iq_generator_zero_insertion():
    generator = IQSignalGenerator(samples_per_symbol=4)

    symbols = np.array([
        1 + 1j,
        -1 + 1j,
        -1 - 1j,
        1 - 1j
    ])

    result = generator.generate(symbols)

    expected = np.array([
        1 + 1j, 0, 0, 0,
        -1 + 1j, 0, 0, 0,
        -1 - 1j, 0, 0, 0,
        1 - 1j, 0, 0, 0
    ], dtype=np.complex64)

    np.testing.assert_allclose(result, expected)


def test_iq_generator_output_length():
    generator = IQSignalGenerator(samples_per_symbol=4)

    symbols = np.array([1+1j, -1+1j, -1-1j])

    result = generator.generate(symbols)

    assert len(result) == len(symbols) * 4


def test_iq_generator_output_dtype():
    generator = IQSignalGenerator(samples_per_symbol=4)

    symbols = np.array([1+1j, -1-1j])

    result = generator.generate(symbols)

    assert result.dtype == np.complex64


def test_iq_generator_sps_one():
    generator = IQSignalGenerator(samples_per_symbol=1)

    symbols = np.array([1+1j, -1-1j])

    result = generator.generate(symbols)

    np.testing.assert_allclose(result, symbols)


def test_iq_generator_preserves_original_symbols():
    generator = IQSignalGenerator(samples_per_symbol=4)

    symbols = np.array([1+1j, -1-1j])
    original = symbols.copy()

    generator.generate(symbols)

    np.testing.assert_array_equal(symbols, original)


@pytest.mark.parametrize("sps", [0, -1, -4])
def test_invalid_samples_per_symbol(sps):
    with pytest.raises(ValueError):
        IQSignalGenerator(samples_per_symbol=sps)


@pytest.mark.parametrize("sps", [2.5, "4", None, True])
def test_invalid_samples_per_symbol_type(sps):
    with pytest.raises(TypeError):
        IQSignalGenerator(samples_per_symbol=sps)


def test_empty_symbols_rejected():
    generator = IQSignalGenerator()

    with pytest.raises(ValueError):
        generator.generate(np.array([], dtype=np.complex64))


def test_real_symbols_rejected():
    generator = IQSignalGenerator()

    with pytest.raises(TypeError):
        generator.generate(np.array([1.0, 2.0]))


def test_multidimensional_symbols_rejected():
    generator = IQSignalGenerator()

    symbols = np.array([[1+1j, 2+2j]])

    with pytest.raises(ValueError):
        generator.generate(symbols)


def test_nonfinite_symbols_rejected():
    generator = IQSignalGenerator()

    symbols = np.array([1+1j, np.nan+1j])

    with pytest.raises(ValueError):
        generator.generate(symbols)
