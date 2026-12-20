
import numpy as np
import pytest

from rf_dataset_generator.configuration import ConfigLoader
from rf_dataset_generator.signal_sources import SourceManager
from rf_dataset_generator.information_processing import InformationProcessor
from rf_dataset_generator.modulation import ModulationManager


def generate_source(source_name):
    if source_name == "random_bit":
        config = {
            "source_type": "random_bit",
            "num_bits": 12,
        }
        data = SourceManager.create(
            "random_bit", seed=42
        ).generate(12)

    elif source_name == "random_byte":
        config = {
            "source_type": "random_byte",
            "num_bytes": 3,
        }
        data = SourceManager.create(
            "random_byte", seed=42
        ).generate(3)

    elif source_name == "text":
        config = {
            "source_type": "text",
            "text": "ABC",
        }
        data = SourceManager.create(
            "text", text="ABC"
        ).generate()

    elif source_name == "random_symbol":
        config = {
            "source_type": "random_symbol",
            "num_symbols": 6,
            "alphabet_size": 4,
        }
        data = SourceManager.create(
            "random_symbol",
            alphabet_size=4,
            seed=42,
        ).generate(6)

    else:
        raise ValueError(f"Unsupported source: {source_name}")

    return config, data


@pytest.mark.parametrize(
    "source_name",
    ["random_bit", "random_byte", "text", "random_symbol"],
)
@pytest.mark.parametrize(
    "scheme",
    ["BPSK", "QPSK", "8PSK", "16QAM"],
)
def test_information_source_to_modulation(source_name, scheme):
    source_config, source_data = generate_source(source_name)

    config_data = {
        "experiment": {
            "experiment_id": f"T04_{source_name}_{scheme}",
            "name": "M1 Information to Modulation Integration",
            "random_seed": 42,
        },
        "source": source_config,
        "processing": {
            "encoding": "binary",
            "bit_order": "msb_first",
            "padding_policy": "error",
        },
        "modulation": {
            "scheme": scheme,
        },
    }

    config = ConfigLoader.load_and_validate_from_dict(config_data)

    # T03: Convert information data into bits.
    processor = InformationProcessor()
    processed = processor.process(source_data, config)

    # T04: Map bits to complex modulation symbols.
    modulator = ModulationManager.create(scheme)
    symbols = modulator.modulate(processed.bits)

    assert processed.bits.ndim == 1
    assert np.all(np.isin(processed.bits, [0, 1]))

    assert symbols.ndim == 1
    assert symbols.dtype == np.complex64
    assert np.all(np.isfinite(symbols))

    assert symbols.size == (
        processed.bits.size // modulator.bits_per_symbol
    )
