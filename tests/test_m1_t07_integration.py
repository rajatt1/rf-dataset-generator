import numpy as np
import pytest

from rf_dataset_generator.configuration.config_loader import ConfigLoader
from rf_dataset_generator.signal_sources.random_bit_source import RandomBitSource
from rf_dataset_generator.information_processing.information_processor import (
    InformationProcessor,
)
from rf_dataset_generator.modulation.modulation_manager import ModulationManager
from rf_dataset_generator.signal_generation.iq_signal_generator import IQSignalGenerator
from rf_dataset_generator.pulse_shaping.rrc_filter import RRCFilterDesigner
from rf_dataset_generator.pulse_shaping.pulse_shaping_engine import PulseShapingEngine
from rf_dataset_generator.signal_metadata import (
    GroundTruthGenerator,
    SignalMetadata,
    MetadataGenerator,
)


PROJECT_DIR = __import__("pathlib").Path(__file__).resolve().parents[1]
CONFIG_DIR = PROJECT_DIR / "configs" / "experiments"


@pytest.mark.parametrize(
    "config_name, expected_symbols, expected_samples, expected_class_id",
    [
        ("bpsk_initial.yaml", 120, 520, 0),
        ("qpsk_initial.yaml", 60, 280, 1),
        ("8psk_initial.yaml", 40, 200, 2),
        ("16qam_initial.yaml", 30, 160, 3),
    ],
)
def test_complete_m1_to_t07_pipeline(
    config_name,
    expected_symbols,
    expected_samples,
    expected_class_id,
):
    config = ConfigLoader.load_and_validate_from_yaml(
        CONFIG_DIR / config_name
    )

    scheme = config.modulation.scheme.upper()
    seed = config.experiment.random_seed

    source_data = RandomBitSource(seed=seed).generate(
        config.source.num_bits
    )

    processing_result = InformationProcessor().process(
        source_data,
        config,
    )

    symbols = ModulationManager.create(scheme).modulate(
        processing_result.bits
    )

    samples_per_symbol = config.signal.samples_per_symbol

    iq_samples = IQSignalGenerator(
        samples_per_symbol=samples_per_symbol
    ).generate(symbols)

    if config.pulse_shaping.enabled:
        designer = RRCFilterDesigner(
            roll_off=config.pulse_shaping.roll_off,
            samples_per_symbol=samples_per_symbol,
            span=config.pulse_shaping.span_symbols,
        )

        pulse_shaper = PulseShapingEngine(designer)
        final_signal = pulse_shaper.shape(iq_samples)

        pulse_info = {
            "enabled": True,
            **pulse_shaper.get_info(),
        }
    else:
        final_signal = iq_samples.copy()
        pulse_info = {"enabled": False}

    original_signal = final_signal.copy()

    ground_truth = GroundTruthGenerator().generate(
        modulation=scheme,
        signal_id=f"{config.experiment.experiment_id}_{scheme}_000001",
        experiment_id=config.experiment.experiment_id,
        source_type=config.source.source_type,
        number_of_input_bits=processing_result.metadata.original_bit_count,
        number_of_symbols=len(symbols),
    )

    signal_metadata = SignalMetadata().generate(
        iq_samples=final_signal,
        samples_per_symbol=samples_per_symbol,
        symbol_rate=config.signal.symbol_rate,
        pulse_shaping=pulse_info,
    )

    record = MetadataGenerator().generate(
        ground_truth=ground_truth,
        signal_metadata=signal_metadata,
        processing_metadata=processing_result.metadata,
        random_seed=seed,
        generation_history=[
            "T02: Information source generation",
            "T03: Information processing",
            "T04: Digital modulation",
            "T05: I/Q generation and upsampling",
            "T06: Pulse shaping",
            "T07: Ground truth and metadata generation",
        ],
    )

    assert len(symbols) == expected_symbols
    assert len(final_signal) == expected_samples

    assert record["ground_truth"]["modulation"] == scheme
    assert record["ground_truth"]["modulation_id"] == expected_class_id
    assert record["ground_truth"]["number_of_symbols"] == expected_symbols

    assert record["signal_metadata"]["sample_count"] == expected_samples
    assert record["signal_metadata"]["dtype"] == "complex64"

    assert record["processing_metadata"]["modulation_scheme"] == scheme
    assert record["generation"]["random_seed"] == seed

    assert record["signal_metadata"]["channel_conditions"]["awgn"] == "not_applied"
    assert record["signal_metadata"]["channel_conditions"]["measured_snr_db"] is None

    assert record["signal_metadata"]["waveform_metrics"]["average_power"] > 0

    np.testing.assert_array_equal(final_signal, original_signal)
