# M1 — Data Flow and Information Exchange

**Document:** M1 Data Flow  
**Version:** 1.0  
**Status:** Architecture documentation  
**Scope:** M1 tasks T01–T08

---

## 1. Introduction

This document describes the data flow through M1 (RF Signal Generation and Dataset Generation).

It explains:

- What data enters each task.
- What processing is performed.
- What data each task produces.
- How data representation changes.
- What metadata is generated.
- How signal data and metadata are related.
- How the output of M1 can support future dataset-development modules.

M1 processes information data and transforms it into complex baseband I/Q samples. It also generates signal-level ground truth and metadata and provides tools to characterize the generated waveform.

The main signal-generation path is:

```text
T01 → T02 → T03 → T04 → T05 → T06
```

The metadata and analysis tasks are:

```text
T07 — Ground Truth and Signal Metadata
T08 — Signal Analysis and Characterization
```

T07 and T08 have relationships with the generated signal, but they serve different purposes:

- T07 describes the identity, labels, and generation information associated with a signal.
- T08 measures and reports characteristics of the supplied waveform.

**Important:** This document describes the logical data flow and task interfaces. It does not claim that a single runtime orchestrator automatically connects all eight tasks.

---

## 2. Overall M1 Data Flow

```text
                 EXPERIMENT CONFIGURATION
                          |
                          v
                    +-----------+
                    |   T01     |
                    | Config    |
                    +-----------+
                          |
                 M1ExperimentConfig
                          |
                          v
                 +----------------+
                 |      T02       |
                 | Information   |
                 | Source Manager|
                 +----------------+
                          |
                Source-specific data
                          |
                          v
                 +----------------+
                 |      T03       |
                 | Information   |
                 | Processing    |
                 +----------------+
                          |
                    Bitstream
                          |
                          v
                 +----------------+
                 |      T04       |
                 |  Modulation   |
                 +----------------+
                          |
                 Complex symbols
                          |
                          v
                 +----------------+
                 |      T05       |
                 | I/Q Generation|
                 +----------------+
                          |
                Oversampled I/Q
                          |
                          v
                 +----------------+
                 |      T06       |
                 | Pulse Shaping |
                 +----------------+
                          |
                 Pulse-shaped I/Q
                          |
                  +-------+-------+
                  |               |
                  v               v
            +-----------+   +-----------+
            |    T07    |   |    T08    |
            | Ground    |   | Signal    |
            | Truth and |   | Analysis  |
            | Metadata  |   |           |
            +-----------+   +-----------+
                  |               |
                  v               v
             Signal-level    Analysis report
              metadata
```

The diagram represents the conceptual relationship between signal generation, metadata generation, and analysis.

T07 and T08 are separate processing responsibilities. T07 does not need to be interpreted as an automatic prerequisite for T08, and T08 does not automatically retrieve T07 metadata.

---

## 3. Data Flow by Task

### 3.1 T01 — Configuration Manager

**Input**

T01 accepts either:

- A YAML configuration file.
- A Python dictionary.

Example configuration:

```yaml
experiment:
  experiment_id: EXP_QPSK_001
  name: QPSK Signal Generation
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

**Processing**

T01:

1. Loads the configuration.
2. Creates structured configuration objects.
3. Checks supported fields and values.
4. Validates parameter compatibility when the validation method is used.

**Output**

```text
M1ExperimentConfig
 |
 +-- ExperimentSettings
 +-- SourceConfig
 +-- ProcessingConfig
 +-- ModulationConfig
 +-- SignalConfig
 +-- PulseShapingConfig
 +-- OutputConfig
```

The configuration provides the experiment settings required by downstream processing.

T01 does not generate the information data or waveform.

---

### 3.2 T02 — Information Source Manager

**Input**

T02 uses the source configuration to select an information source.

Current source types:

| Source | Example input |
|---|---|
| Random bits | Number of bits and random seed |
| Random bytes | Number of bytes and random seed |
| Random symbols | Number of symbols and alphabet size |
| Text | UTF-8 text |

**Processing**

The selected source generates information data.

**Output representations**

| Source | NumPy output | Example |
|---|---|---|
| Random bits | `uint8` | `[1, 0, 1, 1]` |
| Random bytes | `uint8` | `[65, 66, 67]` |
| Random symbols | Integer array | `[0, 2, 1, 3]` |
| Text | `uint8` UTF-8 bytes | `[72, 69, 76, 76, 79]` |

For example, the text:

```text
HELLO
```

is represented by UTF-8 byte values:

```text
[72, 69, 76, 76, 79]
```

**Output**

A source-specific NumPy array.

The representation depends on the selected source. It is not necessarily a bitstream yet.

---

### 3.3 T03 — Information Processing

**Input**

T03 receives the output of T02 and the relevant processing and modulation configuration.

Depending on the source, the input may contain:

- Individual bits.
- Bytes.
- Integer symbol indices.
- UTF-8 encoded text bytes.

**Processing**

T03 performs the required conversion:

| Input source | Processing |
|---|---|
| Random bits | Validates and prepares the bit array |
| Random bytes | Converts bytes into bits |
| Text | Uses the UTF-8 bytes and converts them into bits |
| Random symbols | Converts integer symbol indices into fixed-width bits |

The processing configuration determines:

- Bit order.
- Padding policy.
- Encoding.

For a modulation scheme carrying \(k\) bits per symbol, the number of padding bits is:

\[
P=(k-(B\bmod k))\bmod k
\]

where:

- \(B\) is the original bit count.
- \(k\) is the number of bits per symbol.
- \(P\) is the number of padding bits.

When the padding policy is `error`, an incomplete group is rejected. When `zero_pad` is selected, zeros are appended as required.

**Output**

A `ProcessingResult` containing:

1. One-dimensional `uint8` bit array.
2. Processing metadata.

The metadata records information such as:

- Source type.
- Original input length and data type.
- Encoding.
- Bit order.
- Padding policy.
- Modulation scheme.
- Bits per symbol.
- Original bit count.
- Padding-bit count.
- Final bit count.

This metadata helps explain how the original source data was transformed into the bitstream.

---

### 3.4 T04 — Modulation

**Input**

T04 receives the processed bitstream from T03 and the selected modulation scheme.

Current supported schemes:

- BPSK
- QPSK
- 8PSK
- 16QAM

**Processing**

T04 groups the bitstream according to the modulation scheme and maps each group to a complex constellation point.

The number of bits per symbol is:

\[
k=\log_2(M)
\]

where \(M\) is the modulation order.

**Output**

A one-dimensional complex modulation-symbol array.

Example: QPSK

Input bitstream:

```text
00  01  11  10
```

Output:

\[
\left[
\frac{1+j}{\sqrt{2}},
\frac{-1+j}{\sqrt{2}},
\frac{-1-j}{\sqrt{2}},
\frac{1-j}{\sqrt{2}}
\right]
\]

The output represents four complex modulation symbols.

**Important:** These are constellation symbols, not yet an oversampled continuous-time waveform.

---

### 3.5 T05 — I/Q Signal Generation

**Input**

T05 receives:

- Complex modulation symbols.
- Samples per symbol (SPS).

**Processing**

The current implementation performs zero-insertion upsampling.

For each modulation symbol, it inserts `SPS - 1` zeros.

If:

- \(N_s\) is the number of modulation symbols.
- \(L\) is the samples per symbol.

Then:

\[
N_{\text{upsampled}}=N_sL
\]

**Example**

Input:

```text
[1+j, -1+j]
```

SPS:

```text
4
```

Output:

```text
[1+j, 0, 0, 0, -1+j, 0, 0, 0]
```

Output length:

\[
N_{\text{upsampled}}=2\times4=8
\]

**Output**

- One-dimensional complex I/Q array.
- Data type: `complex64`.

T05 does not apply the RRC filter. That is performed by T06.

---

### 3.6 T06 — Pulse Shaping

**Input**

T06 receives:

- Oversampled complex I/Q samples.
- RRC filter configuration.

Relevant parameters:

- Roll-off factor.
- Samples per symbol.
- Filter span in symbols.

**Processing**

The RRC filter designer calculates the filter coefficients.

The number of coefficients is:

\[
N_{\text{taps}}=SL+1
\]

where:

- \(S\) is the filter span in symbols.
- \(L\) is the samples per symbol.

The pulse-shaping engine applies full convolution:

\[
y[n]=x[n]*h[n]
\]

where:

- \(x[n]\) is the input I/Q sequence.
- \(h[n]\) is the RRC filter.
- \(y[n]\) is the pulse-shaped I/Q sequence.

The output length is:

\[
N_{\text{output}}=N_{\text{input}}+N_{\text{taps}}-1
\]

**Example**

For:

- 240 input samples.
- 41 RRC coefficients.

The output length is:

\[
N_{\text{output}}=240+41-1=280
\]

**Output**

- Pulse-shaped complex baseband I/Q samples.
- RRC filter coefficients and filter information can be retained for analysis and metadata purposes.

The current engine returns the full-convolution result and does not automatically remove group delay.

---

### 3.7 T07 — Ground Truth and Signal Metadata

**Input**

T07 receives information about the generated signal and its experiment.

The information used to construct a record includes:

- Signal ID.
- Experiment ID.
- Modulation scheme.
- Source type.
- Number of input bits.
- Number of symbols.
- I/Q waveform.
- Samples per symbol.
- Optional symbol rate.
- Pulse-shaping configuration.
- Channel-condition information.

Optional processing metadata from T03 can also be included.

**Processing**

T07 creates two related parts:

1. Ground truth.
2. Signal metadata.

Ground truth includes the modulation label and its class ID.

Signal metadata includes waveform properties, generation-stage information, and caller-supplied processing or channel information.

The sample rate is calculated when symbol rate is available:

\[
F_s=L R_s
\]

where:

- \(L\) is samples per symbol.
- \(R_s\) is symbol rate.

If symbol rate is not supplied, the sample rate remains unavailable.

**Output**

A structured signal-level metadata record.

The current metadata schema uses version `1.0`.

**Important distinctions**

- T07 does not generate the I/Q waveform.
- T07 does not apply channel impairments.
- T07 does not infer channel effects from waveform samples.
- T07 does not automatically generate fixed-length dataset windows.
- T07 creates signal-level metadata, not window-level labels.

---

### 3.8 T08 — Signal Analysis and Characterization

**Input**

T08 receives:

- Complex baseband I/Q samples.
- Optional sample rate.
- Optional filter coefficients.
- Optional group delay.
- Optional reference symbols.
- Optional original waveform.
- Optional input context.

**Processing**

T08 performs the following analysis:

| Component | Input | Output |
|---|---|---|
| `TimeDomainAnalyzer` | I/Q samples | Power, RMS, peak amplitude, PAPR |
| `FrequencyDomainAnalyzer` | I/Q samples and optional sample rate | FFT spectrum, PSD, peaks, occupied bandwidth |
| `SignalQualityAnalyzer` | I/Q samples and optional clipping threshold | Invalid samples, DC offset, clipping measurements |
| `ConstellationAnalyzer` | I/Q samples and optional reference symbols | Point statistics and optional EVM |
| `PulseFilterAnalyzer` | Filter coefficients or pulse samples | Filter and pulse measurements |
| `SignalComparisonAnalyzer` | Original and received waveforms | Error measurements and optional SNR |

`SignalAnalysisEngine` coordinates these components.

**Output**

An `AnalysisReport` containing:

- Time-domain section.
- Frequency-domain section.
- Signal-quality section.
- Constellation section.
- Pulse/filter section.
- Signal-comparison section.
- Section availability.
- Warnings.
- Input context.

The report can be complete or partial depending on which analysis sections are available.

**Important:** T08 does not automatically retrieve the T07 record. The caller must supply any signal identifiers or metadata that should be included in `input_context`.

---

## 4. Complete QPSK Data-Flow Example

This example follows one experiment from information generation to signal analysis.

### 4.1 Experiment configuration

| Parameter | Value |
|---|---:|
| Experiment ID | `EXP_QPSK_001` |
| Source | Random bits |
| Number of bits | 120 |
| Modulation | QPSK |
| Samples per symbol | 4 |
| RRC roll-off | 0.35 |
| RRC span | 10 symbols |
| Output type | `complex64` |

### 4.2 Data transformation

| Stage | Task | Data | Count |
|---|---|---|---:|
| Configuration | T01 | Configuration object | 1 |
| Information generation | T02 | Random bits | 120 bits |
| Information processing | T03 | Processed bits | 120 bits |
| Modulation | T04 | QPSK symbols | 60 symbols |
| I/Q generation | T05 | Zero-inserted I/Q | 240 samples |
| Pulse shaping | T06 | Pulse-shaped I/Q | 280 samples |
| Ground truth | T07 | Signal-level record | 1 record |
| Analysis | T08 | Analysis report | 1 report |

### 4.3 Detailed calculations

QPSK carries two bits per symbol:

\[
N_{\text{symbols}}=\frac{120}{2}=60
\]

With four samples per symbol:

\[
N_{\text{upsampled}}=60\times4=240
\]

The RRC filter has:

\[
N_{\text{taps}}=(10\times4)+1=41
\]

Full convolution produces:

\[
N_{\text{shaped}}=240+41-1=280
\]

Therefore, the waveform supplied to T08 contains 280 complex samples.

---

## 5. Data Types and Shapes

The following table summarizes the main data representations.

| Task | Data | Expected representation |
|---|---|---|
| T01 | Experiment configuration | Python dataclasses |
| T02 | Random bits | NumPy `uint8`, one-dimensional |
| T02 | Random bytes | NumPy `uint8`, one-dimensional |
| T02 | Random symbols | Integer NumPy array, one-dimensional |
| T02 | Text | UTF-8 bytes represented as NumPy `uint8` |
| T03 | Processed information | NumPy `uint8`, one-dimensional bit array |
| T04 | Modulation output | Complex NumPy array, one-dimensional |
| T05 | Oversampled signal | Complex NumPy array, one-dimensional, `complex64` |
| T06 | Pulse-shaped signal | Complex NumPy array, one-dimensional, `complex64` |
| T07 | Ground truth and metadata | Structured metadata record |
| T08 | Analysis output | Structured report dictionary |

The exact number of elements depends on the experiment configuration and selected information source.

---

## 6. Metadata Flow

Signal samples and metadata are related, but they are not the same data object.

### 6.1 T03 processing metadata

T03 records how source data was converted into bits.

Example fields include:

```text
source_type
original_input_length
original_input_dtype
encoding
bit_order
padding_policy
modulation_scheme
bits_per_symbol
original_bit_count
padding_bits
final_bit_count
```

### 6.2 T07 signal metadata

T07 records information about the generated waveform.

Example fields include:

```text
signal_id
experiment_id
modulation
modulation_id
source_type
number_of_input_bits
number_of_symbols
representation
generation_stage
sample_count
dtype
samples_per_symbol
symbol_rate
sample_rate
waveform_metrics
pulse_shaping
channel_conditions
generation_history
```

The actual record depends on the supplied configuration and optional values.

### 6.3 T08 analysis report

T08 records measurements of the supplied waveform.

Its six sections are:

```text
time_domain
frequency_domain
signal_quality
constellation
pulse_filter
signal_comparison
```

The report also contains:

```text
schema_version
input_context
analysis_status
summary
warnings
```

### 6.4 Relationship between records

The intended association is:

```text
                 Experiment ID
                       |
          +------------+------------+
          |            |            |
          v            v            v
       Signal       T07 Record   T08 Report
          |
          |
          +---- Signal ID ---- T07 Record
          |
          +---- Signal ID ---- T08 Input Context
```

The application should preserve the same experiment and signal identifiers when associating the waveform, metadata, and analysis report.

This is a logical data relationship. The current T08 engine does not automatically retrieve the T07 record.

---

## 7. Data Integrity and Validation Across M1

Each task validates the data relevant to its responsibility.

| Task | Main validation responsibility |
|---|---|
| T01 | Configuration structure, supported parameters, and parameter compatibility |
| T02 | Source-specific input parameters and generated source data |
| T03 | Input representation, conversion, bit order, and padding |
| T04 | Bitstream validity and modulation-specific grouping |
| T05 | Complex input samples, dimensions, finiteness, and SPS |
| T06 | Filter configuration and I/Q input validity |
| T07 | Ground-truth values, metadata fields, and I/Q waveform properties |
| T08 | I/Q input validity and analysis-specific parameters |

### 7.1 Reproducibility

The experiment configuration and random seed should be preserved.

For a reproducible experiment, it is also useful to preserve:

- Software version.
- Python version.
- NumPy version.
- Configuration file.
- Experiment ID.
- Signal ID.
- Processing metadata.
- Pulse-shaping parameters.
- Analysis report.

### 7.2 Signal immutability

The task implementations include tests for input immutability in several processing and analysis components.

This helps ensure that analysis operations do not unexpectedly modify the original waveform.

---

## 8. Current Data-Flow Boundaries

The following capabilities are outside the current T01–T08 data flow.

| Capability | Status |
|---|---|
| Physical RF carrier generation | Not implemented |
| DAC and RF transmitter output | Not implemented |
| Antenna-based acquisition | Not implemented |
| ADC-based real-world I/Q capture | Not implemented |
| Channel simulation in T01–T08 | Not part of the current task set |
| Signal conditioning and denoising | Not implemented in T01–T08 |
| Automatic carrier recovery | Not implemented |
| Automatic symbol-timing recovery | Not implemented |
| Automatic modulation classification | Not implemented |
| Window-level dataset generation | Not part of T01–T08 |
| Train/validation/test dataset splitting | Not part of T01–T08 |
| ML model training | Not part of T01–T08 |

These are potential future capabilities and should be documented separately when implemented.

---

## 9. Future Data Flow Toward Dataset Construction

The current T01–T08 output provides a foundation for subsequent dataset-development stages.

A possible future workflow is:

```text
              M1 GENERATED I/Q SIGNAL
                         |
                         v
              SIGNAL-LEVEL METADATA
                         |
                         v
              SIGNAL CONDITIONING
                         |
                         v
              CONDITIONED I/Q SIGNAL
                         |
                         v
                FIXED-LENGTH
                 SEGMENTATION
                         |
                         v
                WINDOW-LEVEL
                  LABELING
                         |
                         v
                DATASET VALIDATION
                         |
                         v
             SOURCE-LEVEL DATA SPLITTING
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
           TRAIN       VALIDATION    TEST
             |           |           |
             +-----------+-----------+
                         |
                         v
               ML TRAINING AND
                  EVALUATION
```

This is a proposed future data flow, not a description of the current T01–T08 implementation.

### 9.1 Signal-level versus window-level metadata

A signal-level record describes the complete generated waveform.

A window-level record describes an individual segment extracted from that waveform.

For example, a future segmentation stage could divide a signal into fixed-length windows of 128 complex samples.

Each window would need an association with:

- Its parent signal ID.
- Its experiment ID.
- Its start and end sample indices.
- Its modulation label.
- Its split assignment, where applicable.

The current T07 task creates signal-level metadata. Window-level records belong to a later dataset-construction stage.

### 9.2 Dataset leakage prevention

If multiple windows originate from the same parent signal, they should remain in the same dataset split when the experimental design requires source-level separation.

Otherwise, windows from one generated signal could appear in both training and test data, leading to an overly optimistic evaluation.

This requirement should be enforced and verified by the future dataset preparation and validation components.

---

## 10. Summary

M1 transforms information data into complex baseband I/Q waveforms through a sequence of configurable processing tasks.

The main data transformation is:

```text
Configuration
    ↓
Information data
    ↓
Processed bitstream
    ↓
Complex modulation symbols
    ↓
Oversampled I/Q
    ↓
Pulse-shaped I/Q
```

Two additional outputs describe and characterize the generated signal:

- **T07:** Signal-level ground truth and metadata.
- **T08:** Signal-analysis measurements and report.

The most important distinction is between the actual I/Q signal, the metadata describing its generation, and the analysis report describing its measured characteristics.

Together, these outputs provide a structured foundation for future signal conditioning, segmentation, dataset construction, and machine-learning research.
