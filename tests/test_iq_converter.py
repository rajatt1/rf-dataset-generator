import numpy as np
import pytest

from rf_dataset_generator.dataset_preparation import (
    ComplexToRealIQConverter,
)


@pytest.fixture
def converter():
    return ComplexToRealIQConverter()


def test_convert_shape_and_dtype(converter):
    windows = np.array(
        [
            [1+2j, 3+4j, 5+6j],
            [7+8j, 9+10j, 11+12j],
        ],
        dtype=np.complex64,
    )

    result = converter.convert(windows)

    assert result.shape == (2, 2, 3)
    assert result.dtype == np.float32


def test_iq_channels_are_correct(converter):
    windows = np.array(
        [[1+2j, 3+4j, 5+6j]],
        dtype=np.complex64,
    )

    result = converter.convert(windows)

    np.testing.assert_array_equal(
        result[0, 0], [1, 3, 5]
    )

    np.testing.assert_array_equal(
        result[0, 1], [2, 4, 6]
    )


def test_conversion_preserves_input(converter):
    windows = np.array(
        [[1+2j, 3+4j]],
        dtype=np.complex64,
    )

    original = windows.copy()
    converter.convert(windows)

    np.testing.assert_array_equal(windows, original)


def test_empty_windows_rejected(converter):
    with pytest.raises(ValueError):
        converter.convert(
            np.empty((0, 128), dtype=np.complex64)
        )


def test_real_input_rejected(converter):
    with pytest.raises(TypeError):
        converter.convert(
            np.ones((2, 128), dtype=np.float32)
        )


def test_invalid_dimensions_rejected(converter):
    with pytest.raises(ValueError):
        converter.convert(
            np.ones(128, dtype=np.complex64)
        )


def test_non_finite_values_rejected(converter):
    windows = np.array(
        [[1+2j, complex(float("nan"), 1)]],
        dtype=np.complex64,
    )

    with pytest.raises(ValueError):
        converter.convert(windows)
