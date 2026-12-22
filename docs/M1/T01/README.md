# T01 — Configuration Manager

## 1. Overview

T01 (Configuration Manager) is the configuration foundation of the M1 — RF Signal Generation and Dataset Generation module.

It provides a structured way to define, load, and validate RF signal-generation experiments before the signal-generation pipeline begins.

Instead of manually defining experiment parameters throughout the codebase, T01 centralizes them in a configuration object that downstream components can use.

T01 supports:
- Loading experiment configurations from YAML files.
- Loading experiment configurations from Python dictionaries.
- Creating structured configuration objects using Python dataclasses.
- Validating experiment parameters and their compatibility.
- Reporting configuration errors before processing begins.

**Important:** T01 does not generate information bits, modulate signals, generate I/Q samples, or perform signal analysis. Its responsibility is configuration management and validation.

---

## 2. Problem Addressed

An RF signal-generation experiment requires several parameters, including:

- Experiment identification.
- Information source type.
- Modulation scheme.
- Signal-generation settings.
- Pulse-shaping settings.
- Output data type.

Without centralized configuration management, these parameters may be scattered across multiple Python files.

This can lead to:
- Inconsistent experiment settings.
- Invalid parameter combinations.
- Difficult experiment reproduction.
- Unnecessary code modifications when changing experiment parameters.
- Errors occurring later in the signal-generation pipeline.

T01 addresses these problems by providing a standardized configuration structure and validation process.

---

## 3. Responsibilities

T01 is responsible for:

1. Loading experiment configuration data.
2. Converting configuration data into structured Python objects.
3. Checking required and optional configuration sections.
4. Rejecting unknown configuration sections and fields.
5. Validating supported source and modulation types.
6. Checking parameter compatibility.
7. Returning a validated experiment configuration to the application.

T01 does not:
- Generate random bits or bytes.
- Convert text into information bits.
- Perform channel coding or encryption.
- Perform digital modulation.
- Generate I/Q signals.
- Apply pulse shaping.
- Generate ground-truth labels.
- Analyze or modify waveforms.

---

## 4. Architecture and Components

The implementation is located in:

`src/rf_dataset_generator/configuration/`

| File | Responsibility |
|---|---|
| `experiment_config.py` | Defines configuration dataclasses. |
| `config_loader.py` | Loads configuration from dictionaries and YAML files. |
| `config_validator.py` | Validates configuration values and parameter compatibility. |
| `__init__.py` | Exposes the configuration package interface. |

### 4.1 Experiment configuration

The implementation uses Python dataclasses to represent configuration sections.

The main configuration object is:

`M1ExperimentConfig`

It contains the following configuration sections:

| Configuration class | Purpose |
|---|---|
| `ExperimentSettings` | Experiment identification and reproducibility settings. |
| `SourceConfig` | Information source configuration. |
| `ProcessingConfig` | Information-processing configuration. |
| `ModulationConfig` | Modulation scheme selection. |
| `SignalConfig` | Signal-generation parameters. |
| `PulseShapingConfig` | Pulse-shaping configuration. |
| `OutputConfig` | Output data type configuration. |

### 4.2 Configuration loader

The `ConfigLoader` class provides:

- `load_from_dict(data)`
- `load_from_yaml(file_path)`
- `load_and_validate_from_dict(data)`
- `load_and_validate_from_yaml(file_path)`

The loading methods construct the configuration object.

The `load_and_validate_*` methods additionally invoke the configuration validator.

**Important distinction:** Loading alone does not perform the complete semantic validation of experiment parameters.

### 4.3 Configuration validator

The `ConfigValidator` class checks whether the loaded configuration satisfies the supported rules.

It checks:
- Required values.
- Supported source types.
- Supported modulation schemes.
- Processing options.
- Signal parameters.
- Pulse-shaping parameters.
- Output data type.
- Compatibility between selected parameters.

---

## 5. Configuration Loading Workflow

The general workflow is:

```text
             YAML File / Python Dictionary
                         |
                         v
                  ConfigLoader
                         |
                         v
              Configuration Sections
                         |
                         v
              M1ExperimentConfig
                         |
                         v
                 ConfigValidator
                         |
                 +-------+-------+
                 |               |
              Valid           Invalid
                 |               |
                 v               v
          Return Config     Raise ValueError
                 |
                 v
          Downstream M1 Tasks
```

The configuration can be supplied using either a YAML file or a Python dictionary.

---

## 6. Configuration Structure

The current implementation defines seven configuration sections.

### 6.1 Experiment settings

Dataclass: `ExperimentSettings`

| Parameter | Type | Default / Requirement | Description |
|---|---|---|---|
| `experiment_id` | str | Required | Unique experiment identifier. |
| `name` | str | Required | Experiment name. |
| `description` | str | `""` | Experiment description. |
| `random_seed` | Optional[int] | `None` | Random seed for reproducibility. |

Example:

```yaml
experiment:
  experiment_id: EXP_QPSK_001
  name: QPSK Signal Generation
  description: Initial M1 modulation experiment
  random_seed: 42
```

### 6.2 Source configuration

Dataclass: `SourceConfig`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `source_type` | str | Required | Selected information source. |
| `num_bits` | Optional[int] | `None` | Number of input bits. |
| `num_bytes` | Optional[int] | `None` | Number of input bytes. |
| `num_symbols` | Optional[int] | `None` | Number of input symbols. |
| `alphabet_size` | Optional[int] | `None` | Alphabet size for symbol input. |
| `text` | Optional[str] | `None` | Text input. |

Currently supported source types:

- `random_bit`
- `random_byte`
- `random_symbol`
- `text`

The appropriate parameter depends on the selected source type.

For example:

```yaml
source:
  source_type: random_bit
  num_bits: 120
```

### 6.3 Processing configuration

Dataclass: `ProcessingConfig`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `encoding` | str | `binary` | Information encoding. |
| `bit_order` | str | `msb_first` | Bit ordering. |
| `padding_policy` | str | `error` | Policy for incomplete modulation groups. |

Currently supported values:

- Encoding: `binary`
- Bit order: `msb_first`, `lsb_first`
- Padding policy: `error`, `zero_pad`

The padding policy determines how incomplete groups of bits are handled during information processing.

### 6.4 Modulation configuration

Dataclass: `ModulationConfig`

| Parameter | Type | Default / Requirement | Description |
|---|---|---|---|
| `scheme` | str | Required | Selected modulation scheme. |

Currently supported modulation schemes:

| Modulation | Bits per symbol |
|---|---:|
| BPSK | 1 |
| QPSK | 2 |
| 8PSK | 3 |
| 16QAM | 4 |

The number of bits per symbol is determined by:

\[
k = \log_2(M)
\]

Where:

- \(M\) is the modulation order.
- \(k\) is the number of bits represented by one modulation symbol.

### 6.5 Signal configuration

Dataclass: `SignalConfig`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `samples_per_symbol` | int | 4 | Number of samples per modulation symbol. |
| `symbol_rate` | Optional[float] | `None` | Configured symbol rate. |

Example:

```yaml
signal:
  samples_per_symbol: 4
  symbol_rate: null
```

The samples-per-symbol parameter is used by downstream signal-generation and pulse-shaping components.

### 6.6 Pulse-shaping configuration

Dataclass: `PulseShapingConfig`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `enabled` | bool | `True` | Enables or disables pulse shaping. |
| `filter_type` | str | `RRC` | Pulse-shaping filter type. |
| `roll_off` | float | 0.35 | RRC roll-off factor. |
| `span_symbols` | int | 10 | Filter span in symbols. |

The current implementation supports the Root Raised Cosine (RRC) filter.

Example:

```yaml
pulse_shaping:
  enabled: true
  filter_type: RRC
  roll_off: 0.35
  span_symbols: 10
```

The roll-off factor is constrained to:

\[
0 \leq \alpha \leq 1
\]

Where \(\alpha\) represents the RRC roll-off factor.

### 6.7 Output configuration

Dataclass: `OutputConfig`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dtype` | str | `complex64` | Output data type. |

The current validator supports:

`complex64`

This is intended for complex-valued I/Q signal data generated by downstream components.

---

## 7. Mathematical Foundations and Parameter Compatibility

T01 does not implement signal-processing equations. However, it validates certain parameter relationships required by downstream processing.

### 7.1 Bits per modulation symbol

For an M-ary digital modulation scheme:

\[
k = \log_2(M)
\]

Examples:

| Modulation | \(M\) | \(k\) |
|---|---:|---:|
| BPSK | 2 | 1 |
| QPSK | 4 | 2 |
| 8PSK | 8 | 3 |
| 16QAM | 16 | 4 |

### 7.2 Bit-count compatibility

When the padding policy is `error`, the random-bit input must satisfy:

\[
N_b \bmod k = 0
\]

Where:

- \(N_b\) is the input bit count.
- \(k\) is the number of bits per modulation symbol.
- `mod` represents the modulo operation.

**Example: QPSK**

For QPSK:

\[
k = \log_2(4) = 2
\]

If the input bit count is:

\[
N_b = 120
\]

Then:

\[
120 \bmod 2 = 0
\]

Therefore, the input bit count is valid under the `error` padding policy.

**Example: 8PSK**

For 8PSK:

\[
k = \log_2(8) = 3
\]

If the input bit count is:

\[
N_b = 127
\]

Then:

\[
127 \bmod 3 = 1
\]

Therefore, the input bit count is not valid under the `error` padding policy.

The implementation also supports `zero_pad`, which allows a non-divisible random-bit count to proceed to the information-processing stage.

**Scope note:** This particular divisibility check is implemented for the `random_bit` source. The validator does not apply the same check to every source type.

### 7.3 RRC filter parameter compatibility

The current implementation checks the compatibility of `span_symbols` and `samples_per_symbol`.

The number of filter taps is:

\[
N_{\text{taps}} = S L + 1
\]

Where:

- \(S\) is the filter span in symbols.
- \(L\) is the samples per symbol.

The group delay for a symmetric linear-phase FIR filter is:

\[
D = \frac{N_{\text{taps}}-1}{2}
\]

Substituting the tap-count expression:

\[
D = \frac{SL}{2}
\]

The current implementation requires:

\[
(S \times L) \bmod 2 = 0
\]

This ensures an integer-valued group delay for the selected filter configuration.

**Example:**

\[
S = 10,\qquad L = 4
\]

Therefore:

\[
N_{\text{taps}} = (10 \times 4)+1 = 41
\]

And:

\[
D = \frac{41-1}{2} = 20
\]

The filter has 41 taps and a group delay of 20 samples.

**Important:** This parity condition describes the current implementation's constraint. It should not be interpreted as a universal restriction on all RRC filter implementations.

---

## 8. Example Experiment Configuration

The following example represents the current QPSK experiment configuration.

```yaml
experiment:
  experiment_id: EXP_QPSK_001
  name: QPSK Signal Generation
  description: Initial M1 modulation experiment
  random_seed: 42

source:
  source_type: random_bit
  num_bits: 120

processing:
  encoding: binary
  bit_order: msb_first
  padding_policy: error

modulation:
  scheme: QPSK

signal:
  samples_per_symbol: 4
  symbol_rate: null

pulse_shaping:
  enabled: true
  filter_type: RRC
  roll_off: 0.35
  span_symbols: 10

output:
  dtype: complex64
```

### Loading and validating the configuration

Example Python usage:

```python
from rf_dataset_generator.configuration import ConfigLoader

loader = ConfigLoader()

config = loader.load_and_validate_from_yaml(
    "configs/experiments/qpsk_initial.yaml"
)

print(config)
```

The returned object is an `M1ExperimentConfig` containing the validated configuration sections.

The example illustrates the intended interface; it is not a claim that the code was executed as part of preparing this document.

---

## 9. Inputs and Outputs

### Inputs

T01 accepts:

| Input | Description |
|---|---|
| YAML file path | Path to an experiment configuration file. |
| Python dictionary | Configuration data supplied programmatically. |

### Outputs

T01 returns:

`M1ExperimentConfig`

The object contains:

- Experiment settings.
- Source settings.
- Processing settings.
- Modulation settings.
- Signal settings.
- Pulse-shaping settings.
- Output settings.

### Error handling

The current implementation uses exceptions for invalid input and configuration conditions.

| Condition | Expected error |
|---|---|
| Configuration file does not exist | `FileNotFoundError` |
| Path exists but is not a file | `ValueError` |
| Invalid YAML syntax | `ValueError` |
| Empty YAML document | `ValueError` |
| Unknown configuration section | `ValueError` |
| Missing required section | `ValueError` |
| Invalid section structure | `TypeError` |
| Unknown configuration field | `ValueError` |
| Invalid parameter combination | `ValueError` |

The validator collects semantic validation errors and reports them together through a `ValueError`.

---

## 10. Connections with Other M1 Tasks

T01 provides experiment settings that other M1 components can use.

| Task | Relationship with T01 |
|---|---|
| T01 — Configuration Manager | Defines and validates experiment settings. |
| T02 — Information Source Manager | Uses source configuration to determine the information source. |
| T03 — Information Processing | Uses processing settings and information-source parameters. |
| T04 — Modulation | Uses the selected modulation scheme. |
| T05 — I/Q Signal Generation | Uses modulation and signal-generation settings. |
| T06 — Pulse Shaping | Uses pulse-shaping settings. |
| T07 — Ground Truth and Signal Metadata | Experiment configuration can provide context for metadata generation. |
| T08 — Signal Analysis | Experiment configuration can provide context for signal analysis. |

The table describes the logical relationship between experiment configuration and downstream tasks. It does not mean that T01 directly invokes every task.

---

## 11. Validation Strategy

The validator performs checks across the following areas:

1. Experiment identification and random seed.
2. Supported information source types.
3. Source-specific parameter requirements.
4. Processing configuration.
5. Supported modulation schemes.
6. Bit-count compatibility for random-bit input.
7. Samples-per-symbol and symbol-rate constraints.
8. Pulse-shaping configuration.
9. RRC parameter compatibility.
10. Output data type.

The validator also checks that certain fields are not supplied when they are inapplicable to the selected source type.

---

## 12. Testing

The primary test file is:

`tests/test_configuration.py`

It contains 22 test functions in total.

- 20 core T01 configuration tests.
- 2 additional tests explicitly marked for T02 source-configuration coverage.

The core T01 tests cover:

- Dictionary configuration loading.
- YAML configuration loading.
- YAML and dictionary equivalence.
- Optional configuration defaults.
- Missing and unknown sections.
- Unknown fields.
- Missing and empty YAML files.
- Supported modulation schemes.
- Unsupported modulation schemes.
- Bit-count compatibility.
- Invalid samples-per-symbol values.
- Invalid RRC roll-off values.
- Incompatible RRC parameters.
- Unsupported source types.
- Invalid output data types.
- Combined loading and validation.

The two T02-marked tests cover supported and invalid source configurations.

**Testing distinction:** The number above refers to test functions, not necessarily the total number of pytest cases after parameterization.

---

## 13. Verification Status

The project-level verification information reported by the developer is:

| Item | Reported status |
|---|---|
| M1 tasks T01–T08 | Implemented |
| Full project test suite | 427 tests passed |
| Latest known commit | `019c04e799fea42c628069623c9b353b098ba95e` |

These are project-level results reported by the developer. They are not a separate execution of the T01 test suite during preparation of this README.

---

## 14. Research and Technical References

The following sources support the technical concepts used in T01.

### Configuration and software implementation

1. YAML Language Development Team. *YAML Ain't Markup Language (YAML) Version 1.2.2*. 2021.  
   https://yaml.org/spec/1.2.2/

2. PyYAML Documentation.  
   https://pyyaml.org/wiki/PyYAMLDocumentation

3. Python Software Foundation. *Python Dataclasses Documentation*.  
   https://docs.python.org/3.13/library/dataclasses.html

### Digital modulation

4. Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.

This textbook provides foundational material on digital modulation, modulation order, and constellation-based communication systems.

### Digital signal processing

5. Proakis, J. G., and Manolakis, D. G. *Digital Signal Processing: Principles, Algorithms, and Applications*, 4th Edition. Pearson, 2007.

This reference provides foundational material on digital filtering and discrete-time signal processing.

**Reference scope:** These sources support the underlying technical concepts. They should not be interpreted as claiming that the T01 implementation directly reproduces a particular research paper or algorithm.

---

## 15. Current Limitations

The following limitations describe the current implementation and potential areas for future improvement.

1. The currently supported modulation schemes are limited to BPSK, QPSK, 8PSK, and 16QAM.
2. The currently supported information-source types are random bits, random bytes, random symbols, and text.
3. The output data type is currently restricted to `complex64`.
4. The processing encoding is currently restricted to `binary`.
5. The current pulse-shaping configuration supports RRC.
6. Configuration dataclasses are mutable.
7. Loading-only methods do not perform complete semantic validation.
8. Type annotations do not automatically enforce runtime type validation.

### Potential future improvements

These are proposals, not currently implemented features:

- Add more modulation schemes.
- Support additional information-source types.
- Support more output data types.
- Add more pulse-shaping filter options.
- Introduce configuration versioning.
- Improve configuration documentation and schema generation.
- Add stricter runtime type validation.
- Support more advanced experiment reproducibility metadata.

---

## 16. Source Code Reference

Main implementation:

```text
src/
└── rf_dataset_generator/
    └── configuration/
        ├── __init__.py
        ├── experiment_config.py
        ├── config_loader.py
        └── config_validator.py
```

Configuration examples:

```text
configs/
└── experiments/
    ├── bpsk_initial.yaml
    ├── qpsk_initial.yaml
    ├── 8psk_initial.yaml
    └── 16qam_initial.yaml
```

Tests:

```text
tests/
└── test_configuration.py
```

---

## 17. Summary

T01 provides the configuration foundation for the M1 RF signal-generation pipeline.

It allows an experiment to be described using structured configuration data, loaded from YAML or Python dictionaries, and validated before downstream processing begins.

Its main contribution is to ensure that downstream M1 tasks receive a consistent experiment configuration rather than relying on scattered or manually defined parameters.

**Next task:** T02 — Information Source Manager.
