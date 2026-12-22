# T02 — Information Source Manager

## 1. Overview

T02 (Information Source Manager) is responsible for generating or acquiring the initial information data used by the M1 RF Signal Generation and Dataset Generation pipeline.

It provides a modular source-management system that supports different types of information inputs.

The generated information data is passed to T03 (Information Processing), where it is converted into a suitable binary representation for subsequent modulation.

Currently, T02 supports four information source types:

- Random Bit Source
- Random Byte Source
- Random Symbol Source
- Text Source

The architecture also supports registering additional source implementations through the Source Manager.

**Important:** T02 generates information data. It does not perform digital modulation, generate I/Q samples, apply pulse shaping, or simulate RF channel effects.

---

## 2. Problem Addressed

An RF signal-generation experiment needs information that can be represented and transmitted through a communication system.

This information can originate from different sources, including:

- Random binary data.
- Random byte sequences.
- Integer symbol sequences.
- User-provided text.

Without a modular source-management architecture, each source type may require separate generation logic throughout the application.

This can lead to:

- Duplicated implementation.
- Inconsistent output formats.
- Difficult integration with downstream processing.
- Limited extensibility.
- Difficult experiment reproducibility.

T02 addresses these problems by providing a common source abstraction and a centralized source manager.

---

## 3. Responsibilities

T02 is responsible for:

1. Generating random binary information.
2. Generating random byte sequences.
3. Generating random integer symbol indices.
4. Converting text into UTF-8 byte sequences.
5. Managing registered information sources.
6. Providing reproducible random generation through configurable seeds.
7. Validating source-specific input parameters.
8. Providing generated information data to downstream processing.

T02 does not:

- Convert all information sources into binary bits.
- Perform bit ordering or bit padding.
- Perform channel coding.
- Perform encryption.
- Map bits to modulation constellation points.
- Generate complex I/Q signals.
- Apply pulse shaping.
- Simulate wireless channels.

These operations belong to other M1 components.

---

## 4. Architecture and Components

The implementation is located in:

`src/rf_dataset_generator/signal_sources/`

| File | Responsibility |
|---|---|
| `base_source.py` | Defines the abstract source interface. |
| `random_bit_source.py` | Generates random binary values. |
| `random_byte_source.py` | Generates random byte values. |
| `random_symbol_source.py` | Generates random integer symbol indices. |
| `text_source.py` | Converts text into UTF-8 bytes. |
| `source_manager.py` | Creates and registers source implementations. |
| `__init__.py` | Exposes the source package interface. |

### 4.1 BaseSignalSource

`BaseSignalSource` is an abstract base class used as the common parent for source implementations.

It defines an abstract method:

`generate(num_samples: int) -> np.ndarray`

Concrete source implementations provide their own generation behavior.

The purpose of this abstraction is to establish a common source type that can be managed by `SourceManager`.

**Implementation note:** `TextSource.generate()` currently has no `num_samples` parameter because it encodes the complete supplied text. This means the concrete generation method signatures are not fully uniform. A future interface revision could explicitly accommodate sources that generate a fixed input rather than a requested number of samples.

### 4.2 SourceManager

`SourceManager` acts as a factory and registry for source implementations.

Its main methods are:

| Method | Responsibility |
|---|---|
| `create(source_type, **kwargs)` | Creates a registered source instance. |
| `register(source_type, source_class, overwrite=False)` | Registers a new source implementation. |
| `available_sources()` | Returns the registered source names. |

The currently registered sources are:

- `random_bit`
- `random_byte`
- `random_symbol`
- `text`

The registry is maintained at the class level.

### 4.3 Dynamic registration

The source manager supports adding new source implementations without modifying its original source-generation classes.

A registered source must:

- Be a class.
- Inherit from `BaseSignalSource`.
- Have a non-empty source identifier.
- Implement the required abstract method.

The `overwrite` parameter controls whether an existing registration can be replaced.

---

## 5. Source Generation Workflow

The general workflow is:

```text
                Source Configuration
                         |
                         v
                    SourceManager
                         |
                         v
                  Select Source Type
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
      Random Bit    Random Byte    Random Symbol
          |              |              |
          +--------------+--------------+
                         |
                         v
                     Text Source
                         |
                         v
                 Generate Information
                         |
                         v
                 NumPy Information Array
                         |
                         v
                 T03 Information Processing
```

The source type and its corresponding parameters determine which source implementation is created.

---

## 6. Supported Information Sources

### 6.1 Random Bit Source

Implementation:

`random_bit_source.py`

Class:

`RandomBitSource`

The Random Bit Source generates random binary values.

The possible output values are:

- `0`
- `1`

The implementation uses NumPy's random number generator.

Example:

```python
from rf_dataset_generator.signal_sources import RandomBitSource

source = RandomBitSource(seed=42)

data = source.generate(12)

print(data)
```

Conceptual output:

```text
[0 1 1 0 0 1 0 1 1 0 0 1]
```

The actual generated sequence is determined by the random generator and seed.

#### Input

| Parameter | Description |
|---|---|
| `seed` | Random seed. Default is `42`. |
| `num_bits` | Number of bits to generate. |

#### Output

| Property | Value |
|---|---|
| Data structure | NumPy array |
| Data type | `uint8` |
| Shape | `(num_bits,)` |
| Allowed values | `0`, `1` |

#### Generation method

The implementation uses:

`numpy.random.default_rng(seed)`

and:

`rng.integers(low=0, high=2, size=num_bits, dtype=np.uint8)`

The upper bound is exclusive, so generated values are either zero or one.

---

### 6.2 Random Byte Source

Implementation:

`random_byte_source.py`

Class:

`RandomByteSource`

The Random Byte Source generates random byte values.

A byte contains eight bits and can represent integer values from zero to 255.

The generation range is:

```text
0 to 255
```

Example:

```python
from rf_dataset_generator.signal_sources import RandomByteSource

source = RandomByteSource(seed=42)

data = source.generate(5)

print(data)
```

Conceptual output:

```text
[102 220 225  95 179]
```

#### Input

| Parameter | Description |
|---|---|
| `seed` | Random seed. Default is `42`. |
| `num_bytes` | Number of bytes to generate. |

#### Output

| Property | Value |
|---|---|
| Data structure | NumPy array |
| Data type | `uint8` |
| Shape | `(num_bytes,)` |
| Allowed values | `0` to `255` |

#### Generation method

The implementation uses:

`rng.integers(low=0, high=256, size=num_bytes, dtype=np.uint8)`

The upper bound is exclusive, so the possible values are zero through 255.

---

### 6.3 Random Symbol Source

Implementation:

`random_symbol_source.py`

Class:

`RandomSymbolSource`

The Random Symbol Source generates random integer symbol indices based on a configurable alphabet size.

For example, if:

`alphabet_size = 4`

The possible symbol indices are:

```text
0, 1, 2, 3
```

Example:

```python
from rf_dataset_generator.signal_sources import RandomSymbolSource

source = RandomSymbolSource(
    alphabet_size=4,
    seed=42
)

data = source.generate(10)

print(data)
```

Conceptual output:

```text
[0 3 2 1 1 3 0 2 1 0]
```

#### Input

| Parameter | Description |
|---|---|
| `alphabet_size` | Number of possible integer symbol indices. |
| `seed` | Random seed. Default is `42`. |
| `num_symbols` | Number of symbols to generate. |

#### Output

| Property | Value |
|---|---|
| Data structure | NumPy array |
| Data type | Selected according to alphabet size |
| Shape | `(num_symbols,)` |
| Minimum value | `0` |
| Maximum value | `alphabet_size - 1` |

#### Output data type selection

The implementation selects an unsigned integer data type based on the alphabet size.

| Alphabet size | Output data type |
|---|---|
| Up to 256 | `uint8` |
| 257 to 65,536 | `uint16` |
| 65,537 to 2^32 | `uint32` |
| Larger supported values | `uint64` |

The implementation also checks that the alphabet size does not exceed the supported `uint64` capacity.

#### Important distinction

Random symbol indices are not automatically modulation constellation points.

For example:

```text
0, 1, 2, 3
```

represent integer symbol identifiers.

T03 is responsible for converting the source representation into information bits where required. T04 subsequently performs digital modulation.

---

### 6.4 Text Source

Implementation:

`text_source.py`

Class:

`TextSource`

The Text Source accepts user-provided text and converts it into UTF-8 bytes.

Example:

```python
from rf_dataset_generator.signal_sources import TextSource

source = TextSource("HELLO")

data = source.generate()

print(data)
```

Output:

```text
[72 69 76 76 79]
```

These values represent the UTF-8 encoded bytes of the ASCII characters in `HELLO`.

#### Input

| Parameter | Description |
|---|---|
| `text` | User-provided non-empty string. |

#### Output

| Property | Value |
|---|---|
| Data structure | NumPy array |
| Data type | `uint8` |
| Encoding | UTF-8 |
| Length | Number of encoded UTF-8 bytes |

#### UTF-8 encoding

The implementation uses:

`self.text.encode("utf-8")`

It then converts the encoded byte sequence into a NumPy array using:

`np.frombuffer(encoded_bytes, dtype=np.uint8).copy()`

#### Unicode support

The implementation supports Unicode text.

For example:

```python
source = TextSource("Hello नमस्ते")

data = source.generate()
```

The text is encoded into UTF-8 bytes, including the multibyte representations required for non-ASCII characters.

**Important:** The output array length is based on the number of encoded bytes, not the number of visible characters.

The text source generates the complete encoded text. It does not accept a requested output length.

---

## 7. Random Seed and Reproducibility

The random source implementations use:

`numpy.random.default_rng(seed)`

A seed makes the random generation reproducible when equivalent source instances are initialized with the same seed and used under the same generator environment.

Example:

```python
source1 = RandomBitSource(seed=42)
source2 = RandomBitSource(seed=42)

data1 = source1.generate(10)
data2 = source2.generate(10)
```

The generated arrays are expected to be identical.

This behavior is verified by the source tests.

### Why reproducibility matters

Reproducibility is important for:

- Repeating experiments.
- Comparing modulation schemes.
- Debugging signal-generation pipelines.
- Repeating dataset-generation runs.
- Evaluating machine-learning experiments under controlled conditions.

**Important:** Reproducibility of random source data does not by itself guarantee that every downstream processing or signal-generation operation will produce identical results across all software environments.

---

## 8. Source Manager Usage

The Source Manager provides a common interface for creating registered source implementations.

Example:

```python
from rf_dataset_generator.signal_sources import SourceManager

source = SourceManager.create(
    "random_bit",
    seed=42
)

data = source.generate(100)
```

The source manager identifies the requested source type and creates the corresponding class.

### Available source types

```python
sources = SourceManager.available_sources()

print(sources)
```

The current registered sources are:

```text
[
    'random_bit',
    'random_byte',
    'random_symbol',
    'text'
]
```

### Dynamic registration example

A custom source can be registered using:

```python
from rf_dataset_generator.signal_sources import (
    BaseSignalSource,
    SourceManager,
)

import numpy as np


class CustomSource(BaseSignalSource):

    def generate(self, num_samples: int) -> np.ndarray:
        return np.zeros(num_samples, dtype=np.uint8)


SourceManager.register(
    "custom_source",
    CustomSource
)
```

It can then be created through:

```python
source = SourceManager.create("custom_source")
```

The custom implementation must satisfy the abstract source contract.

---

## 9. Inputs and Outputs

### Inputs

The source manager supports the following source-specific inputs:

| Source | Required configuration |
|---|---|
| Random Bit | `source_type`, `num_bits` |
| Random Byte | `source_type`, `num_bytes` |
| Random Symbol | `source_type`, `num_symbols`, `alphabet_size` |
| Text | `source_type`, `text` |

The random source constructors also accept a seed.

### Outputs

| Source | Output representation |
|---|---|
| Random Bit | Binary values in `uint8` |
| Random Byte | Byte values in `uint8` |
| Random Symbol | Integer indices in an appropriate unsigned integer type |
| Text | UTF-8 bytes in `uint8` |

All four sources return NumPy arrays.

The generated arrays are information data, not complex I/Q waveforms.

---

## 10. Connections with Other M1 Tasks

T02 works with other M1 components to generate the information that will eventually become a modulated baseband signal.

| Task | Relationship with T02 |
|---|---|
| T01 — Configuration Manager | Defines source type and source-specific parameters. |
| T02 — Information Source Manager | Generates information data. |
| T03 — Information Processing | Converts source data into binary information and applies configured processing. |
| T04 — Modulation | Maps processed bits into modulation symbols. |
| T05 — I/Q Signal Generation | Generates complex baseband I/Q samples. |
| T06 — Pulse Shaping | Applies the configured pulse-shaping filter. |
| T07 — Ground Truth and Signal Metadata | Generates signal-level labels and metadata. |
| T08 — Signal Analysis | Characterizes generated signals. |

### T02 to T03 data flow

The source output depends on the selected source type.

| T02 source | Data passed to T03 |
|---|---|
| Random Bit | Binary array |
| Random Byte | Byte array |
| Random Symbol | Integer symbol-index array |
| Text | UTF-8 byte array |

T03 is responsible for processing these different representations into the binary information needed by subsequent modulation.

**Important:** T02 does not perform this conversion itself.

---

## 11. Validation and Error Handling

The source implementations validate their input parameters.

### Random Bit Source

- Rejects non-integer bit counts with `TypeError`.
- Rejects zero or negative bit counts with `ValueError`.
- Rejects boolean values as bit counts.

### Random Byte Source

- Rejects non-integer byte counts with `TypeError`.
- Rejects zero or negative byte counts with `ValueError`.
- Rejects boolean values as byte counts.

### Random Symbol Source

- Requires an integer alphabet size.
- Requires an alphabet size of at least two.
- Rejects alphabet sizes exceeding `uint64` capacity.
- Requires a positive integer symbol count.
- Rejects boolean values for integer parameters.

### Text Source

- Requires a string input.
- Rejects empty strings.

### Source Manager

- Requires a string source identifier.
- Rejects unknown source types.
- Rejects invalid registered classes.
- Rejects duplicate registration unless `overwrite=True`.
- Does not allow `BaseSignalSource` itself to be registered.

The T01 configuration validator also checks source-specific configuration parameters before an experiment is accepted.

---

## 12. Testing

The main source test file is:

`tests/test_signal_sources.py`

It contains 21 test functions.

### Random Bit Source tests

- Output shape.
- Output data type.
- Binary value range.
- Reproducibility.

### Random Byte Source tests

- Output shape.
- Output data type.
- Byte value range.
- Reproducibility.

### Random Symbol Source tests

- Output shape.
- Output data type.
- Symbol range.
- Data type selection.
- Reproducibility.
- Invalid alphabet sizes.
- Invalid alphabet data types.

### Text Source tests

- Correct UTF-8 byte conversion.
- ASCII text conversion.
- Unicode text conversion.
- Empty text rejection.
- Non-string input rejection.

### Source Manager tests

- Available source registration.
- Creation of registered sources.
- Unknown source rejection.
- Invalid source identifier rejection.
- Dynamic source registration.
- Duplicate registration rejection.
- Explicit overwrite support.
- Invalid class rejection.

### Configuration and integration tests

Additional T02-related tests are present in:

- `tests/test_configuration.py`
- `tests/test_m1_information_modulation_integration.py`

The integration test checks the four information source types against the four currently supported modulation schemes.

This provides 16 parameter combinations for the source-to-modulation integration test.

**Testing distinction:** These counts describe test functions and parameter combinations found in the source files. They are not a new execution report for the entire project.

---

## 13. Current Limitations

The following points describe the current implementation.

1. Four source types are currently supported.
2. Random sources use NumPy-based generation.
3. Text input is encoded using UTF-8.
4. Text generation processes the complete supplied string.
5. Random symbol generation produces integer indices, not modulation constellation points.
6. All generated source data is represented using NumPy arrays.
7. The abstract `generate(num_samples)` method and the concrete `TextSource.generate()` signature are not fully consistent.
8. The source manager does not automatically construct a source from an entire `M1ExperimentConfig` object; the caller supplies the source identifier and constructor arguments.

### Potential future improvements

These are proposals, not currently implemented features:

- Introduce a consistent source-generation interface.
- Add file-based information sources.
- Add configurable binary and text datasets.
- Support additional information formats.
- Add structured source metadata.
- Add more advanced information-source models.
- Support streaming or chunk-based information generation.
- Improve source configuration and factory integration.
- Add explicit source-specific output metadata.

---

## 14. Research and Technical References

The following references support the software and data-representation concepts used in T02.

### NumPy random generation

1. NumPy Documentation — Random sampling and Generator API.

   https://numpy.org/doc/stable/reference/random/generator.html

2. NumPy Documentation — `Generator.integers()`.

   https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html

### UTF-8 encoding

3. Yergeau, F. *UTF-8, a transformation format of ISO 10646*. RFC 3629, 2003.

   https://www.rfc-editor.org/rfc/rfc3629

### Python abstract classes

4. Python Software Foundation — Abstract Base Classes.

   https://docs.python.org/3/library/abc.html

**Reference scope:** These sources explain the underlying random-generation, byte-representation, text-encoding, and abstract-class concepts. They do not imply that T02 implements a particular research paper or communication protocol.

---

## 15. Source Code Reference

Main implementation:

```text
src/
└── rf_dataset_generator/
    └── signal_sources/
        ├── __init__.py
        ├── base_source.py
        ├── random_bit_source.py
        ├── random_byte_source.py
        ├── random_symbol_source.py
        ├── text_source.py
        └── source_manager.py
```

Tests:

```text
tests/
├── test_signal_sources.py
├── test_configuration.py
└── test_m1_information_modulation_integration.py
```

---

## 16. Summary

T02 provides the information-source layer of the M1 RF signal-generation pipeline.

It supports the generation of random bits, random bytes, random symbol indices, and UTF-8 encoded text.

Its modular architecture separates information generation from information processing and digital modulation.

The generated information data is passed to T03, which prepares it for subsequent modulation.

**Next task:** T03 — Information Processing.
