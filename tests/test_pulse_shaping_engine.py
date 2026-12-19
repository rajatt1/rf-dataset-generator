
import numpy as np
import pytest

from rf_dataset_generator.pulse_shaping.rrc_filter import RRCFilterDesigner
from rf_dataset_generator.pulse_shaping.pulse_shaping_engine import PulseShapingEngine


@pytest.fixture
def engine():
    designer = RRCFilterDesigner(
        roll_off=0.35,
        samples_per_symbol=4,
        span=10
    )
    return PulseShapingEngine(designer)


def test_engine_initialization():
    designer = RRCFilterDesigner()
    engine = PulseShapingEngine(designer)

    assert engine.filter_designer is designer
    assert len(engine.coefficients) == 41


def test_invalid_filter_designer():
    with pytest.raises(TypeError):
        PulseShapingEngine("invalid")


def test_full_convolution_output(engine):
    iq_samples = np.array(
        [1+1j, 0, 0, 0, -1+1j],
        dtype=np.complex64
    )

    actual = engine.shape(iq_samples)

    expected = np.convolve(
        iq_samples,
        engine.coefficients,
        mode="full"
    ).astype(np.complex64)

    np.testing.assert_allclose(actual, expected)


def test_output_length(engine):
    iq_samples = np.array([1+1j, 0, 0, 0], dtype=np.complex64)

    output = engine.shape(iq_samples)

    expected_length = len(iq_samples) + len(engine.coefficients) - 1

    assert len(output) == expected_length


def test_output_dtype(engine):
    iq_samples = np.array([1+1j, 0, 0, 0], dtype=np.complex64)

    output = engine.shape(iq_samples)

    assert output.dtype == np.complex64


def test_output_is_finite(engine):
    iq_samples = np.array([1+1j, 0, -1-1j], dtype=np.complex64)

    output = engine.shape(iq_samples)

    assert np.all(np.isfinite(output))


def test_real_and_imaginary_components_preserved(engine):
    iq_samples = np.array(
        [1+2j, 0, -1+3j],
        dtype=np.complex64
    )

    output = engine.shape(iq_samples)

    assert np.any(np.abs(output.real) > 0)
    assert np.any(np.abs(output.imag) > 0)


def test_zero_input_produces_zero_output(engine):
    iq_samples = np.zeros(8, dtype=np.complex64)

    output = engine.shape(iq_samples)

    np.testing.assert_allclose(output, 0.0)


def test_input_is_not_modified(engine):
    iq_samples = np.array(
        [1+1j, 0, -1-1j],
        dtype=np.complex64
    )
    original = iq_samples.copy()

    engine.shape(iq_samples)

    np.testing.assert_array_equal(iq_samples, original)


def test_group_delay_metadata(engine):
    info = engine.get_info()

    assert info["group_delay_samples"] == 20
    assert info["num_taps"] == 41


def test_get_info(engine):
    info = engine.get_info()

    assert info["filter_type"] == "Root Raised Cosine"
    assert info["roll_off"] == 0.35
    assert info["samples_per_symbol"] == 4
    assert info["filter_span"] == 10
    assert info["num_taps"] == 41


def test_non_numpy_input_rejected(engine):
    with pytest.raises(TypeError):
        engine.shape([1+1j, 0j])


def test_real_input_rejected(engine):
    with pytest.raises(TypeError):
        engine.shape(np.array([1.0, 2.0]))


def test_empty_input_rejected(engine):
    with pytest.raises(ValueError):
        engine.shape(np.array([], dtype=np.complex64))


def test_multidimensional_input_rejected(engine):
    iq_samples = np.array([[1+1j, 2+2j]])

    with pytest.raises(ValueError):
        engine.shape(iq_samples)


def test_nonfinite_input_rejected(engine):
    iq_samples = np.array(
        [1+1j, np.nan+1j],
        dtype=np.complex64
    )

    with pytest.raises(ValueError):
        engine.shape(iq_samples)
