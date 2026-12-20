
import numpy as np
import pytest

from rf_dataset_generator.signal_sources import SourceManager
from rf_dataset_generator.modulation import ModulationManager
from rf_dataset_generator.signal_generation import IQSignalGenerator
from rf_dataset_generator.pulse_shaping.rrc_filter import RRCFilterDesigner
from rf_dataset_generator.pulse_shaping.pulse_shaping_engine import PulseShapingEngine


@pytest.mark.parametrize(
    "scheme",
    ["BPSK", "QPSK", "8PSK", "16QAM"],
)
def test_complete_modulation_iq_pulse_shaping_pipeline(scheme):

    num_bits = 120
    samples_per_symbol = 4

    # T02: Generate information bits.
    source = SourceManager.create("random_bit", seed=42)
    bits = source.generate(num_bits)

    # T04: Modulation.
    modulator = ModulationManager.create(scheme)
    symbols = modulator.modulate(bits)

    expected_symbols = num_bits // modulator.bits_per_symbol

    assert len(symbols) == expected_symbols
    assert symbols.dtype == np.complex64

    # T05: I/Q generation and upsampling.
    iq_generator = IQSignalGenerator(
        samples_per_symbol=samples_per_symbol
    )

    iq_samples = iq_generator.generate(symbols)

    expected_iq_samples = expected_symbols * samples_per_symbol

    assert len(iq_samples) == expected_iq_samples
    assert iq_samples.dtype == np.complex64

    # Verify zero insertion.
    np.testing.assert_allclose(
        iq_samples[::samples_per_symbol],
        symbols,
    )

    np.testing.assert_array_equal(
        iq_samples[1::samples_per_symbol],
        0,
    )

    # T06: RRC filter design.
    filter_designer = RRCFilterDesigner(
        roll_off=0.35,
        samples_per_symbol=samples_per_symbol,
        span=10,
    )

    coefficients = filter_designer.design()

    assert len(coefficients) == 41

    # T06: Pulse shaping.
    pulse_shaper = PulseShapingEngine(filter_designer)
    final_signal = pulse_shaper.shape(iq_samples)

    expected_final_samples = (
        expected_iq_samples + len(coefficients) - 1
    )

    assert len(final_signal) == expected_final_samples
    assert final_signal.dtype == np.complex64
    assert np.all(np.isfinite(final_signal))

    # Verify shared SPS and filter metadata.
    info = pulse_shaper.get_info()

    assert info["samples_per_symbol"] == samples_per_symbol
    assert info["num_taps"] == 41
    assert info["group_delay_samples"] == 20
