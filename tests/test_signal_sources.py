
import numpy as np
import pytest

from rf_dataset_generator.signal_sources import (
    BaseSignalSource,
    RandomBitSource,
    RandomByteSource,
    RandomSymbolSource,
    TextSource,
    SourceManager,
)


# ---------------------------------------------------------
# Random Bit Source
# ---------------------------------------------------------

def test_random_bit_source_output():
    source = RandomBitSource(seed=42)
    data = source.generate(100)

    assert data.shape == (100,)
    assert data.dtype == np.uint8
    assert np.all(data <= 1)


def test_random_bit_source_reproducibility():
    source1 = RandomBitSource(seed=42)
    source2 = RandomBitSource(seed=42)

    assert np.array_equal(
        source1.generate(100),
        source2.generate(100)
    )


# ---------------------------------------------------------
# Random Byte Source
# ---------------------------------------------------------

def test_random_byte_source_output():
    source = RandomByteSource(seed=42)
    data = source.generate(100)

    assert data.shape == (100,)
    assert data.dtype == np.uint8
    assert np.all(data <= 255)


def test_random_byte_source_reproducibility():
    source1 = RandomByteSource(seed=42)
    source2 = RandomByteSource(seed=42)

    assert np.array_equal(
        source1.generate(100),
        source2.generate(100)
    )


# ---------------------------------------------------------
# Random Symbol Source
# ---------------------------------------------------------

def test_random_symbol_source_output():
    source = RandomSymbolSource(
        alphabet_size=4,
        seed=42
    )

    data = source.generate(100)

    assert data.shape == (100,)
    assert data.dtype == np.uint8
    assert np.all(data < 4)


@pytest.mark.parametrize(
    "alphabet_size, expected_dtype",
    [
        (4, np.uint8),
        (256, np.uint8),
        (257, np.uint16),
        (65536, np.uint16),
        (65537, np.uint32),
        (2**32 + 1, np.uint64),
    ]
)
def test_random_symbol_source_dtype(
    alphabet_size,
    expected_dtype
):
    source = RandomSymbolSource(
        alphabet_size=alphabet_size,
        seed=42
    )

    data = source.generate(10)

    assert data.dtype == expected_dtype
    assert np.all(data < alphabet_size)


def test_random_symbol_source_reproducibility():
    source1 = RandomSymbolSource(8, seed=42)
    source2 = RandomSymbolSource(8, seed=42)

    assert np.array_equal(
        source1.generate(100),
        source2.generate(100)
    )


@pytest.mark.parametrize(
    "alphabet_size",
    [0, 1, -4]
)
def test_random_symbol_source_rejects_invalid_alphabet(
    alphabet_size
):
    with pytest.raises(ValueError):
        RandomSymbolSource(alphabet_size)


@pytest.mark.parametrize(
    "alphabet_size",
    [2.5, "8", None]
)
def test_random_symbol_source_rejects_non_integer_alphabet(
    alphabet_size
):
    with pytest.raises(TypeError):
        RandomSymbolSource(alphabet_size)


# ---------------------------------------------------------
# Text Source
# ---------------------------------------------------------

def test_text_source_output():
    source = TextSource("HELLO")
    data = source.generate()

    expected = np.array(
        [72, 69, 76, 76, 79],
        dtype=np.uint8
    )

    assert np.array_equal(data, expected)
    assert data.dtype == np.uint8


@pytest.mark.parametrize(
    "text",
    [
        "HELLO",
        "Hello RF World!",
        "नमस्ते",
        "Hello नमस्ते",
    ]
)
def test_text_source_utf8_encoding(text):
    source = TextSource(text)
    data = source.generate()

    expected = np.frombuffer(
        text.encode("utf-8"),
        dtype=np.uint8
    )

    assert np.array_equal(data, expected)
    assert data.dtype == np.uint8


def test_text_source_rejects_empty_text():
    with pytest.raises(ValueError):
        TextSource("")


def test_text_source_rejects_non_string():
    with pytest.raises(TypeError):
        TextSource(123)


# ---------------------------------------------------------
# Source Manager
# ---------------------------------------------------------

def test_source_manager_available_sources():
    sources = SourceManager.available_sources()

    assert set(sources) == {
        "random_bit",
        "random_byte",
        "random_symbol",
        "text",
    }


@pytest.mark.parametrize(
    "source_type, kwargs, expected_class",
    [
        ("random_bit", {}, RandomBitSource),
        ("random_byte", {}, RandomByteSource),
        (
            "random_symbol",
            {"alphabet_size": 4},
            RandomSymbolSource
        ),
        ("text", {"text": "HELLO"}, TextSource),
    ]
)
def test_source_manager_creates_registered_sources(
    source_type,
    kwargs,
    expected_class
):
    source = SourceManager.create(source_type, **kwargs)

    assert isinstance(source, expected_class)


def test_source_manager_rejects_unknown_source():
    with pytest.raises(ValueError):
        SourceManager.create("unknown_source")


def test_source_manager_rejects_non_string_source_type():
    with pytest.raises(TypeError):
        SourceManager.create(123)


def test_source_manager_dynamic_registration():

    class TestSource(BaseSignalSource):
        def generate(self, num_samples):
            return np.zeros(num_samples, dtype=np.complex64)

    source_name = "__test_dynamic_source__"

    try:
        SourceManager.register(source_name, TestSource)

        source = SourceManager.create(source_name)
        data = source.generate(10)

        assert isinstance(source, TestSource)
        assert data.shape == (10,)

    finally:
        SourceManager._sources.pop(source_name, None)


def test_source_manager_rejects_duplicate_registration():

    class TestSource(BaseSignalSource):
        def generate(self, num_samples):
            return np.zeros(num_samples)

    source_name = "__test_duplicate_source__"

    try:
        SourceManager.register(source_name, TestSource)

        with pytest.raises(ValueError):
            SourceManager.register(source_name, TestSource)

    finally:
        SourceManager._sources.pop(source_name, None)


def test_source_manager_supports_explicit_overwrite():

    class FirstSource(BaseSignalSource):
        def generate(self, num_samples):
            return np.zeros(num_samples)

    class SecondSource(BaseSignalSource):
        def generate(self, num_samples):
            return np.ones(num_samples)

    source_name = "__test_overwrite_source__"

    try:
        SourceManager.register(source_name, FirstSource)

        SourceManager.register(
            source_name,
            SecondSource,
            overwrite=True
        )

        source = SourceManager.create(source_name)

        assert isinstance(source, SecondSource)

    finally:
        SourceManager._sources.pop(source_name, None)


def test_source_manager_rejects_invalid_class():

    with pytest.raises(TypeError):
        SourceManager.register("invalid", int)
