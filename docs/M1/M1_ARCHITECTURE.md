# M1 — RF Signal Generation and Dataset Generation: System Architecture

**Document:** M1 Architecture  
**Version:** 1.0  
**Status:** Architecture documentation  
**Scope:** M1 tasks T01–T08

---

## 1. Introduction

M1 (RF Signal Generation and Dataset Generation) is the first module of the Cognitive RF Intelligence Platform.

Its purpose is to provide a configurable and reproducible software pipeline for generating, representing, and characterizing complex baseband RF signals.

M1 provides the foundation for creating synthetic I/Q signal data that can be used in subsequent research and development activities, including RF signal analysis, signal conditioning, dataset preparation, and machine-learning experiments.

The current implementation is organized into eight tasks:

| Task | Name | Primary responsibility |
|---|---|---|
| T01 | Configuration Manager | Defines and validates experiment configurations. |
| T02 | Information Source Manager | Generates information data from supported sources. |
| T03 | Information Processing | Converts source data into a bitstream suitable for modulation. |
| T04 | Modulation | Maps information bits to complex modulation symbols. |
| T05 | I/Q Signal Generation | Converts modulation symbols into an oversampled I/Q sequence through zero insertion. |
| T06 | Pulse Shaping | Applies Root Raised Cosine filtering to the I/Q sequence. |
| T07 | Ground Truth and Signal Metadata | Creates signal-level labels and metadata records. |
| T08 | Signal Analysis and Characterization | Measures and reports signal characteristics and quality indicators. |

**Scope clarification:** M1 currently generates and analyzes digital complex baseband I/Q data. It does not generate a physical passband RF transmission, control an RF transmitter, or acquire signals through an antenna and ADC.

---

## 2. System Objectives

The primary objectives of M1 are:

1. Support configurable signal-generation experiments.
2. Generate information data from multiple source types.
3. Convert information data into a suitable bitstream.
4. Support multiple digital modulation schemes.
5. Generate complex baseband I/Q samples.
6. Apply configurable pulse shaping.
7. Preserve signal-level ground truth and generation metadata.
8. Analyze time-domain and frequency-domain characteristics.
9. Provide signal-quality measurements and analysis reports.
10. Establish a reproducible foundation for future RF dataset development.

### 2.1 Current supported modulation schemes

| Modulation | Modulation order | Bits per symbol |
|---|---:|---:|
| BPSK | 2 | 1 |
| QPSK | 4 | 2 |
| 8PSK | 8 | 3 |
| 16QAM | 16 | 4 |

### 2.2 Current supported information sources

- Random bits
- Random bytes
- Random symbols
- Text input encoded as UTF-8

---

## 3. High-Level Architecture

The M1 architecture can be divided into five logical layers.

1. Experiment configuration.
2. Information generation and processing.
3. Digital modulation and baseband signal generation.
4. Ground truth and metadata.
5. Signal analysis and characterization.

```text
                  M1 — RF SIGNAL GENERATION
                    AND DATASET GENERATION
                              |
                              v
                 +-------------------------+
                 |  EXPERIMENT CONFIGURATION|
                 |          T01             |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 |  INFORMATION GENERATION |
                 |          T02             |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 | INFORMATION PROCESSING  |
                 |          T03             |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 |       MODULATION        |
                 |          T04             |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 |  I/Q SIGNAL GENERATION  |
                 |          T05             |
                 +-------------------------+
                              |
                              v
                 +-------------------------+
                 |      PULSE SHAPING      |
                 |          T06             |
                 +-------------------------+
                              |
                    +---------+---------+
                    |                   |
                    v                   v
          +------------------+  +--------------------+
          | GROUND TRUTH AND |  | SIGNAL ANALYSIS    |
          | SIGNAL METADATA  |  | AND CHARACTERIZATION|
          |       T07        |  |        T08         |
          +------------------+  +--------------------+
                    |                   |
                    +---------+---------+
                              |
                              v
                   M1 SIGNAL AND ANALYSIS
                         OUTPUTS
```

**Architecture note:** This diagram describes the logical responsibilities and data relationships of the eight tasks. It does not claim that T01–T08 are all automatically invoked by a single runtime orchestrator.

---

## 4. Task-Level Architecture

### 4.1 T01 — Configuration Manager

**Purpose:** Define and validate experiment parameters before signal generation.

Main components:

- `ExperimentSettings`
- `SourceConfig`
- `ProcessingConfig`
- `ModulationConfig`
- `SignalConfig`
- `PulseShapingConfig`
- `OutputConfig`
- `M1ExperimentConfig`
- `ConfigLoader`
- `ConfigValidator`

Inputs:

- YAML configuration file, or
- Python configuration dictionary.

Output:

- Validated `M1ExperimentConfig` object.

T01 controls experiment parameters such as:

- Experiment ID and random seed.
- Information source type.
- Modulation scheme.
- Samples per symbol.
- Symbol rate.
- Pulse-shaping configuration.
- Output data type.

T01 does not generate signal samples. It provides the configuration required by the downstream tasks.

### 4.2 T02 — Information Source Manager

**Purpose:** Generate the initial information data.

Current source implementations:

| Source | Output representation | Example |
|---|---|---|
| `RandomBitSource` | `uint8` values containing 0 or 1 | `[1, 0, 1, 1]` |
| `RandomByteSource` | `uint8` byte values | `[65, 66, 67]` |
| `RandomSymbolSource` | Integer symbol indices | `[0, 2, 1, 3]` |
| `TextSource` | UTF-8 encoded `uint8` bytes | Text converted into bytes |

Main component:

- `SourceManager`

Output:

- Source-specific NumPy array.

Random sources use a configurable random seed to support reproducible generation.

T02 does not perform modulation or create complex I/Q samples.

### 4.3 T03 — Information Processing

**Purpose:** Convert source data into a bitstream suitable for the selected modulation scheme.

Main components:

- `ByteToBitConverter`
- `SymbolToBitConverter`
- `InformationProcessor`

Processing operations include:

- Byte-to-bit conversion.
- Symbol-index-to-bit conversion.
- Bit-order handling.
- Padding-policy handling.
- Processing metadata generation.

Output:

- One-dimensional `uint8` bit array.
- Processing metadata.

For a modulation scheme carrying \(k\) bits per symbol, the information processor checks whether the bit count is compatible with the selected padding policy.

When zero padding is selected, the required number of padding bits is:

\[
P=(k-(B\bmod k))\bmod k
\]

where:

- \(B\) is the original number of bits.
- \(k\) is the number of bits per modulation symbol.
- \(P\) is the number of added padding bits.

### 4.4 T04 — Modulation

**Purpose:** Map groups of information bits to complex modulation symbols.

Current modulators:

- `BPSKModulator`
- `QPSKModulator`
- `PSK8Modulator`
- `QAM16Modulator`

Main component:

- `ModulationManager`

Input:

- One-dimensional bit array.

Output:

- One-dimensional complex modulation-symbol array.

The number of bits per symbol is:

\[
k=\log_2(M)
\]

where \(M\) is the modulation order.

Example: QPSK

QPSK carries two bits per symbol.

A bitstream:

```text
00  01  11  10
```

is mapped to four complex constellation points according to the implemented Gray-coded QPSK mapping.

**Important distinction:** T04 produces complex symbols. It does not yet produce an oversampled waveform or a physical RF carrier signal.

### 4.5 T05 — I/Q Signal Generation

**Purpose:** Convert the complex modulation symbols into an oversampled complex baseband sequence.

Main component:

- `IQSignalGenerator`

Input:

- Complex modulation symbols.
- Samples per symbol (SPS).

Current operation:

- Zero-insertion upsampling.

For \(N_s\) modulation symbols and \(L\) samples per symbol:

\[
N_{\text{upsampled}}=N_sL
\]

Example:

Input symbols:

```text
[1+j, -1+j]
```

With four samples per symbol, the output is:

```text
[1+j, 0, 0, 0, -1+j, 0, 0, 0]
```

Output:

- Oversampled complex I/Q sequence.

T05 does not perform pulse shaping. That operation belongs to T06.

### 4.6 T06 — Pulse Shaping

**Purpose:** Apply pulse shaping to the oversampled I/Q sequence.

Current filter:

- Root Raised Cosine (RRC).

Main components:

- `RRCFilterDesigner`
- `PulseShapingEngine`
- `PulseShapingAnalyzer`
- `PulseShapingVisualizer`

Input:

- Oversampled complex I/Q samples.
- RRC filter parameters.

Current parameters include:

- Roll-off factor.
- Samples per symbol.
- Filter span in symbols.

The filter tap count is:

\[
N_{\text{taps}}=SL+1
\]

where:

- \(S\) is the filter span in symbols.
- \(L\) is the samples per symbol.

The group delay is:

\[
D=\frac{N_{\text{taps}}-1}{2}
\]

The pulse-shaping engine performs full convolution:

\[
y[n]=x[n]*h[n]
\]

where:

- \(x[n]\) is the oversampled I/Q input.
- \(h[n]\) is the RRC filter impulse response.
- \(y[n]\) is the pulse-shaped output.

For full convolution:

\[
N_{\text{output}}=N_{\text{input}}+N_{\text{taps}}-1
\]

Output:

- Pulse-shaped complex baseband I/Q sequence.

The current implementation does not remove the filter delay or truncate the full-convolution output.

### 4.7 T07 — Ground Truth and Signal Metadata

**Purpose:** Create signal-level labels and metadata associated with generated waveforms.

Main components:

- `GroundTruthGenerator`
- `SignalMetadata`
- `MetadataGenerator`

Ground truth includes:

- Signal ID.
- Experiment ID.
- Modulation name.
- Modulation class ID.
- Source type.
- Number of input bits.
- Number of modulation symbols.

The default modulation class mapping is:

| Modulation | Class ID |
|---|---:|
| BPSK | 0 |
| QPSK | 1 |
| 8PSK | 2 |
| 16QAM | 3 |

Signal metadata includes information such as:

- Signal representation.
- Generation stage.
- Sample count.
- Data type.
- Samples per symbol.
- Symbol rate.
- Sample rate, when available.
- Waveform measurements.
- Pulse-shaping information.
- Channel-condition status.

Output:

- Structured signal-level ground truth and metadata record.

**Important:** T07 records metadata. It does not apply channel effects or infer that an impairment occurred. It also does not create window-level dataset records.

### 4.8 T08 — Signal Analysis and Characterization

**Purpose:** Measure and report the characteristics of complex baseband I/Q waveforms.

Main components:

- `IQInputValidator`
- `TimeDomainAnalyzer`
- `FrequencyDomainAnalyzer`
- `SignalQualityAnalyzer`
- `ConstellationAnalyzer`
- `PulseFilterAnalyzer`
- `SignalComparisonAnalyzer`
- `AnalysisReport`
- `SignalAnalysisEngine`

Analysis areas:

| Analysis area | Example measurements |
|---|---|
| Time domain | Average power, peak power, RMS amplitude, PAPR |
| Frequency domain | FFT spectrum, PSD, dominant peaks, occupied-bandwidth estimate |
| Signal quality | Invalid samples, DC offset, clipping-threshold measurements |
| Constellation | I/Q distribution, centroids, radial statistics, optional EVM |
| Pulse/filter | Filter energy, symmetry, group delay, pulse energy |
| Signal comparison | Error power, relative error, optional SNR |

Input:

- Complex baseband I/Q waveform.
- Optional sample rate.
- Optional filter coefficients.
- Optional reference symbols.
- Optional original waveform.
- Optional signal context.

Output:

- Structured analysis report.

T08 analyzes the supplied waveform. It does not perform denoising, signal conditioning, modulation classification, or automatic symbol synchronization.

---

## 5. End-to-End Data Representation

M1 processes data through several representations.

| Stage | Task | Data representation |
|---|---|---|
| Experiment definition | T01 | Configuration object |
| Information generation | T02 | Bits, bytes, symbol indices, or UTF-8 bytes |
| Information processing | T03 | One-dimensional `uint8` bit array |
| Modulation | T04 | Complex modulation symbols |
| I/Q generation | T05 | Oversampled complex I/Q sequence |
| Pulse shaping | T06 | Pulse-shaped complex I/Q sequence |
| Ground truth | T07 | Structured labels and metadata |
| Characterization | T08 | Structured analysis report |

### 5.1 Complex baseband representation

The complex I/Q representation is:

\[
x[n]=I[n]+jQ[n]
\]

where:

- \(I[n]\) is the in-phase component.
- \(Q[n]\) is the quadrature component.
- \(j=\sqrt{-1}\).

The current M1 signal-generation path works with this complex baseband representation.

It does not construct the physical passband waveform:

\[
s(t)=I(t)\cos(2\pi f_ct)-Q(t)\sin(2\pi f_ct)
\]

as an RF transmission or hardware output.

This distinction is important when interpreting the generated datasets.

---

## 6. Example: End-to-End QPSK Experiment

Consider the following experiment:

| Parameter | Value |
|---|---:|
| Information bits | 120 |
| Modulation | QPSK |
| Bits per symbol | 2 |
| Samples per symbol | 4 |
| RRC roll-off | 0.35 |
| RRC span | 10 symbols |
| Output type | `complex64` |

### Step 1 — Information generation (T02)

Generate 120 information bits.

\[
N_b=120
\]

### Step 2 — Information processing (T03)

The bits are checked and prepared for QPSK.

QPSK carries two bits per symbol:

\[
k=2
\]

The number of symbols is:

\[
N_s=\frac{120}{2}=60
\]

### Step 3 — Modulation (T04)

The 120 bits are grouped into 60 pairs.

Each pair is mapped to one complex QPSK symbol.

Output:

\[
N_{\text{symbols}}=60
\]

### Step 4 — I/Q generation (T05)

With four samples per symbol:

\[
N_{\text{upsampled}}=60\times4=240
\]

The resulting sequence contains 240 complex samples, including inserted zeros.

### Step 5 — Pulse shaping (T06)

The RRC filter uses:

\[
N_{\text{taps}}=(10\times4)+1=41
\]

The full-convolution output length is:

\[
N_{\text{shaped}}=240+41-1=280
\]

The group delay is:

\[
D=\frac{41-1}{2}=20\text{ samples}
\]

The output is a 280-sample pulse-shaped complex baseband I/Q waveform.

### Step 6 — Ground truth and metadata (T07)

A signal-level record can associate the waveform with:

- Experiment ID.
- Signal ID.
- QPSK modulation label.
- Modulation class ID.
- Source type.
- Input bit count.
- Symbol count.
- Signal representation.
- Waveform measurements and generation settings.

### Step 7 — Signal analysis (T08)

The generated waveform can be analyzed for:

- Average and peak power.
- RMS amplitude.
- PAPR.
- Frequency spectrum.
- Dominant frequency peaks.
- Occupied-bandwidth estimate.
- Signal-quality indicators.
- I/Q point distribution.
- Pulse characteristics.

The results are collected in a structured analysis report.

---

## 7. Data and Metadata Relationships

M1 produces two complementary kinds of output.

### 7.1 Signal data

The signal data is the actual complex I/Q waveform.

Conceptually:

```text
Signal
 |
 +-- Signal ID
 |
 +-- Complex I/Q samples
 |
 +-- Sample count
 |
 +-- Data type
 |
 +-- Generation stage
```

### 7.2 Ground truth and metadata

The metadata describes the signal and its generation.

Conceptually:

```text
Signal Metadata
 |
 +-- Signal ID
 |
 +-- Experiment ID
 |
 +-- Modulation label
 |
 +-- Modulation class ID
 |
 +-- Source type
 |
 +-- Number of input bits
 |
 +-- Number of symbols
 |
 +-- Samples per symbol
 |
 +-- Sample rate (if available)
 |
 +-- Pulse-shaping information
 |
 +-- Channel-condition status
 |
 +-- Waveform measurements
```

### 7.3 Analysis report

The analysis report describes measurements made on the supplied waveform.

Conceptually:

```text
Analysis Report
 |
 +-- Input context
 |
 +-- Time-domain section
 |
 +-- Frequency-domain section
 |
 +-- Signal-quality section
 |
 +-- Constellation section
 |
 +-- Pulse/filter section
 |
 +-- Signal-comparison section
 |
 +-- Availability status
 |
 +-- Warnings
```

The signal, metadata, and analysis report should be associated through their signal and experiment identifiers where the application integration supplies those relationships.

---

## 8. Current Implementation Boundaries

The following distinctions should be maintained when describing M1.

| Capability | Current status |
|---|---|
| YAML and dictionary experiment configuration | Implemented in T01 |
| Random-bit, random-byte, random-symbol, and text sources | Implemented in T02 |
| Byte-to-bit and symbol-to-bit conversion | Implemented in T03 |
| BPSK, QPSK, 8PSK, and 16QAM modulation | Implemented in T04 |
| Complex baseband I/Q generation through zero insertion | Implemented in T05 |
| RRC pulse shaping | Implemented in T06 |
| Signal-level ground truth and metadata | Implemented in T07 |
| Time-domain analysis | Implemented in T08 |
| FFT-based frequency-domain analysis | Implemented in T08 |
| Basic signal-quality analysis | Implemented in T08 |
| Constellation statistics and optional reference EVM | Implemented in T08 |
| Pulse and filter analysis | Implemented in T08 |
| Original-versus-received signal comparison | Implemented in T08 |
| Physical RF transmission | Not implemented |
| Antenna and ADC data acquisition | Not implemented |
| Channel simulation in the current T01–T08 task set | Not part of these eight tasks |
| Signal conditioning and denoising | Not implemented in T01–T08 |
| Automatic carrier and timing recovery | Not implemented |
| Modulation classification model | Not implemented |
| Window-level dataset construction and train/validation/test splitting | Not part of T01–T08 |
| ML model training and evaluation | Not part of T01–T08 |

These boundaries describe the documented T01–T08 scope. They do not prevent later M1 revisions or subsequent platform modules from adding these capabilities.

---

## 9. Software Architecture and Repository Organization

The current repository separates the implementation into task-oriented Python packages.

```text
src/
└── rf_dataset_generator/
    ├── configuration/
    │   ├── experiment_config.py
    │   ├── config_loader.py
    │   └── config_validator.py
    │
    ├── signal_sources/
    │   ├── base_source.py
    │   ├── random_bit_source.py
    │   ├── random_byte_source.py
    │   ├── random_symbol_source.py
    │   └── text_source.py
    │
    ├── information_processing/
    │   ├── byte_to_bit_converter.py
    │   ├── symbol_to_bit_converter.py
    │   └── information_processor.py
    │
    ├── modulation/
    │   ├── base_modulator.py
    │   ├── bpsk.py
    │   ├── qpsk.py
    │   ├── psk8.py
    │   ├── qam16.py
    │   └── modulation_manager.py
    │
    ├── signal_generation/
    │   ├── iq_signal_generator.py
    │   ├── iq_signal_analyzer.py
    │   └── iq_signal_visualizer.py
    │
    ├── pulse_shaping/
    │   ├── rrc_filter.py
    │   ├── pulse_shaping_engine.py
    │   ├── pulse_shaping_analyzer.py
    │   └── pulse_shaping_visualizer.py
    │
    ├── signal_metadata/
    │   ├── ground_truth.py
    │   ├── signal_metadata.py
    │   └── metadata_generator.py
    │
    └── signal_analysis/
        ├── input_validator.py
        ├── time_domain_analyzer.py
        ├── frequency_domain_analyzer.py
        ├── signal_quality_analyzer.py
        ├── constellation_analyzer.py
        ├── pulse_filter_analyzer.py
        ├── signal_comparison_analyzer.py
        ├── analysis_report.py
        └── analysis_engine.py
```

The repository also contains configuration examples, tests, and documentation.

---

## 10. Reproducibility and Experiment Management

Reproducibility is important when generating synthetic RF datasets.

M1 supports reproducibility through:

- Experiment identifiers.
- Configurable random seeds.
- Explicit modulation settings.
- Explicit samples-per-symbol settings.
- Explicit pulse-shaping parameters.
- Signal-level metadata.
- Processing metadata.
- Structured analysis reports.

A reproducible experiment should preserve the configuration and metadata associated with the generated waveform.

A random seed alone does not guarantee that every future software version or numerical environment will produce bit-identical results. Software versions, dependency versions, and implementation changes should also be recorded for rigorous reproducibility.

---

## 11. Testing and Verification

The implementation is supported by task-level unit and integration tests.

The main test areas include:

- Configuration loading and validation.
- Information-source generation.
- Information conversion and padding.
- Modulation mapping.
- I/Q zero-insertion upsampling.
- RRC filter design and pulse shaping.
- Ground-truth and metadata generation.
- Time-domain and frequency-domain analysis.
- Signal-quality analysis.
- Constellation and EVM calculations.
- Pulse/filter analysis.
- Signal comparison and analysis-report generation.

The project-level result previously reported by the developer was **427 passing tests**.

This is a previously reported project result, not a fresh test execution associated with this architecture document.

---

## 12. Research and Technical Foundations

M1 uses established concepts from digital communications and digital signal processing.

The following references provide the technical foundations for the implemented operations.

### Digital communications and modulation

1. Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.
2. O'Shea, T. J., Corgan, J., and Clancy, T. C. "Convolutional Radio Modulation Recognition Networks." *Engineering Applications of Neural Networks*, 2016.

### Digital signal processing and filtering

3. Oppenheim, A. V., Schafer, R. W., and Buck, J. R. *Discrete-Time Signal Processing*, 2nd Edition. Prentice Hall, 1999.
4. MathWorks. *Raised Cosine Filtering*.  
   https://www.mathworks.com/help/comm/ug/raised-cosine-filtering.html
5. MathWorks. *rcosdesign — Raised Cosine FIR Pulse-Shaping Filter Design*.  
   https://www.mathworks.com/help/signal/ref/rcosdesign.html

### Signal representation and datasets

6. SigMF — Signal Metadata Format Specification.  
   https://sigmf.org/
7. TorchSig — A Large-Scale RF Signal Dataset and Toolkit.  
   https://arxiv.org/abs/2207.09918

### Numerical computation and analysis

8. NumPy — Discrete Fourier Transform.  
   https://numpy.org/doc/stable/reference/routines.fft.html
9. SciPy — Welch's Method.  
   https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html

**Reference scope:** These publications and technical documents support the engineering concepts used in M1. They should not be interpreted as claiming that the M1 implementation reproduces every method or experiment in those references.

---

## 13. Future Architecture Extensions

The following are potential extensions beyond the current T01–T08 implementation.

### 13.1 Channel simulation

Potential capabilities:

- AWGN.
- Multipath fading.
- Rayleigh and Rician channel models.
- Frequency offset.
- Phase offset.
- Timing offset.
- Sample-rate mismatch.

### 13.2 Signal conditioning

Potential capabilities:

- DC-offset removal.
- Filtering.
- Interference suppression.
- Denoising.
- IQ imbalance correction.
- Signal normalization.

### 13.3 Dataset construction

Potential capabilities:

- Fixed-length I/Q segmentation.
- Window-level ground truth.
- Source-level train/validation/test splitting.
- Leakage prevention.
- Dataset serialization.
- Dataset validation.

### 13.4 Hardware and real-signal support

Potential capabilities:

- SDR-based I/Q acquisition.
- SigMF recording ingestion.
- Hardware sample-rate and frequency metadata.
- Real-world signal datasets.
- Comparison between synthetic and acquired signals.

These capabilities should be introduced through clearly defined interfaces and separate task specifications rather than being treated as already implemented in T01–T08.

---

## 14. Conclusion

M1 provides the initial software foundation for generating and characterizing complex baseband I/Q signals.

Its eight tasks cover experiment configuration, information generation, information processing, digital modulation, I/Q generation, pulse shaping, ground-truth metadata, and signal analysis.

The resulting signal data, metadata, and analysis reports establish a foundation for later dataset-development and RF-intelligence modules.

The most important architectural distinction is that **M1 currently generates and analyzes synthetic complex baseband signals; it is not yet a complete RF receiver, physical RF test system, or end-to-end machine-learning dataset platform.**
