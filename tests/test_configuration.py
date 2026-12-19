
import pytest

from rf_dataset_generator.configuration import (
    ConfigLoader,
    ConfigValidator,
    M1ExperimentConfig,
)


@pytest.fixture
def valid_config_dict():
    return {
        "experiment": {
            "experiment_id": "EXP_TEST_001",
            "name": "Configuration Test",
            "description": "Test experiment",
            "random_seed": 42,
        },
        "source": {
            "source_type": "random_bit",
            "num_bits": 120,
        },
        "processing": {
            "encoding": "binary",
            "bit_order": "msb_first",
            "padding_policy": "error",
        },
        "modulation": {
            "scheme": "QPSK",
        },
        "signal": {
            "samples_per_symbol": 4,
            "symbol_rate": None,
        },
        "pulse_shaping": {
            "enabled": True,
            "filter_type": "RRC",
            "roll_off": 0.35,
            "span_symbols": 10,
        },
        "output": {
            "dtype": "complex64",
        },
    }


def test_load_from_dict(valid_config_dict):
    config = ConfigLoader.load_from_dict(valid_config_dict)

    assert isinstance(config, M1ExperimentConfig)
    assert config.experiment.experiment_id == "EXP_TEST_001"
    assert config.modulation.scheme == "QPSK"


def test_load_from_yaml(tmp_path, valid_config_dict):
    import yaml

    yaml_path = tmp_path / "experiment.yaml"

    with yaml_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(valid_config_dict, file)

    config = ConfigLoader.load_from_yaml(yaml_path)

    assert isinstance(config, M1ExperimentConfig)
    assert config.source.num_bits == 120


def test_dictionary_and_yaml_loading_are_identical(
    tmp_path, valid_config_dict
):
    import yaml

    yaml_path = tmp_path / "experiment.yaml"

    with yaml_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(valid_config_dict, file)

    dict_config = ConfigLoader.load_from_dict(valid_config_dict)
    yaml_config = ConfigLoader.load_from_yaml(yaml_path)

    assert dict_config == yaml_config


def test_optional_sections_use_defaults():
    data = {
        "experiment": {
            "experiment_id": "EXP_MIN",
            "name": "Minimal Experiment",
        },
        "source": {
            "source_type": "random_bit",
            "num_bits": 120,
        },
        "modulation": {
            "scheme": "BPSK",
        },
    }

    config = ConfigLoader.load_from_dict(data)

    assert config.signal.samples_per_symbol == 4
    assert config.pulse_shaping.enabled is True
    assert config.output.dtype == "complex64"


def test_unknown_section_rejected(valid_config_dict):
    valid_config_dict["unknown"] = {}

    with pytest.raises(ValueError, match="Unknown configuration sections"):
        ConfigLoader.load_from_dict(valid_config_dict)


def test_missing_required_section_rejected():
    data = {
        "experiment": {
            "experiment_id": "EXP_MIN",
            "name": "Minimal Experiment",
        },
        "source": {
            "source_type": "random_bit",
            "num_bits": 120,
        },
    }

    with pytest.raises(ValueError, match="Missing required sections"):
        ConfigLoader.load_from_dict(data)


def test_unknown_field_rejected(valid_config_dict):
    valid_config_dict["signal"]["unknown_field"] = 123

    with pytest.raises(ValueError, match="Unknown fields"):
        ConfigLoader.load_from_dict(valid_config_dict)


def test_missing_yaml_file_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        ConfigLoader.load_from_yaml(tmp_path / "missing.yaml")


def test_empty_yaml_file_rejected(tmp_path):
    yaml_path = tmp_path / "empty.yaml"
    yaml_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        ConfigLoader.load_from_yaml(yaml_path)


def test_valid_configuration_accepted(valid_config_dict):
    config = ConfigLoader.load_from_dict(valid_config_dict)

    result = ConfigValidator.validate(config)

    assert result is config


@pytest.mark.parametrize(
    "scheme",
    ["BPSK", "QPSK", "8PSK", "16QAM"],
)
def test_supported_modulations_accepted(valid_config_dict, scheme):
    valid_config_dict["modulation"]["scheme"] = scheme

    bits_per_symbol = {
        "BPSK": 1,
        "QPSK": 2,
        "8PSK": 3,
        "16QAM": 4,
    }[scheme]

    valid_config_dict["source"]["num_bits"] = 120

    config = ConfigLoader.load_from_dict(valid_config_dict)

    ConfigValidator.validate(config)

    assert 120 % bits_per_symbol == 0


def test_unsupported_modulation_rejected(valid_config_dict):
    valid_config_dict["modulation"]["scheme"] = "64QAM"

    config = ConfigLoader.load_from_dict(valid_config_dict)

    with pytest.raises(ValueError, match="Unsupported modulation"):
        ConfigValidator.validate(config)


def test_incompatible_bit_count_rejected(valid_config_dict):
    valid_config_dict["source"]["num_bits"] = 127

    config = ConfigLoader.load_from_dict(valid_config_dict)

    with pytest.raises(ValueError, match="cannot be grouped"):
        ConfigValidator.validate(config)


def test_invalid_samples_per_symbol_rejected(valid_config_dict):
    valid_config_dict["signal"]["samples_per_symbol"] = 0

    config = ConfigLoader.load_from_dict(valid_config_dict)

    with pytest.raises(ValueError, match="samples_per_symbol"):
        ConfigValidator.validate(config)


def test_invalid_rolloff_rejected(valid_config_dict):
    valid_config_dict["pulse_shaping"]["roll_off"] = 1.5

    config = ConfigLoader.load_from_dict(valid_config_dict)

    with pytest.raises(ValueError, match="roll_off"):
        ConfigValidator.validate(config)


def test_incompatible_rrc_parameters_rejected(valid_config_dict):
    valid_config_dict["signal"]["samples_per_symbol"] = 3
    valid_config_dict["pulse_shaping"]["span_symbols"] = 3

    config = ConfigLoader.load_from_dict(valid_config_dict)

    with pytest.raises(ValueError, match="must be even"):
        ConfigValidator.validate(config)


def test_unsupported_source_rejected(valid_config_dict):
    valid_config_dict["source"]["source_type"] = "random_bytes"

    config = ConfigLoader.load_from_dict(valid_config_dict)

    with pytest.raises(ValueError, match="Unsupported source"):
        ConfigValidator.validate(config)


def test_invalid_output_dtype_rejected(valid_config_dict):
    valid_config_dict["output"]["dtype"] = "float32"

    config = ConfigLoader.load_from_dict(valid_config_dict)

    with pytest.raises(ValueError, match="Unsupported output dtype"):
        ConfigValidator.validate(config)


def test_integrated_yaml_loading_and_validation(
    tmp_path, valid_config_dict
):
    import yaml

    yaml_path = tmp_path / "integrated.yaml"

    with yaml_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(valid_config_dict, file)

    config = ConfigLoader.load_and_validate_from_yaml(yaml_path)

    assert isinstance(config, M1ExperimentConfig)
    assert config.modulation.scheme == "QPSK"


def test_integrated_dictionary_loading_and_validation(valid_config_dict):
    config = ConfigLoader.load_and_validate_from_dict(valid_config_dict)

    assert isinstance(config, M1ExperimentConfig)
    assert config.modulation.scheme == "QPSK"


# M1-T02 SOURCE CONFIGURATION TESTS

# M1-T02 SOURCE CONFIGURATION TESTS

import pytest


def _make_t02_source_config(source):
    return {
        "experiment": {
            "experiment_id": "T02_TEST",
            "name": "T02 Source Configuration Test",
            "random_seed": 42,
        },
        "source": source,
        "modulation": {
            "scheme": "QPSK",
        },
    }


@pytest.mark.parametrize(
    "source",
    [
        {"source_type": "random_bit", "num_bits": 120},
        {"source_type": "random_byte", "num_bytes": 100},
        {
            "source_type": "random_symbol",
            "num_symbols": 100,
            "alphabet_size": 4,
        },
        {"source_type": "text", "text": "HELLO RF"},
    ],
)
def test_all_supported_source_configurations(source):
    from rf_dataset_generator.configuration.config_loader import ConfigLoader

    config = ConfigLoader.load_and_validate_from_dict(
        _make_t02_source_config(source)
    )

    assert config.source.source_type == source["source_type"]


@pytest.mark.parametrize(
    "source",
    [
        {"source_type": "random_byte", "num_bytes": 0},
        {
            "source_type": "random_symbol",
            "num_symbols": 10,
            "alphabet_size": 1,
        },
        {
            "source_type": "random_symbol",
            "num_symbols": 10,
            "alphabet_size": 2.5,
        },
        {"source_type": "text", "text": ""},
        {
            "source_type": "random_bit",
            "num_bits": 100,
            "num_bytes": 10,
        },
    ],
)
def test_invalid_source_configurations_are_rejected(source):
    from rf_dataset_generator.configuration.config_loader import ConfigLoader

    with pytest.raises(ValueError):
        ConfigLoader.load_and_validate_from_dict(
            _make_t02_source_config(source)
        )
