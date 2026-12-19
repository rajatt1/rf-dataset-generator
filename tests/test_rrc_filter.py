
import numpy as np
import pytest

from rf_dataset_generator.pulse_shaping.rrc_filter import RRCFilterDesigner


def test_default_filter_configuration():
    designer = RRCFilterDesigner()

    assert designer.roll_off == 0.35
    assert designer.samples_per_symbol == 4
    assert designer.span == 10
    assert designer.num_taps == 41
    assert designer.group_delay_samples == 20


def test_filter_coefficient_count():
    designer = RRCFilterDesigner(
        roll_off=0.35,
        samples_per_symbol=4,
        span=10
    )

    coefficients = designer.design()

    assert len(coefficients) == 41


def test_filter_output_dtype():
    designer = RRCFilterDesigner()
    coefficients = designer.design()

    assert coefficients.dtype == np.float32


def test_filter_coefficients_are_finite():
    designer = RRCFilterDesigner()
    coefficients = designer.design()

    assert np.all(np.isfinite(coefficients))


def test_filter_has_unit_energy():
    designer = RRCFilterDesigner()
    coefficients = designer.design()

    energy = np.sum(coefficients.astype(np.float64) ** 2)

    assert energy == pytest.approx(1.0, abs=1e-6)


def test_filter_is_symmetric():
    designer = RRCFilterDesigner()
    coefficients = designer.design()

    np.testing.assert_allclose(
        coefficients,
        coefficients[::-1],
        rtol=1e-6,
        atol=1e-7
    )


def test_group_delay():
    designer = RRCFilterDesigner(
        samples_per_symbol=4,
        span=10
    )

    assert designer.group_delay_samples == 20


def test_beta_zero_sinc_special_case():
    designer = RRCFilterDesigner(
        roll_off=0,
        samples_per_symbol=4,
        span=10
    )

    t = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])

    actual = designer._calculate_impulse_response(t)
    expected = np.sinc(t)

    np.testing.assert_allclose(actual, expected)


def test_zero_time_special_case():
    designer = RRCFilterDesigner(roll_off=0.35)

    actual = designer._calculate_impulse_response(
        np.array([0.0])
    )

    beta = 0.35

    expected = np.array([
        1 - beta + (4 * beta / np.pi)
    ])

    np.testing.assert_allclose(actual, expected)


def test_singularity_special_case():
    beta = 0.5

    designer = RRCFilterDesigner(
        roll_off=beta,
        samples_per_symbol=4,
        span=2
    )

    singular_time = 1 / (4 * beta)

    actual = designer._calculate_impulse_response(
        np.array([-singular_time, singular_time])
    )

    expected_value = (
        beta / np.sqrt(2)
        * (
            (1 + 2 / np.pi) * np.sin(np.pi / (4 * beta))
            +
            (1 - 2 / np.pi) * np.cos(np.pi / (4 * beta))
        )
    )

    expected = np.array([expected_value, expected_value])

    np.testing.assert_allclose(actual, expected)


def test_get_info():
    designer = RRCFilterDesigner()
    info = designer.get_info()

    assert info["filter_type"] == "Root Raised Cosine"
    assert info["roll_off"] == 0.35
    assert info["samples_per_symbol"] == 4
    assert info["span"] == 10
    assert info["num_taps"] == 41
    assert info["group_delay_samples"] == 20


@pytest.mark.parametrize(
    "beta",
    [-0.1, 1.1, np.inf, np.nan]
)
def test_invalid_roll_off(beta):
    with pytest.raises(ValueError):
        RRCFilterDesigner(roll_off=beta)


@pytest.mark.parametrize(
    "sps",
    [0, -1, 2.5, True]
)
def test_invalid_samples_per_symbol(sps):
    with pytest.raises((ValueError, TypeError)):
        RRCFilterDesigner(samples_per_symbol=sps)


@pytest.mark.parametrize(
    "span",
    [0, -1, 2.5, True]
)
def test_invalid_span(span):
    with pytest.raises((ValueError, TypeError)):
        RRCFilterDesigner(span=span)


def test_odd_span_sps_product_rejected():
    with pytest.raises(ValueError):
        RRCFilterDesigner(
            samples_per_symbol=3,
            span=3
        )
