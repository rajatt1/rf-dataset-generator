
import numpy as np

from rf_dataset_generator.signal_sources.random_bit_source import (
    RandomBitSource
)

from rf_dataset_generator.modulation.modulation_manager import (
    ModulationManager
)

from rf_dataset_generator.signal_generation.iq_signal_generator import (
    IQSignalGenerator
)

from rf_dataset_generator.pulse_shaping.rrc_filter import (
    RRCFilterDesigner
)

from rf_dataset_generator.pulse_shaping.pulse_shaping_engine import (
    PulseShapingEngine
)


def test_complete_qpsk_signal_generation_pipeline():

    # -------------------------------------------------
    # Configuration
    # -------------------------------------------------

    seed = 42
    num_bits = 128
    samples_per_symbol = 4

    # -------------------------------------------------
    # Step 1: Generate information bits
    # -------------------------------------------------

    source = RandomBitSource(seed=seed)
    bits = source.generate(num_bits)

    assert bits.shape == (128,)
    assert bits.dtype == np.uint8
    assert np.all((bits == 0) | (bits == 1))

    # -------------------------------------------------
    # Step 2: Digital modulation
    # -------------------------------------------------

    modulator = ModulationManager.create("QPSK")
    symbols = modulator.modulate(bits)

    assert len(symbols) == 64
    assert np.iscomplexobj(symbols)
    assert np.all(np.isfinite(symbols))

    # -------------------------------------------------
    # Step 3: I/Q generation and upsampling
    # -------------------------------------------------

    iq_generator = IQSignalGenerator(
        samples_per_symbol=samples_per_symbol
    )

    iq_samples = iq_generator.generate(symbols)

    assert len(iq_samples) == 256
    assert iq_samples.dtype == np.complex64

    # -------------------------------------------------
    # Step 4: RRC filter design
    # -------------------------------------------------

    filter_designer = RRCFilterDesigner(
        roll_off=0.35,
        samples_per_symbol=samples_per_symbol,
        span=10
    )

    coefficients = filter_designer.design()

    assert len(coefficients) == 41
    assert np.all(np.isfinite(coefficients))

    # -------------------------------------------------
    # Step 5: Pulse shaping
    # -------------------------------------------------

    pulse_shaper = PulseShapingEngine(filter_designer)

    final_signal = pulse_shaper.shape(iq_samples)

    # -------------------------------------------------
    # Step 6: Final signal verification
    # -------------------------------------------------

    assert len(final_signal) == 296
    assert final_signal.dtype == np.complex64
    assert np.iscomplexobj(final_signal)
    assert np.all(np.isfinite(final_signal))

    # -------------------------------------------------
    # Step 7: Metadata verification
    # -------------------------------------------------

    info = pulse_shaper.get_info()

    assert info["filter_type"] == "Root Raised Cosine"
    assert info["samples_per_symbol"] == samples_per_symbol
    assert info["group_delay_samples"] == 20
    assert info["num_taps"] == 41


def test_random_source_reproducibility():

    source_1 = RandomBitSource(seed=42)
    source_2 = RandomBitSource(seed=42)

    bits_1 = source_1.generate(128)
    bits_2 = source_2.generate(128)

    np.testing.assert_array_equal(bits_1, bits_2)


def test_complete_pipeline_reproducibility():

    def generate_signal():

        bits = RandomBitSource(seed=42).generate(128)

        symbols = ModulationManager.create("QPSK").modulate(bits)

        iq_samples = IQSignalGenerator(
            samples_per_symbol=4
        ).generate(symbols)

        designer = RRCFilterDesigner(
            roll_off=0.35,
            samples_per_symbol=4,
            span=10
        )

        return PulseShapingEngine(designer).shape(iq_samples)

    signal_1 = generate_signal()
    signal_2 = generate_signal()

    np.testing.assert_array_equal(signal_1, signal_2)


def test_modulation_manager_case_insensitive():

    upper = ModulationManager.create("QPSK")
    lower = ModulationManager.create("qpsk")

    assert type(upper) is type(lower)
