import numpy as np
import pytest

from rf_dataset_generator.configuration import ConfigLoader
from rf_dataset_generator.information_processing import (
    ByteToBitConverter,
    SymbolToBitConverter,
    InformationProcessor,
)


@pytest.fixture
def processor():
    return InformationProcessor()


def make_config(source, modulation="QPSK", padding="error",
                bit_order="msb_first"):

    return ConfigLoader.load_from_dict({
        "experiment": {
            "experiment_id": "T03_TEST",
            "name": "Information Processing Test",
            "random_seed": 42,
        },
        "source": source,
        "processing": {
            "encoding": "binary",
            "bit_order": bit_order,
            "padding_policy": padding,
        },
        "modulation": {
            "scheme": modulation,
        },
    })


# ---------------------------------------------------------
# Byte-to-bit converter
# ---------------------------------------------------------

def test_byte_to_bit_msb_first():
    data = np.array([65], dtype=np.uint8)

    result = ByteToBitConverter.convert(data, "msb_first")

    expected = np.array([0, 1, 0, 0, 0, 0, 0, 1], dtype=np.uint8)

    assert np.array_equal(result, expected)


def test_byte_to_bit_lsb_first():
    data = np.array([65], dtype=np.uint8)

    result = ByteToBitConverter.convert(data, "lsb_first")

    expected = np.array([1, 0, 0, 0, 0, 0, 1, 0], dtype=np.uint8)

    assert np.array_equal(result, expected)


def test_byte_converter_rejects_invalid_dtype():
    with pytest.raises(TypeError):
        ByteToBitConverter.convert(np.array([65], dtype=np.int32))


def test_byte_converter_rejects_empty_input():
    with pytest.raises(ValueError):
        ByteToBitConverter.convert(np.array([], dtype=np.uint8))


def test_byte_converter_rejects_invalid_bit_order():
    with pytest.raises(ValueError):
        ByteToBitConverter.convert(
            np.array([65], dtype=np.uint8),
            "invalid"
        )


# ---------------------------------------------------------
# Symbol-to-bit converter
# ---------------------------------------------------------

def test_symbol_to_bit_fixed_width_encoding():
    symbols = np.array([0, 1, 4, 2], dtype=np.uint8)

    result = SymbolToBitConverter.convert(
        symbols,
        alphabet_size=5
    )

    expected = np.array([
        0, 0, 0,
        0, 0, 1,
        1, 0, 0,
        0, 1, 0,
    ], dtype=np.uint8)

    assert np.array_equal(result, expected)


def test_symbol_to_bit_lsb_first():
    symbols = np.array([1, 2], dtype=np.uint8)

    result = SymbolToBitConverter.convert(
        symbols,
        alphabet_size=4,
        bit_order="lsb_first"
    )

    expected = np.array([1, 0, 0, 1], dtype=np.uint8)

    assert np.array_equal(result, expected)


def test_symbol_converter_rejects_out_of_range_index():
    symbols = np.array([0, 5], dtype=np.uint8)

    with pytest.raises(ValueError, match="outside the valid range"):
        SymbolToBitConverter.convert(symbols, alphabet_size=5)


def test_symbol_converter_rejects_non_integer_input():
    symbols = np.array([0.0, 1.0])

    with pytest.raises(TypeError):
        SymbolToBitConverter.convert(symbols, alphabet_size=2)


def test_symbol_converter_rejects_empty_input():
    with pytest.raises(ValueError):
        SymbolToBitConverter.convert(
            np.array([], dtype=np.uint8),
            alphabet_size=4
        )


# ---------------------------------------------------------
# InformationProcessor: all four source types
# ---------------------------------------------------------

def test_process_random_bits(processor):
    bits = np.array([1, 0, 1, 1, 0, 0, 1, 0], dtype=np.uint8)

    config = make_config({
        "source_type": "random_bit",
        "num_bits": 8,
    })

    result = processor.process(bits, config)

    assert np.array_equal(result.bits, bits)
    assert result.bits.dtype == np.uint8
    assert result.metadata.source_type == "random_bit"
    assert result.metadata.padding_bits == 0


def test_process_random_bytes(processor):
    data = np.array([65, 66], dtype=np.uint8)

    config = make_config({
        "source_type": "random_byte",
        "num_bytes": 2,
    })

    result = processor.process(data, config)

    assert result.bits.size == 16
    assert result.metadata.source_type == "random_byte"
    assert result.metadata.original_input_length == 2


def test_process_text(processor):
    text = "नमस्ते"
    data = np.frombuffer(text.encode("utf-8"), dtype=np.uint8).copy()

    config = make_config({
        "source_type": "text",
        "text": text,
    })

    result = processor.process(data, config)

    assert result.bits.size == data.size * 8
    assert result.metadata.source_type == "text"


def test_process_random_symbols(processor):
    symbols = np.array([0, 1, 4, 2], dtype=np.uint8)

    config = make_config({
        "source_type": "random_symbol",
        "num_symbols": 4,
        "alphabet_size": 5,
    })

    result = processor.process(symbols, config)

    assert result.bits.size == 12
    assert result.metadata.source_type == "random_symbol"
    assert result.metadata.original_bit_count == 12


# ---------------------------------------------------------
# Modulation compatibility
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "scheme,bits_per_symbol",
    [
        ("BPSK", 1),
        ("QPSK", 2),
        ("8PSK", 3),
        ("16QAM", 4),
    ],
)
def test_all_modulations_group_correctly(
    processor, scheme, bits_per_symbol
):
    bits = np.array([1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 0],
                    dtype=np.uint8)

    config = make_config(
        {"source_type": "random_bit", "num_bits": 12},
        modulation=scheme
    )

    result = processor.process(bits, config)

    assert result.bits.size % bits_per_symbol == 0
    assert result.metadata.bits_per_symbol == bits_per_symbol
    assert result.metadata.modulation_scheme == scheme


# ---------------------------------------------------------
# Padding
# ---------------------------------------------------------

def test_error_padding_policy(processor):
    bits = np.array([1, 0, 1, 1, 0, 0, 1], dtype=np.uint8)

    config = make_config(
        {"source_type": "random_bit", "num_bits": 7},
        modulation="QPSK",
        padding="error"
    )

    with pytest.raises(ValueError, match="Required padding"):
        processor.process(bits, config)


def test_zero_padding_policy(processor):
    bits = np.array([1, 0, 1, 1, 0, 0, 1], dtype=np.uint8)

    config = make_config(
        {"source_type": "random_bit", "num_bits": 7},
        modulation="QPSK",
        padding="zero_pad"
    )

    result = processor.process(bits, config)

    assert np.array_equal(
        result.bits,
        np.array([1, 0, 1, 1, 0, 0, 1, 0], dtype=np.uint8)
    )

    assert result.metadata.padding_bits == 1
    assert result.metadata.original_bit_count == 7
    assert result.metadata.final_bit_count == 8


def test_byte_source_padding_with_8psk(processor):
    data = np.array([65], dtype=np.uint8)

    config = make_config(
        {"source_type": "random_byte", "num_bytes": 1},
        modulation="8PSK",
        padding="zero_pad"
    )

    result = processor.process(data, config)

    assert result.metadata.original_bit_count == 8
    assert result.metadata.padding_bits == 1
    assert result.metadata.final_bit_count == 9


# ---------------------------------------------------------
# Input validation
# ---------------------------------------------------------

def test_processor_rejects_invalid_bit_values(processor):
    data = np.array([0, 1, 2, 1], dtype=np.uint8)

    config = make_config({
        "source_type": "random_bit",
        "num_bits": 4,
    })

    with pytest.raises(ValueError, match="only 0 and 1"):
        processor.process(data, config)


def test_processor_rejects_empty_input(processor):
    data = np.array([], dtype=np.uint8)

    config = make_config({
        "source_type": "random_bit",
        "num_bits": 1,
    })

    with pytest.raises(ValueError, match="must not be empty"):
        processor.process(data, config)


def test_processor_rejects_multidimensional_input(processor):
    data = np.array([[0, 1], [1, 0]], dtype=np.uint8)

    config = make_config({
        "source_type": "random_bit",
        "num_bits": 4,
    })

    with pytest.raises(ValueError, match="one-dimensional"):
        processor.process(data, config)


def test_processor_metadata_consistency(processor):
    data = np.array([65], dtype=np.uint8)

    config = make_config(
        {"source_type": "random_byte", "num_bytes": 1},
        modulation="QPSK"
    )

    result = processor.process(data, config)
    metadata = result.metadata

    assert metadata.original_input_length == 1
    assert metadata.original_input_dtype == "uint8"
    assert metadata.original_bit_count == 8
    assert metadata.final_bit_count == result.bits.size
    assert metadata.padding_bits == 0
    assert metadata.bits_per_symbol == 2
