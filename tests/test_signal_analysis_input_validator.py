import numpy as np
import pytest

from rf_dataset_generator.signal_analysis import IQInputValidator


def test_valid_complex_signal():
    signal = np.array([1 + 1j, 2 + 2j], dtype=np.complex64)

    result = IQInputValidator.validate_signal(signal)

    np.testing.assert_array_equal(result, signal)
    assert result.dtype == np.complex64


def test_list_of_complex_samples_is_accepted():
    signal = [1 + 1j, 2 + 2j]

    result = IQInputValidator.validate_signal(signal)

    assert isinstance(result, np.ndarray)
    assert result.shape == (2,)


def test_signal_is_not_modified():
    signal = np.array([1 + 1j, 2 + 2j], dtype=np.complex64)
    original = signal.copy()

    IQInputValidator.validate_signal(signal)

    np.testing.assert_array_equal(signal, original)


def test_empty_signal_rejected():
    with pytest.raises(ValueError, match="empty"):
        IQInputValidator.validate_signal(
            np.array([], dtype=np.complex64)
        )


def test_real_signal_rejected():
    with pytest.raises(TypeError, match="complex"):
        IQInputValidator.validate_signal(
            np.array([1.0, 2.0])
        )


def test_multidimensional_signal_rejected():
    with pytest.raises(ValueError, match="one-dimensional"):
        IQInputValidator.validate_signal(
            np.array([[1 + 1j, 2 + 2j]])
        )


def test_nonfinite_signal_rejected():
    signal = np.array([1 + 1j, np.nan + 1j])

    with pytest.raises(ValueError, match="finite"):
        IQInputValidator.validate_signal(signal)


def test_infinite_signal_rejected():
    signal = np.array([1 + 1j, 2 + np.inf * 1j])

    with pytest.raises(ValueError, match="finite"):
        IQInputValidator.validate_signal(signal)


def test_custom_signal_name_in_error():
    with pytest.raises(ValueError, match="received_signal"):
        IQInputValidator.validate_signal(
            np.array([], dtype=np.complex64),
            name="received_signal"
        )


def test_sample_rate_positive_integer():
    result = IQInputValidator.validate_sample_rate(4_000_000)

    assert result == 4_000_000.0


def test_sample_rate_positive_float():
    result = IQInputValidator.validate_sample_rate(2.5e6)

    assert result == 2_500_000.0


def test_missing_sample_rate_is_allowed():
    assert IQInputValidator.validate_sample_rate(None) is None


@pytest.mark.parametrize("sample_rate", [0, -1, -1000])
def test_invalid_sample_rate_rejected(sample_rate):
    with pytest.raises(ValueError, match="positive and finite"):
        IQInputValidator.validate_sample_rate(sample_rate)


@pytest.mark.parametrize("sample_rate", [float("nan"), float("inf")])
def test_nonfinite_sample_rate_rejected(sample_rate):
    with pytest.raises(ValueError, match="positive and finite"):
        IQInputValidator.validate_sample_rate(sample_rate)


@pytest.mark.parametrize("sample_rate", ["4000000", True, False])
def test_invalid_sample_rate_type_rejected(sample_rate):
    with pytest.raises(TypeError, match="numeric"):
        IQInputValidator.validate_sample_rate(sample_rate)
