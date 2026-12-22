# T07 — Ground Truth and Signal Metadata

## 1. Overview

T07 (Ground Truth and Signal Metadata) generates structured information describing each complete signal produced by the M1 signal-generation pipeline.

It records two important categories of information:

1. **Ground truth:** Known labels and identifiers associated with the generated signal, such as modulation type and modulation class ID.
2. **Signal metadata:** Properties and measurements of the actual complex baseband I/Q waveform, such as sample count, data type, sample rate, average power, and channel-processing status.

T07 also combines this information with processing metadata and generation information to create one complete signal-level metadata record.

The main implementation components are:

- `GroundTruthGenerator`
- `SignalMetadata`
- `MetadataGenerator`

**Important:** T07 describes the signal and its generation. It does not modify the I/Q waveform.

---

## 2. Problem Addressed

A generated I/Q waveform alone is not sufficient for building a reliable machine-learning dataset.

For example, consider a generated QPSK waveform.

The waveform contains complex-valued samples, but an ML training pipeline also needs to know:

- Which modulation generated the signal?
- What class ID represents that modulation?
- How many information bits were used?
- How many modulation symbols were generated?
- Which experiment produced the signal?
- What is the signal's sample count and data type?
- Was pulse shaping applied?
- Were channel effects applied?
- What processing configuration was used?
- Which random seed was used?

T07 records these details in a structured format.

This makes it possible for later tasks to associate a waveform with its known properties and use those properties for dataset creation, validation, training, and evaluation.

---

## 3. Responsibilities

T07 is responsible for:

1. Generating signal-level ground-truth labels.
2. Assigning modulation class IDs.
3. Recording signal and experiment identifiers.
4. Recording the source type and generation counts.
5. Measuring properties of the actual complex I/Q waveform.
6. Recording samples per symbol, symbol rate, and sample rate when available.
7. Recording pulse-shaping configuration information.
8. Recording channel-condition status.
9. Combining T03 processing metadata with signal metadata.
10. Recording random seed and generation history.
11. Producing one structured metadata record for a complete signal.

T07 does not:

- Generate information bits.
- Perform information processing.
- Perform modulation.
- Generate I/Q samples.
- Apply pulse shaping.
- Apply channel impairments.
- Perform signal classification.
- Generate dataset windows.
- Split data into training, validation, and test sets.
- Modify the supplied I/Q waveform.

---

## 4. Architecture and Components

The implementation is located in:

`src/rf_dataset_generator/signal_metadata/`

| File | Component | Responsibility |
|---|---|---|
| `ground_truth.py` | `GroundTruthGenerator` | Generates signal-level ground truth and modulation class IDs. |
| `signal_metadata.py` | `SignalMetadata` | Measures the actual I/Q waveform and records signal-generation conditions. |
| `metadata_generator.py` | `MetadataGenerator` | Combines ground truth, signal metadata, processing metadata, and generation information. |
| `__init__.py` | Package interface | Exposes the three T07 components. |

### 4.1 GroundTruthGenerator

`GroundTruthGenerator` creates the known labels and identifiers associated with a generated signal.

Default modulation mapping:

| Modulation | Class ID |
|---|---:|
| BPSK | 0 |
| QPSK | 1 |
| 8PSK | 2 |
| 16QAM | 3 |

Constructor:

```python
generator = GroundTruthGenerator()
```

The default mapping can be replaced with a custom mapping:

```python
generator = GroundTruthGenerator(
    modulation_mapping={
        "BPSK": 0,
        "QPSK": 1,
        "8PSK": 2,
        "16QAM": 3,
    }
)
```

Main method:

```python
ground_truth = generator.generate(
    modulation="QPSK",
    signal_id="EXP001_QPSK_000001",
    experiment_id="EXP001",
    source_type="random_bit",
    number_of_input_bits=120,
    number_of_symbols=60,
)
```

The output includes:

- `signal_id`
- `experiment_id`
- `modulation`
- `modulation_id`
- `source_type`
- `number_of_input_bits`
- `number_of_symbols`

The mapping can be retrieved using:

```python
mapping = generator.get_class_mapping()
```

This method returns a copy of the modulation-to-class-ID mapping.

### 4.2 SignalMetadata

`SignalMetadata` generates descriptive metadata from the actual complex baseband I/Q waveform.

Constructor:

```python
signal_metadata_generator = SignalMetadata()
```

Main method:

```python
signal_metadata = signal_metadata_generator.generate(
    iq_samples=iq_samples,
    samples_per_symbol=4,
    symbol_rate=1_000_000,
    pulse_shaping={
        "enabled": True,
        "filter_type": "RRC",
    },
)
```

The component:

1. Validates the supplied I/Q array.
2. Checks the samples-per-symbol value.
3. Calculates the sample rate if the symbol rate is provided.
4. Uses `IQSignalAnalyzer` to measure waveform characteristics.
5. Records pulse-shaping information.
6. Records channel-condition information.
7. Returns a structured signal-metadata dictionary.

It does not change the input waveform.

### 4.3 MetadataGenerator

`MetadataGenerator` combines the outputs of the other T07 components.

Constructor:

```python
metadata_generator = MetadataGenerator()
```

Main method:

```python
record = metadata_generator.generate(
    ground_truth=ground_truth,
    signal_metadata=signal_metadata,
    processing_metadata=processing_metadata,
    random_seed=42,
    generation_history=[
        "T02",
        "T03",
        "T04",
        "T05",
        "T06",
        "T07",
    ],
)
```

The output is a complete signal-level metadata record.

It supports processing metadata supplied either as a dictionary or as a dataclass instance. T03's `ProcessingMetadata` dataclass is supported.

---

## 5. Ground Truth Fundamentals

### 5.1 What is ground truth?

Ground truth is the known correct information associated with a data sample or signal.

In supervised machine learning, ground-truth labels are used as target values during training and as reference labels during evaluation.

For example, if a waveform was generated using QPSK, its known modulation label is QPSK.

The model later receives an I/Q waveform and attempts to predict its modulation class.

The known label is used to check whether the prediction is correct.

### 5.2 Modulation class mapping

The current implementation uses the following default mapping:

| Modulation | Class ID | ML label |
|---|---:|---|
| BPSK | 0 | 0 |
| QPSK | 1 | 1 |
| 8PSK | 2 | 2 |
| 16QAM | 3 | 3 |

For example:

```python
{
    "modulation": "QPSK",
    "modulation_id": 1
}
```

The human-readable label is `QPSK`, while the numerical class ID is `1`.

A machine-learning model can use the numerical ID as its classification target.

**Important:** The class IDs are identifiers, not numerical measures of modulation complexity or similarity.

### 5.3 Why use a configurable mapping?

Different datasets and ML frameworks may use different class-index conventions.

For example, one dataset might assign QPSK class ID 0, while another assigns it class ID 1.

A configurable mapping makes the label convention explicit.

For reproducible experiments, the same mapping should be retained across the corresponding training, validation, and test datasets.

---

## 6. Signal Identifiers

T07 records two identifiers.

### 6.1 Signal ID

A signal ID identifies one generated signal.

Example:

```text
EXP001_QPSK_000001
EXP001_QPSK_000002
EXP001_QPSK_000003
```

Each generated signal should receive its own unique identifier.

### 6.2 Experiment ID

An experiment ID identifies the experiment configuration or experiment run associated with the generated signal.

Example:

```text
EXP001
```

Multiple generated signals can belong to the same experiment.

### 6.3 Why are both identifiers important?

Suppose an experiment generates 1,000 QPSK signals.

The experiment ID identifies the common experiment, while the signal ID identifies each individual generated waveform.

This distinction becomes useful when tracking:

- Signal generation.
- Dataset preparation.
- Dataset splitting.
- Reproducibility.
- Debugging.
- Experiment comparisons.

**Implementation note:** The current generator validates that these identifiers are non-empty strings. It does not maintain a global registry to guarantee uniqueness across different generation calls.

---

## 7. Signal Metadata Fundamentals

Ground truth describes what the generated signal is supposed to represent.

Signal metadata describes the actual waveform and the conditions recorded by the generation pipeline.

### 7.1 Complex baseband representation

T07 expects a one-dimensional complex-valued I/Q array.

A complex sample can be written as:

$$
x[n]=I[n]+jQ[n]
$$

Where:

- $I[n]$ is the in-phase component.
- $Q[n]$ is the quadrature component.
- $j=\sqrt{-1}$.

For example:

```python
iq_samples = np.array(
    [
        1 + 1j,
        -1 + 1j,
        -1 - 1j,
        1 - 1j,
    ],
    dtype=np.complex64,
)
```

T07 analyzes this supplied waveform without changing its samples.

### 7.2 Sample count

The sample count is:

$$
N=\text{len}(x)
$$

For the four-sample example:

$$
N=4
$$

The metadata records:

```python
{
    "sample_count": 4
}
```

### 7.3 Data type

The metadata records the NumPy data type of the supplied I/Q waveform.

Example:

```python
{
    "dtype": "complex64"
}
```

This is useful because downstream processing and ML systems need to know the numerical representation of the signal.

### 7.4 Samples per symbol

Samples per symbol is represented by:

$$
L
$$

For example:

$$
L=4
$$

means four discrete-time samples are used per modulation symbol in the configured signal-generation pipeline.

### 7.5 Symbol rate and sample rate

If the symbol rate is provided, T07 calculates the sample rate using:

$$
F_s=L R_s
$$

Where:

- $F_s$ is the sample rate in samples per second.
- $L$ is samples per symbol.
- $R_s$ is symbol rate in symbols per second.

Example:

$$
L=4
$$

$$
R_s=1,000,000 \text{ symbols/second}
$$

Therefore:

$$
F_s=4\times1,000,000
$$

$$
F_s=4,000,000 \text{ samples/second}
$$

The metadata records:

```python
{
    "samples_per_symbol": 4,
    "symbol_rate": 1000000.0,
    "sample_rate": 4000000.0
}
```

If symbol rate is not provided, both `symbol_rate` and `sample_rate` remain `None`.

**Important:** T07 calculates the sample rate from the supplied symbol rate and samples-per-symbol value. It does not independently estimate the sample rate from the waveform.

---

## 8. Waveform Measurements

`SignalMetadata` uses the existing `IQSignalAnalyzer` to calculate waveform measurements.

The resulting measurements are stored under:

```python
"waveform_metrics"
```

### 8.1 Average power

For complex baseband samples:

$$
P_{\text{avg}}=
\frac{1}{N}
\sum_{n=0}^{N-1}|x[n]|^2
$$

Since:

$$
|x[n]|^2=I[n]^2+Q[n]^2
$$

Average power is calculated from the squared magnitude of the complex samples.

### 8.2 RMS amplitude

The root mean square amplitude is:

$$
A_{\text{RMS}}=
\sqrt{
\frac{1}{N}
\sum_{n=0}^{N-1}|x[n]|^2
}
$$

Equivalently:

$$
A_{\text{RMS}}=\sqrt{P_{\text{avg}}}
$$

### 8.3 Peak amplitude

Peak amplitude is:

$$
A_{\text{peak}}=
\max_n |x[n]|
$$

### 8.4 Peak-to-average power ratio

PAPR is:

$$
\text{PAPR}=
\frac{P_{\text{peak}}}{P_{\text{avg}}}
$$

In decibels:

$$
\text{PAPR}_{dB}=
10\log_{10}
\left(
\frac{P_{\text{peak}}}{P_{\text{avg}}}
\right)
$$

The analyzer also calculates:

- I-component mean.
- Q-component mean.
- Sample count.

If average power is zero, the existing analyzer returns PAPR as 0.

### 8.5 Numerical example

Consider:

```python
iq_samples = np.array(
    [
        1 + 1j,
        -1 + 1j,
        -1 - 1j,
        1 - 1j,
    ],
    dtype=np.complex64,
)
```

Each sample has squared magnitude:

$$
|1+j|^2=1^2+1^2=2
$$

All four samples have the same power.

Therefore:

$$
P_{\text{avg}}=2
$$

RMS amplitude:

$$
A_{\text{RMS}}=\sqrt{2}\approx1.4142
$$

Peak amplitude:

$$
A_{\text{peak}}=\sqrt{2}
$$

PAPR:

$$
\text{PAPR}_{dB}=
10\log_{10}\left(\frac{2}{2}\right)=0\text{ dB}
$$

These measurements are calculated from the actual supplied waveform, not inferred from the modulation label.

---

## 9. Pulse-Shaping Metadata

T07 can record pulse-shaping information supplied by the caller.

Example:

```python
pulse_shaping = {
    "enabled": True,
    "filter_type": "RRC",
    "roll_off": 0.35,
    "samples_per_symbol": 4,
    "span_symbols": 10,
}
```

The current implementation requires the `enabled` field to be present and Boolean when a pulse-shaping dictionary is supplied.

If no pulse-shaping dictionary is provided, the metadata defaults to:

```python
{
    "status": "unknown"
}
```

**Important:** T07 records the supplied pulse-shaping configuration. It does not independently inspect the waveform to prove that the filter was applied.

For accurate records, the caller should supply the actual configuration returned by the pulse-shaping stage.

---

## 10. Channel-Condition Metadata

Channel-condition metadata describes which channel effects were applied during signal generation.

The current implementation supports these status values:

- `applied`
- `not_applied`
- `unknown`

The default channel-condition record is:

```python
{
    "awgn": "not_applied",
    "target_snr_db": None,
    "measured_snr_db": None,
    "multipath": "not_applied",
    "fading": "not_applied",
    "frequency_offset": "not_applied",
    "phase_offset": "not_applied",
    "timing_offset": "not_applied",
}
```

### 10.1 AWGN

AWGN stands for Additive White Gaussian Noise.

If AWGN is applied, the caller can record:

- AWGN status.
- Target SNR.
- Measured SNR.

Example:

```python
{
    "awgn": "applied",
    "target_snr_db": 10.0,
    "measured_snr_db": 9.98
}
```

If AWGN is marked `not_applied`, the current implementation rejects non-`None` target or measured SNR values.

### 10.2 Multipath

Multipath status records whether multipath channel effects were applied.

### 10.3 Fading

Fading status records whether fading effects were applied.

### 10.4 Frequency offset

Frequency-offset status records whether a frequency offset was applied.

### 10.5 Phase offset

Phase-offset status records whether a phase offset was applied.

### 10.6 Timing offset

Timing-offset status records whether a timing offset was applied.

**Important:** These fields record caller-supplied processing information. T07 does not itself add noise, apply fading, estimate offsets, or determine whether those effects are present.

---

## 11. Combining the Metadata

`MetadataGenerator` combines the information produced by the other T07 components.

The final record has the following top-level structure:

```python
{
    "schema_version": "1.0",
    "signal_id": "...",
    "experiment_id": "...",
    "ground_truth": {...},
    "signal_metadata": {...},
    "processing_metadata": {...},
    "generation": {
        "random_seed": ...,
        "history": [...]
    }
}
```

### 11.1 Schema version

The current implementation assigns:

```python
"schema_version": "1.0"
```

This identifies the metadata-record schema version used by the implementation.

### 11.2 Ground truth

The `ground_truth` section contains:

- Modulation name.
- Modulation class ID.
- Source type.
- Number of input bits.
- Number of modulation symbols.

The signal and experiment identifiers are placed at the top level of the final record rather than duplicated inside the ground-truth section.

### 11.3 Signal metadata

The `signal_metadata` section contains:

- Representation.
- Generation stage.
- Sample count.
- Data type.
- Samples per symbol.
- Symbol rate.
- Sample rate.
- Waveform measurements.
- Pulse-shaping information.
- Channel conditions.

### 11.4 Processing metadata

The `processing_metadata` section can contain T03's processing information.

For example:

- Source type.
- Original input length.
- Original input data type.
- Encoding.
- Bit order.
- Padding policy.
- Modulation scheme.
- Bits per symbol.
- Original bit count.
- Padding bits.
- Final bit count.

It can be supplied as a dictionary or a dataclass instance.

If it is omitted, the final record contains:

```python
"processing_metadata": None
```

### 11.5 Generation information

The `generation` section records:

- Random seed.
- Ordered generation history.

Example:

```python
{
    "random_seed": 42,
    "history": [
        "T02: Information source generation",
        "T03: Information processing",
        "T04: Digital modulation",
        "T05: I/Q generation and upsampling",
        "T06: Pulse shaping",
        "T07: Ground truth and metadata generation"
    ]
}
```

If generation history is omitted, it defaults to an empty list.

If the random seed is omitted, it remains `None`.

---

## 12. Complete Numerical Example

Consider one QPSK signal generated through the M1 pipeline.

### Step 1 — Information generation

Suppose T02 generates 120 information bits.

$$
N_{\text{bits}}=120
$$

### Step 2 — Information processing

T03 processes the bits.

For QPSK:

$$
k=2 \text{ bits/symbol}
$$

Therefore:

$$
N_{\text{symbols}}=
\frac{120}{2}=60
$$

### Step 3 — Modulation

T04 maps the 120 bits into 60 QPSK complex symbols.

### Step 4 — I/Q generation

Configure:

$$
L=4
$$

T05 produces:

$$
N_{\text{upsampled}}=60\times4=240
$$

### Step 5 — Pulse shaping

Assume the RRC filter has:

- Span: 10 symbols.
- SPS: 4.
- Filter length: 41 taps.

T06 performs full convolution:

$$
N_{\text{final}}=240+41-1
$$

$$
N_{\text{final}}=280
$$

### Step 6 — Ground truth

T07 records:

```python
{
    "signal_id": "EXP001_QPSK_000001",
    "experiment_id": "EXP001",
    "modulation": "QPSK",
    "modulation_id": 1,
    "source_type": "random_bit",
    "number_of_input_bits": 120,
    "number_of_symbols": 60
}
```

### Step 7 — Signal metadata

Suppose the symbol rate is 1 Msymbol/s.

$$
F_s=4\times1,000,000
$$

$$
F_s=4,000,000 \text{ samples/second}
$$

T07 measures the actual 280-sample waveform and records its measurements and configuration.

### Step 8 — Complete metadata record

The final record combines:

- Signal identifiers.
- QPSK ground truth.
- Waveform measurements.
- Pulse-shaping configuration.
- Channel-condition information.
- T03 processing metadata.
- Random seed.
- Generation history.

This record describes the generated signal and its origin.

**Note:** The example uses the same expected symbol and sample counts as the repository's T07 integration test.

---

## 13. Inputs and Outputs

### 13.1 GroundTruthGenerator

Inputs:

| Parameter | Description |
|---|---|
| `modulation` | Modulation name present in the configured mapping. |
| `signal_id` | Non-empty signal identifier. |
| `experiment_id` | Non-empty experiment identifier. |
| `source_type` | Non-empty source-type string. |
| `number_of_input_bits` | Non-negative integer. |
| `number_of_symbols` | Non-negative integer. |

Output:

A dictionary containing the signal identifiers, modulation label, class ID, source type, and generation counts.

### 13.2 SignalMetadata

Inputs:

| Parameter | Description |
|---|---|
| `iq_samples` | One-dimensional, non-empty, finite complex I/Q array. |
| `samples_per_symbol` | Positive integer. |
| `symbol_rate` | Optional positive finite number. |
| `pulse_shaping` | Optional pulse-shaping dictionary. |
| `channel_conditions` | Optional channel-condition dictionary. |
| `generation_stage` | Non-empty string; default is `pulse_shaped_baseband`. |

Output:

A dictionary containing waveform properties, calculated measurements, and supplied generation-condition metadata.

### 13.3 MetadataGenerator

Inputs:

| Parameter | Description |
|---|---|
| `ground_truth` | Ground-truth dictionary with required fields. |
| `signal_metadata` | Signal-metadata dictionary with required fields. |
| `processing_metadata` | Optional dictionary or dataclass instance. |
| `random_seed` | Optional non-negative integer or `None`. |
| `generation_history` | Optional list of non-empty strings. |

Output:

One complete signal-level metadata dictionary with schema version `1.0`.

---

## 14. Validation and Error Handling

### 14.1 Ground-truth validation

The implementation checks:

- Modulation mapping must be a non-empty dictionary.
- Modulation names must be non-empty strings.
- Modulation IDs must be unique non-negative integers.
- Boolean values are rejected as class IDs.
- Signal and experiment identifiers must be non-empty strings.
- Source type and modulation must be non-empty strings.
- Input-bit and symbol counts must be non-negative integers.
- Requested modulation must exist in the mapping.

### 14.2 Signal-metadata validation

The implementation checks:

- I/Q samples must be one-dimensional.
- I/Q samples cannot be empty.
- Samples must be complex-valued.
- All samples must be finite.
- Samples per symbol must be a positive integer.
- Symbol rate, when supplied, must be positive and finite.
- Generation stage must be a non-empty string.
- Pulse-shaping information must be a dictionary when supplied.
- A supplied pulse-shaping dictionary must contain a Boolean `enabled` field.
- Channel-condition information must be a dictionary when supplied.
- Channel status values must be one of the supported statuses.
- SNR values must be finite numbers or `None`.
- SNR values cannot be supplied when AWGN is marked `not_applied`.

### 14.3 Metadata-generator validation

The implementation checks:

- Ground truth must be a dictionary.
- Signal metadata must be a dictionary.
- Required ground-truth fields must be present.
- Required signal-metadata fields must be present.
- Processing metadata must be a dictionary, dataclass instance, or `None`.
- Random seed must be a non-negative integer or `None`.
- Generation history must be a list of non-empty strings.

The generator copies the input dictionaries rather than modifying them.

**Current validation limitation:** `MetadataGenerator` checks required fields and basic input types, but it does not fully revalidate every nested field or verify that all values agree with one another. For example, it does not independently prove that the number of symbols matches the bit count and modulation order.

---

## 15. Connections with Other M1 Tasks

| Task | Relationship with T07 |
|---|---|
| T01 — Configuration Manager | Supplies experiment configuration and generation parameters. |
| T02 — Information Source Manager | Provides the source type and initial information data. |
| T03 — Information Processing | Provides processing metadata, bit counts, padding information, and modulation configuration. |
| T04 — Modulation | Establishes the modulation scheme and number of generated symbols. |
| T05 — I/Q Signal Generation | Produces the upsampled complex baseband I/Q waveform. |
| T06 — Pulse Shaping | Provides the pulse-shaped waveform and filter configuration. |
| T07 — Ground Truth and Signal Metadata | Records labels, identifiers, waveform measurements, and generation information. |
| T08 — Signal Analysis and Characterization | Provides broader signal characterization and analysis. |

### T02 → T07 data flow

T02 provides the source type and generated information.

### T03 → T07 data flow

T03 provides processing information, including original bit count, padding, encoding, and modulation-related details.

### T04 → T07 data flow

T04 establishes the modulation type and generates the modulation symbols. T07 records the known modulation label and symbol count.

### T05 and T06 → T07 data flow

T05 and T06 generate the actual complex I/Q waveform. T07 receives that waveform and measures it.

### T07 → downstream dataset processing

T07 produces a signal-level record that can accompany the generated waveform into subsequent dataset-preparation stages.

---

## 16. Signal-Level Metadata versus Window-Level Labels

An important distinction for the future ML dataset pipeline is the difference between signal-level metadata and window-level labels.

### Signal-level metadata

T07 describes one complete generated signal.

Example:

```text
Signal ID: EXP001_QPSK_000001
Modulation: QPSK
Modulation ID: 1
Number of symbols: 60
Sample count: 280
```

### Window-level dataset records

A later dataset-preparation stage can divide the waveform into smaller windows.

For example, if the waveform is segmented into 128-sample windows with a 64-sample shift, each window can be associated with the parent signal's label and identifier.

Conceptually:

```text
Complete QPSK signal
        |
        v
T07 signal-level metadata
        |
        v
Dataset preparation
        |
        +---- Window 1 (128 samples) -> QPSK, class 1
        |
        +---- Window 2 (128 samples) -> QPSK, class 1
        |
        +---- Window 3 (128 samples) -> QPSK, class 1
```

The windowing operation is not performed by T07.

The later dataset-preparation stage must preserve the relationship between each window and its source signal.

This relationship is especially important when splitting data into training, validation, and test sets. Windows originating from the same source signal should not accidentally be distributed across different splits when the evaluation design requires source-level separation.

---

## 17. Testing

The primary T07 unit-test file is:

`tests/test_signal_metadata.py`

It covers:

**Ground truth:**
- Ground-truth generation.
- All four supported modulation classes.
- Modulation class IDs.
- Unsupported modulation rejection.
- Invalid identifiers.
- Invalid modulation mappings.

**Signal metadata:**
- Measurements from the actual waveform.
- Waveform immutability.
- Sample-rate calculation.
- Unknown sample-rate behavior.
- Default clean-channel conditions.
- SNR validation.
- Invalid channel status.
- Real-valued, empty, multidimensional, and non-finite waveform rejection.
- Invalid samples-per-symbol rejection.

**Metadata generation:**
- Combining ground truth and signal metadata.
- Processing dataclass conversion.
- Missing required-field rejection.
- Invalid random seed rejection.
- Invalid generation-history rejection.
- Input immutability.

The integration test file is:

`tests/test_m1_t07_integration.py`

It checks the complete M1 pipeline through T07 for:

- BPSK.
- QPSK.
- 8PSK.
- 16QAM.

The integration test verifies:

- Expected symbol counts.
- Expected final waveform sample counts.
- Modulation labels and class IDs.
- Signal metadata sample count and data type.
- Processing metadata.
- Random seed.
- Default channel-condition information.
- Positive waveform average power.
- No modification of the final I/Q waveform by T07.

**Testing distinction:** The source and test files were inspected in the repository. This documentation does not claim a new test execution.

---

## 18. Current Limitations

The following points describe the current implementation.

1. The default modulation mapping contains four classes: BPSK, QPSK, 8PSK, and 16QAM.
2. Custom modulation mappings are supported, but the generator does not automatically synchronize them with the modulation manager.
3. Signal IDs are validated as non-empty strings, but global uniqueness is not enforced.
4. Ground-truth generation does not independently verify that bit count, modulation order, and symbol count are mathematically consistent.
5. Sample rate is calculated from the supplied symbol rate and samples per symbol. It is not estimated from the waveform.
6. Pulse-shaping information is supplied by the caller and is not independently detected.
7. Channel-condition information is supplied by the caller and is not independently inferred from the waveform.
8. The default channel-condition values indicate that the effects were not applied.
9. The metadata schema version is currently fixed at `1.0`.
10. MetadataGenerator performs required-field validation but does not perform complete cross-field consistency validation.
11. The current component creates signal-level metadata. It does not create window-level dataset records.
12. The current metadata structure is a project-specific Python dictionary; it is not itself a complete SigMF recording or a validated SigMF metadata file.

### Potential future improvements

These are proposals, not currently implemented features:

- Add a dedicated metadata schema and version migration strategy.
- Add strict cross-field validation.
- Enforce unique signal IDs within an experiment.
- Preserve the exact experiment configuration used to generate each signal.
- Record channel parameters, not only applied/not-applied status.
- Record the random seed used by individual stochastic processing stages.
- Add metadata serialization and deserialization.
- Add SigMF-compatible export where appropriate.
- Add parent-signal references to future window-level dataset records.
- Add explicit provenance and transformation history.
- Add metadata validation reports.

---

## 19. Research and Technical References

The following sources provide relevant background for signal metadata, RF dataset generation, and reproducible machine-learning experiments.

### Signal metadata standards

1. **Signal Metadata Format (SigMF), Specification v1.2.6.**

   Official specification: https://sigmf.org/

   SigMF defines a JSON-based metadata format for describing digital signal recordings, including sample representation, sample rate, recording information, and signal-related metadata.

   **Relevance to T07:** Provides a useful interoperability reference for future metadata export. The current T07 dictionary is not SigMF-compliant by itself.

2. **SigMF GitHub Repository.**

   https://github.com/sigmf/SigMF

   Provides examples and implementation resources for SigMF metadata and signal recordings.

### RF machine-learning datasets

3. Boegner, L., Gulati, M., Vanhoy, G., Vallance, P., Comar, B., Kokalj-Filipovic, S., Lennon, C., and Miller, R. D. (2022). *Large Scale Radio Frequency Signal Classification.*

   GNU Radio Conference proceedings.

   Paper: https://arxiv.org/abs/2207.09918

   This work introduces the Sig53 dataset and TorchSig toolkit for large-scale synthetic RF signal classification.

   **Relevance to T07:** Demonstrates the importance of structured signal classes, dataset diversity, and signal-processing context in RF machine-learning datasets.

4. **TorchSig — A PyTorch Signals Toolkit.**

   https://torchsig.com/

   TorchSig provides RF signal datasets, signal-processing transforms, impairments, and machine-learning tools.

   **Relevance to T07:** A useful reference for future expansion of signal labels, metadata, and dataset-generation capabilities.

### Research relevance

These references provide standards and research context for the metadata and dataset concepts used in T07. They do not imply that T07 currently implements the full SigMF standard or TorchSig functionality.

---

## 20. Source Code Reference

Main implementation:

```text
src/
└── rf_dataset_generator/
    └── signal_metadata/
        ├── __init__.py
        ├── ground_truth.py
        ├── signal_metadata.py
        └── metadata_generator.py
```

Related implementation:

```text
src/
└── rf_dataset_generator/
    ├── signal_generation/
    │   └── iq_signal_analyzer.py
    │
    └── information_processing/
        └── information_processor.py
```

Tests:

```text
tests/
├── test_signal_metadata.py
└── test_m1_t07_integration.py
```

---

## 21. Summary

T07 generates the ground truth and metadata associated with each complete signal produced by the M1 pipeline.

It assigns modulation labels and class IDs, records signal and experiment identifiers, measures the actual complex baseband I/Q waveform, and records pulse-shaping and channel-condition information supplied by the generation pipeline.

Finally, it combines these details with T03 processing metadata, random-seed information, and generation history into one structured signal-level metadata record.

**The key distinction is that T07 does not generate or modify the waveform. It records what the signal represents, what its measured properties are, and how it was generated.**
