import numpy as np
import pytest

from rf_dataset_generator.signal_metadata import (
    GroundTruthGenerator,
    SignalMetadata,
    MetadataGenerator,
)
from rf_dataset_generator.information_processing.information_processor import (
    ProcessingMetadata,
)


def create_iq_signal():
    return np.array(
        [1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j],
        dtype=np.complex64,
    )


def create_ground_truth():
    return GroundTruthGenerator().generate(
        modulation="QPSK",
        signal_id="TEST_QPSK_001",
        experiment_id="TEST_EXP",
        source_type="random_bit",
        number_of_input_bits=120,
        number_of_symbols=60,
    )


def create_signal_metadata():
    return SignalMetadata().generate(
        iq_samples=create_iq_signal(),
        samples_per_symbol=4,
        pulse_shaping={"enabled": True, "filter_type": "RRC"},
    )


def test_ground_truth_generation():
    generator = GroundTruthGenerator()

    result = generator.generate(
        modulation="QPSK",
        signal_id="TEST_001",
        experiment_id="TEST_EXP",
        source_type="random_bit",
        number_of_input_bits=120,
        number_of_symbols=60,
    )

    assert result["modulation"] == "QPSK"
    assert result["modulation_id"] == 1
    assert result["number_of_input_bits"] == 120
    assert result["number_of_symbols"] == 60


@pytest.mark.parametrize(
    "modulation, expected_id, expected_symbols",
    [
        ("BPSK", 0, 120),
        ("QPSK", 1, 60),
        ("8PSK", 2, 40),
        ("16QAM", 3, 30),
    ],
)
def test_all_supported_modulations(
    modulation, expected_id, expected_symbols
):
    result = GroundTruthGenerator().generate(
        modulation=modulation,
        signal_id="TEST_001",
        experiment_id="TEST_EXP",
        source_type="random_bit",
        number_of_input_bits=120,
        number_of_symbols=expected_symbols,
    )

    assert result["modulation_id"] == expected_id
    assert result["number_of_symbols"] == expected_symbols


def test_unsupported_modulation_rejected():
    with pytest.raises(ValueError, match="Unsupported modulation"):
        GroundTruthGenerator().generate(
            modulation="UNKNOWN",
            signal_id="TEST_001",
            experiment_id="TEST_EXP",
            source_type="random_bit",
            number_of_input_bits=120,
            number_of_symbols=60,
        )


def test_invalid_ground_truth_identifier_rejected():
    with pytest.raises(ValueError, match="signal_id"):
        GroundTruthGenerator().generate(
            modulation="QPSK",
            signal_id=" ",
            experiment_id="TEST_EXP",
            source_type="random_bit",
            number_of_input_bits=120,
            number_of_symbols=60,
        )


def test_invalid_modulation_mapping_rejected():
    with pytest.raises(ValueError, match="unique"):
        GroundTruthGenerator(
            {"BPSK": 0, "QPSK": 0}
        )


def test_signal_metadata_measures_actual_waveform():
    signal = create_iq_signal()

    result = SignalMetadata().generate(
        iq_samples=signal,
        samples_per_symbol=4,
        pulse_shaping={"enabled": True, "filter_type": "RRC"},
    )

    assert result["sample_count"] == 4
    assert result["dtype"] == "complex64"
    assert result["waveform_metrics"]["sample_count"] == 4
    assert result["waveform_metrics"]["average_power"] == pytest.approx(2.0)
    assert result["waveform_metrics"]["rms_amplitude"] == pytest.approx(
        np.sqrt(2.0)
    )


def test_signal_metadata_does_not_modify_waveform():
    signal = create_iq_signal()
    original = signal.copy()

    SignalMetadata().generate(
        iq_samples=signal,
        samples_per_symbol=4,
    )

    np.testing.assert_array_equal(signal, original)


def test_sample_rate_calculation():
    result = SignalMetadata().generate(
        iq_samples=create_iq_signal(),
        samples_per_symbol=4,
        symbol_rate=1_000_000,
    )

    assert result["sample_rate"] == 4_000_000


def test_unknown_sample_rate_remains_none():
    result = SignalMetadata().generate(
        iq_samples=create_iq_signal(),
        samples_per_symbol=4,
    )

    assert result["symbol_rate"] is None
    assert result["sample_rate"] is None


def test_clean_signal_has_no_snr_measurement():
    result = SignalMetadata().generate(
        iq_samples=create_iq_signal(),
        samples_per_symbol=4,
    )

    conditions = result["channel_conditions"]

    assert conditions["awgn"] == "not_applied"
    assert conditions["target_snr_db"] is None
    assert conditions["measured_snr_db"] is None


def test_snr_rejected_when_awgn_not_applied():
    with pytest.raises(ValueError, match="SNR values"):
        SignalMetadata().generate(
            iq_samples=create_iq_signal(),
            samples_per_symbol=4,
            channel_conditions={
                "awgn": "not_applied",
                "target_snr_db": 10.0,
            },
        )


def test_invalid_channel_status_rejected():
    with pytest.raises(ValueError, match="Invalid status"):
        SignalMetadata().generate(
            iq_samples=create_iq_signal(),
            samples_per_symbol=4,
            channel_conditions={"awgn": "disabled"},
        )


def test_real_valued_signal_rejected():
    with pytest.raises(TypeError, match="complex-valued"):
        SignalMetadata().generate(
            iq_samples=np.array([1.0, 2.0]),
            samples_per_symbol=4,
        )


def test_empty_signal_rejected():
    with pytest.raises(ValueError, match="empty"):
        SignalMetadata().generate(
            iq_samples=np.array([], dtype=np.complex64),
            samples_per_symbol=4,
        )


def test_multidimensional_signal_rejected():
    with pytest.raises(ValueError, match="one-dimensional"):
        SignalMetadata().generate(
            iq_samples=np.ones((2, 2), dtype=np.complex64),
            samples_per_symbol=4,
        )


def test_non_finite_signal_rejected():
    signal = np.array([1 + 1j, np.nan + 1j], dtype=np.complex64)

    with pytest.raises(ValueError, match="finite"):
        SignalMetadata().generate(
            iq_samples=signal,
            samples_per_symbol=4,
        )


def test_invalid_samples_per_symbol_rejected():
    with pytest.raises(ValueError, match="positive integer"):
        SignalMetadata().generate(
            iq_samples=create_iq_signal(),
            samples_per_symbol=0,
        )


def test_metadata_generator_combines_records():
    record = MetadataGenerator().generate(
        ground_truth=create_ground_truth(),
        signal_metadata=create_signal_metadata(),
        random_seed=42,
        generation_history=["T02", "T03", "T04", "T05", "T06", "T07"],
    )

    assert record["schema_version"] == "1.0"
    assert record["signal_id"] == "TEST_QPSK_001"
    assert record["experiment_id"] == "TEST_EXP"
    assert record["ground_truth"]["modulation"] == "QPSK"
    assert record["signal_metadata"]["sample_count"] == 4
    assert record["generation"]["random_seed"] == 42
    assert len(record["generation"]["history"]) == 6


def test_processing_dataclass_is_preserved():
    processing = ProcessingMetadata(
        source_type="random_bit",
        original_input_length=120,
        original_input_dtype="uint8",
        encoding="binary",
        bit_order="msb_first",
        padding_policy="error",
        modulation_scheme="QPSK",
        bits_per_symbol=2,
        original_bit_count=120,
        padding_bits=0,
        final_bit_count=120,
    )

    record = MetadataGenerator().generate(
        ground_truth=create_ground_truth(),
        signal_metadata=create_signal_metadata(),
        processing_metadata=processing,
    )

    assert record["processing_metadata"]["source_type"] == "random_bit"
    assert record["processing_metadata"]["bits_per_symbol"] == 2
    assert record["processing_metadata"]["final_bit_count"] == 120


def test_metadata_generator_rejects_missing_ground_truth_fields():
    with pytest.raises(ValueError, match="missing required fields"):
        MetadataGenerator().generate(
            ground_truth={"signal_id": "TEST"},
            signal_metadata=create_signal_metadata(),
        )


def test_metadata_generator_rejects_invalid_seed():
    with pytest.raises(ValueError, match="random_seed"):
        MetadataGenerator().generate(
            ground_truth=create_ground_truth(),
            signal_metadata=create_signal_metadata(),
            random_seed=-1,
        )


def test_metadata_generator_rejects_invalid_history():
    try:
        MetadataGenerator().generate(
            ground_truth=create_ground_truth(),
            signal_metadata=create_signal_metadata(),
            generation_history="T02,T03,T04",
        )
    except Exception as exc:
        assert isinstance(exc, TypeError), (
            f"Expected TypeError, received {type(exc).__name__}"
        )
        assert "generation_history" in str(exc)
    else:
        pytest.fail("Expected TypeError for invalid generation_history.")


def test_metadata_generator_does_not_mutate_inputs():
    ground_truth = create_ground_truth()
    signal_metadata = create_signal_metadata()

    original_ground_truth = ground_truth.copy()
    original_signal_metadata = signal_metadata.copy()

    MetadataGenerator().generate(
        ground_truth=ground_truth,
        signal_metadata=signal_metadata,
    )

    assert ground_truth == original_ground_truth
    assert signal_metadata == original_signal_metadata
