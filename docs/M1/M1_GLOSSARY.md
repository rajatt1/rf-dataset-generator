# M1 — Technical Glossary

**Document:** M1 Technical Glossary  
**Version:** 1.0  
**Status:** Documentation  
**Scope:** M1 tasks T01–T08

---

## 1. Purpose

This glossary defines the technical terms, abbreviations, mathematical concepts, and signal-processing terminology used throughout M1 (RF Signal Generation and Dataset Generation).

It is intended to:

- Help developers and researchers understand M1 consistently.
- Explain technical terms used in task documentation.
- Clarify relationships between information bits, symbols, I/Q samples, and pulse-shaped signals.
- Distinguish signal-level metadata from dataset-level labels.
- Separate currently implemented functionality from future concepts.

---

## 2. General RF and Communication Terminology

### 2.1 RF — Radio Frequency

Radio Frequency refers to electromagnetic signals within the frequency range commonly used for wireless communication and related applications.

Examples include signals used in:

- Wi-Fi.
- Bluetooth.
- Cellular communication.
- Satellite communication.
- Radar systems.

**M1 context:** M1 generates digital complex baseband representations of signals. It does not generate or transmit physical RF signals.

### 2.2 Baseband Signal

A baseband signal is a representation of a signal before it is shifted to a radio-frequency carrier.

In digital communication systems, complex baseband signals are commonly represented using I/Q samples.

**M1 context:** The generated complex I/Q arrays represent synthetic baseband signals.

### 2.3 Passband Signal

A passband signal is a signal translated to a carrier frequency for transmission or reception.

A simplified relationship between complex baseband signal and real passband signal is:

$$
s(t)=\operatorname{Re}\{x(t)e^{j2\pi f_ct}\}
$$

Where:

- $x(t)$ is the complex baseband signal.
- $f_c$ is the carrier frequency.
- $j$ is the imaginary unit.

**M1 context:** Passband carrier modulation is not currently implemented.

### 2.4 Carrier Frequency

The carrier frequency is the frequency around which a communication signal is transmitted.

**M1 context:** M1 does not currently configure or generate a physical RF carrier.

### 2.5 Digital Communication

Digital communication transfers information using discrete symbols that represent digital data.

A simplified digital communication chain is:

Information → Bits → Symbols → Modulation → Signal Generation → Channel → Receiver.

**M1 context:** T02–T06 implement the information-to-baseband-signal generation portion of this chain.

---

## 3. Information Representation

### 3.1 Information Source

An information source produces the input data that will be processed and transmitted through a communication system.

Examples:

- Random bits.
- Random bytes.
- Random symbol indices.
- Text.

**M1 context:** T02 provides these four source types.

### 3.2 Bit

A bit is the smallest unit of binary information and can have one of two values:

$$
b\in\{0,1\}
$$

Example:

`10110010`

**M1 context:** T03 prepares binary information for modulation.

### 3.3 Byte

A byte consists of eight bits.

Example:

`01001000`

The decimal value of this byte is 72.

**M1 context:** T02 can generate random bytes, and T03 can convert bytes into bits.

### 3.4 UTF-8

UTF-8 is a variable-length character encoding format used to represent Unicode text as bytes.

For example, the character `A` is represented by the byte value 65 in UTF-8.

**M1 context:** TextSource converts text into UTF-8 byte representation.

### 3.5 Random Bit Source

A source that generates pseudorandom binary values.

Example:

`[1, 0, 1, 1, 0, 0]`

**M1 context:** Implemented in T02.

### 3.6 Random Byte Source

A source that generates pseudorandom integer values in the byte range:

$$
0\leq x\leq255
$$

**M1 context:** Implemented in T02.

### 3.7 Random Symbol Source

A source that generates integer indices representing possible symbols.

For an alphabet of size $A$:

$$
x\in\{0,1,\ldots,A-1\}
$$

These are information-source symbol indices, not necessarily already-modulated complex constellation symbols.

**M1 context:** Implemented in T02.

### 3.8 Bit Order

Bit order specifies the order in which bits are interpreted within a byte or binary representation.

Two supported conventions are:

- MSB-first: Most Significant Bit first.
- LSB-first: Least Significant Bit first.

Example for byte `10000001`:

- MSB-first: `1,0,0,0,0,0,0,1`
- LSB-first: `1,0,0,0,0,0,0,1`

For this particular byte, the displayed sequence is unchanged because it is symmetric. Other byte values demonstrate the difference.

**M1 context:** Supported by T03 conversion methods.

### 3.9 Padding

Padding adds extra bits to make the total number of bits compatible with the modulation's bits-per-symbol requirement.

For example, 8PSK requires three bits per symbol. If the input contains eight bits, one additional bit is required under zero-padding.

$$
P=(k-(B\bmod k))\bmod k
$$

Where:

- $P$ = number of padding bits.
- $k$ = bits per symbol.
- $B$ = original number of bits.

**M1 context:** T03 supports error and zero-padding policies.

### 3.10 Zero Padding

Zero padding adds zero-valued bits to the end of an input sequence.

Example:

Original bits: `10110010`

After padding for 8PSK:

`101100100`

The final sequence contains nine bits.

### 3.11 Information Processing

Information processing converts source data into the binary representation required by a modulation scheme.

**M1 context:** T03 coordinates bit conversion, padding, and processing metadata.

---

## 4. Digital Modulation

### 4.1 Modulation

Modulation maps information onto signal characteristics such as amplitude, phase, or frequency.

Digital modulation maps groups of bits to discrete signal symbols.

**M1 context:** T04 implements BPSK, QPSK, 8PSK, and 16QAM.

### 4.2 Modulation Order

Modulation order represents the number of distinct constellation symbols.

It is commonly represented by $M$.

Examples:

| Modulation | Order ($M$) | Bits per symbol |
|---|---:|---:|
| BPSK | 2 | 1 |
| QPSK | 4 | 2 |
| 8PSK | 8 | 3 |
| 16QAM | 16 | 4 |

For a modulation scheme with $M$ symbols:

$$
k=\log_2(M)
$$

Where $k$ is the number of bits per symbol for the supported power-of-two constellation sizes.

### 4.3 BPSK — Binary Phase Shift Keying

BPSK represents one bit using one of two possible phase states.

The current M1 mapping is:

| Input bit | Complex symbol |
|---|---|
| 0 | $-1+j0$ |
| 1 | $+1+j0$ |

**M1 context:** Implemented in T04.

### 4.4 QPSK — Quadrature Phase Shift Keying

QPSK represents two bits using one of four possible phase states.

It has four constellation points and two bits per symbol.

**M1 context:** Implemented in T04 using a normalized Gray-coded constellation.

### 4.5 8PSK — 8-Phase Shift Keying

8PSK represents three bits using one of eight possible phase states.

It has eight constellation points and three bits per symbol.

**M1 context:** Implemented in T04 using a Gray-coded phase mapping.

### 4.6 QAM — Quadrature Amplitude Modulation

QAM uses combinations of amplitude and phase variations to represent digital information.

### 4.7 16QAM — 16-Quadrature Amplitude Modulation

16QAM represents four bits using one of sixteen constellation points.

The current M1 implementation uses a normalized rectangular constellation.

**M1 context:** Implemented in T04.

### 4.8 Constellation

A constellation is a graphical representation of modulation symbols on the complex plane.

- Horizontal axis: In-phase component (I).
- Vertical axis: Quadrature component (Q).

Each point represents one possible complex modulation symbol.

### 4.9 Constellation Mapping

Constellation mapping assigns a bit pattern to a particular modulation symbol.

Example:

`00` → one QPSK point.

The exact mapping depends on the selected constellation convention.

### 4.10 Gray Coding

Gray coding is a mapping method in which adjacent constellation points differ by one bit.

It can reduce the number of bit errors associated with certain symbol-decision errors.

**M1 context:** Gray-coded mappings are used by the implemented QPSK, 8PSK, and 16QAM modulators.

### 4.11 Complex Symbol

A complex symbol is represented as:

$$
s=I+jQ
$$

Where:

- $I$ = In-phase value.
- $Q$ = Quadrature value.
- $j=\sqrt{-1}$.

Example:

$$
s=0.707+j0.707
$$

**M1 context:** T04 generates complex-valued modulation symbols.

### 4.12 Symbol Energy

Symbol energy is the squared magnitude of a complex symbol.

$$
E_s=|s|^2=I^2+Q^2
$$

For a normalized constellation, average symbol energy may be set to one.

This does not mean every individual symbol in a QAM constellation has identical energy.

### 4.13 Constellation Normalization

Normalization scales constellation points to satisfy a desired energy or power convention.

**M1 context:** The supported modulation implementations use normalized constellations.

---

## 5. I/Q Signal Generation and Sampling

### 5.1 I/Q — In-phase and Quadrature

I/Q represents a signal using two components:

- I: In-phase component.
- Q: Quadrature component.

A complex sample is:

$$
x[n]=I[n]+jQ[n]
$$

**M1 context:** T05 generates complex I/Q sample arrays.

### 5.2 Complex Baseband Signal

A complex baseband signal is a sequence of complex-valued samples representing the in-phase and quadrature components of a signal.

Example:

`[1+j, 0, -1+j, 0]`

### 5.3 Sample

A sample is one discrete-time value of a signal.

For a complex I/Q signal, each sample contains both I and Q values.

### 5.4 Sample Rate

Sample rate is the number of samples generated or processed per second.

It is usually represented by:

$$
F_s
$$

Unit: samples per second (S/s) or Hz.

### 5.5 Symbol Rate

Symbol rate is the number of modulation symbols transmitted per second.

It is commonly represented by:

$$
R_s
$$

Unit: symbols per second (baud).

### 5.6 SPS — Samples Per Symbol

Samples per symbol specifies how many digital samples represent one modulation-symbol interval after upsampling.

It is commonly represented by:

$$
L
$$

For a symbol rate $R_s$:

$$
F_s=L R_s
$$

**M1 context:** SPS is configured and used in T05 and T06.

### 5.7 Upsampling

Upsampling increases the number of samples in a discrete-time sequence.

An integer-factor upsampling operation inserts zero-valued samples between original samples.

**M1 context:** T05 implements zero-insertion upsampling.

### 5.8 Zero Insertion

Zero insertion places $L-1$ zero-valued samples between consecutive input samples.

For example, with SPS = 4:

Input:

`[A, B, C]`

After zero insertion:

`[A, 0, 0, 0, B, 0, 0, 0, C, 0, 0, 0]`

The output length is:

$$
N_{\text{out}}=N_{\text{in}}L
$$

### 5.9 Interpolation

Interpolation estimates intermediate signal values when increasing a sequence's sampling rate.

In digital communication systems, interpolation filtering is commonly applied after zero insertion.

**M1 distinction:** T05 performs zero insertion. T06 applies pulse-shaping filtering. These operations should not be treated as identical.

### 5.10 Complex64

`complex64` is a NumPy complex data type using 64 bits per complex value, typically comprising two 32-bit floating-point components.

**M1 context:** T04–T06 use complex64 for generated signal data.

---

## 6. Pulse Shaping and Digital Filtering

### 6.1 Pulse Shaping

Pulse shaping controls the time-domain and frequency-domain characteristics of transmitted symbols.

It helps control bandwidth and intersymbol interference.

**M1 context:** T06 performs RRC pulse shaping.

### 6.2 FIR — Finite Impulse Response

An FIR filter is a digital filter whose impulse response has a finite number of coefficients.

Its output depends on a finite number of input samples.

**M1 context:** The RRC filter in T06 is an FIR filter.

### 6.3 Filter Tap

A filter tap is one coefficient of a digital filter.

A filter with 41 coefficients has 41 taps.

### 6.4 RRC — Root Raised Cosine

A Root Raised Cosine filter is a pulse-shaping filter commonly used in digital communication systems.

A transmitter and matched receiver RRC filter can produce an overall raised-cosine response under suitable conditions.

### 6.5 Roll-off Factor

The roll-off factor controls the excess bandwidth of a raised-cosine family of filters.

It is commonly represented by:

$$
\beta
$$

Its typical range is:

$$
0\leq\beta\leq1
$$

A smaller roll-off factor generally corresponds to a narrower excess bandwidth.

**M1 context:** T06 uses a configurable roll-off factor.

### 6.6 Filter Span

Filter span specifies the filter's duration in symbol intervals.

**M1 context:** T06 uses the configured span and SPS to determine the number of filter taps.

### 6.7 Number of Filter Taps

For the current T06 RRC design:

$$
N_{\text{taps}}=SL+1
$$

Where:

- $S$ = filter span in symbols.
- $L$ = samples per symbol.

### 6.8 Group Delay

Group delay describes the delay introduced by a filter.

For the symmetric odd-length FIR filter used in T06:

$$
D=\frac{N_{\text{taps}}-1}{2}
$$

The delay is measured in samples.

### 6.9 Convolution

Convolution is a mathematical operation used to calculate the output of a linear time-invariant system.

For an input sequence $x[n]$ and filter impulse response $h[n]$:

$$
y[n]=\sum_{k=-\infty}^{\infty}x[k]h[n-k]
$$

**M1 context:** T06 applies full convolution between the upsampled signal and RRC filter coefficients.

### 6.10 Full Convolution

Full convolution returns the complete convolution result, including the filter's beginning and ending transient regions.

For input length $N$ and filter length $M$:

$$
N_{\text{out}}=N+M-1
$$

**M1 context:** T06 does not currently remove filter delay or truncate the output to the original upsampled length.

### 6.11 Intersymbol Interference (ISI)

ISI occurs when one symbol's waveform overlaps with other symbol intervals in a way that affects symbol decisions.

Pulse shaping and appropriate receiver filtering are used to control ISI.

---

## 7. Ground Truth and Metadata

### 7.1 Ground Truth

Ground truth is the known correct information associated with a generated or recorded signal.

Examples:

- Modulation class.
- Modulation class ID.
- Source type.
- Number of input bits.
- Number of symbols.

**M1 context:** T07 generates signal-level ground truth.

### 7.2 Label

A label is a value associated with a signal or sample that identifies its class or property.

Example:

`QPSK`

### 7.3 Class ID

A class ID is an integer representation of a class label.

The current default T07 mapping is:

| Modulation | Class ID |
|---|---:|
| BPSK | 0 |
| QPSK | 1 |
| 8PSK | 2 |
| 16QAM | 3 |

### 7.4 Metadata

Metadata is descriptive information about a signal or dataset.

Examples include:

- Signal identifier.
- Experiment identifier.
- Sample count.
- Data type.
- Sample rate.
- Modulation.
- Channel-condition information.

### 7.5 Signal-Level Metadata

Metadata describing an entire generated signal.

**M1 context:** T07 produces signal-level metadata, not individual window-level dataset records.

### 7.6 Window-Level Metadata

Metadata associated with an individual segment or window extracted from a longer signal.

Examples:

- Window ID.
- Source signal ID.
- Start sample.
- End sample.
- Modulation label.
- SNR label.

**M1 distinction:** Window-level dataset generation is not part of the current T01–T08 implementation.

### 7.7 Signal ID

A signal ID identifies an individual generated signal record.

### 7.8 Experiment ID

An experiment ID identifies the configuration or experiment associated with signal generation.

### 7.9 Schema Version

A schema version identifies the version of a metadata structure.

**M1 context:** T07 metadata uses schema version `1.0`.

### 7.10 Generation History

Generation history records information about how a signal was generated.

It can include details such as random seed and generation-stage information.

### 7.11 SigMF — Signal Metadata Format

SigMF is an open metadata format for describing sampled signal recordings.

It supports interoperability between tools working with signal data.

**M1 context:** SigMF is a reference for future metadata export. The current T07 metadata structure is not automatically SigMF-compliant.

---

## 8. Signal Analysis and Characterization

### 8.1 Time-Domain Analysis

Time-domain analysis examines signal values as a function of discrete time or sample index.

Examples:

- Mean I and Q.
- Average power.
- Peak amplitude.
- RMS amplitude.
- PAPR.

**M1 context:** Implemented in T08.

### 8.2 Frequency-Domain Analysis

Frequency-domain analysis examines the distribution of signal energy or power across frequency.

**M1 context:** T08 uses FFT-based analysis.

### 8.3 FFT — Fast Fourier Transform

FFT is an efficient algorithm for computing the Discrete Fourier Transform.

The DFT is:

$$
X[k]=\sum_{n=0}^{N-1}x[n]e^{-j2\pi kn/N}
$$

Where:

- $x[n]$ = input signal.
- $X[k]$ = frequency-domain representation.
- $N$ = number of samples.

### 8.4 DFT — Discrete Fourier Transform

The DFT converts a finite discrete-time sequence into a finite set of frequency-domain values.

### 8.5 Frequency Bin

A frequency bin is one discrete frequency location in an FFT output.

### 8.6 Frequency Resolution

Frequency resolution is the spacing between adjacent FFT frequency bins.

For sample rate $F_s$ and FFT size $N$:

$$
\Delta f=\frac{F_s}{N}
$$

### 8.7 Power Spectrum

A power spectrum describes the distribution of signal power across frequency bins.

**M1 context:** T08 calculates a normalized FFT-based power spectrum.

### 8.8 PSD — Power Spectral Density

PSD describes signal power per unit frequency.

Its unit is commonly W/Hz when the signal has a calibrated physical power interpretation.

**M1 distinction:** T08 calculates an FFT-based periodogram-style PSD when a sample rate is supplied. It does not currently implement Welch's averaged PSD method.

### 8.9 Parseval's Theorem

Parseval's theorem relates the energy or power of a signal in the time domain to its frequency-domain representation.

For the DFT convention used here:

$$
\frac{1}{N}\sum_{n=0}^{N-1}|x[n]|^2
=
\frac{1}{N^2}\sum_{k=0}^{N-1}|X[k]|^2
$$

This relationship supports the consistency check between time-domain average power and the normalized frequency-domain power spectrum.

### 8.10 RMS — Root Mean Square

RMS is a measure of the effective magnitude of a signal.

For complex samples:

$$
x_{\text{RMS}}=
\sqrt{\frac{1}{N}\sum_{n=0}^{N-1}|x[n]|^2}
$$

### 8.11 PAPR — Peak-to-Average Power Ratio

PAPR measures the ratio between peak signal power and average signal power.

$$
\operatorname{PAPR}=
\frac{P_{\text{peak}}}{P_{\text{average}}}
$$

In decibels:

$$
\operatorname{PAPR}_{dB}
=
10\log_{10}
\left(
\frac{P_{\text{peak}}}{P_{\text{average}}}
\right)
$$

### 8.12 DC Offset

DC offset is a nonzero mean component in a signal.

For complex I/Q samples, the mean complex value can be used to describe the combined I/Q offset.

### 8.13 Clipping

Clipping occurs when a signal exceeds a specified amplitude limit and is constrained by that limit.

**M1 context:** T08 can detect samples meeting or exceeding a configured clipping threshold. It does not automatically correct clipping.

### 8.14 Signal Quality

Signal quality refers to measurable characteristics that indicate whether a signal meets specified expectations.

Examples:

- Finite sample values.
- Signal power.
- DC offset.
- Clipping ratio.

**M1 context:** T08 reports quality checks and warnings. A report being complete does not necessarily mean the signal passes every quality check.

### 8.15 Constellation Analysis

Constellation analysis examines complex signal points in the I/Q plane.

It can calculate:

- Point count.
- I/Q coordinates.
- Centroids.
- Standard deviations.
- Radial statistics.

### 8.16 EVM — Error Vector Magnitude

EVM measures the difference between received or measured modulation symbols and their ideal reference symbols.

For reference symbols $s[n]$ and received symbols $r[n]$:

$$
\operatorname{EVM}_{RMS}
=
\sqrt{
\frac{\sum_n|r[n]-s[n]|^2}
{\sum_n|s[n]|^2}
}
$$

EVM percentage is:

$$
\operatorname{EVM}_{\%}=100\times\operatorname{EVM}_{RMS}
$$

EVM in dB is:

$$
\operatorname{EVM}_{dB}
=
20\log_{10}(\operatorname{EVM}_{RMS})
$$

**M1 context:** T08 calculates EVM only when the caller provides valid reference symbols and declares symbol synchronization. It does not perform automatic synchronization or carrier recovery.

### 8.17 Signal Comparison

Signal comparison evaluates differences between two signals.

T08 can calculate:

- Original and received power.
- RMS error.
- Relative RMS error.
- Correlation.
- Conditional SNR.

### 8.18 SNR — Signal-to-Noise Ratio

SNR is the ratio of signal power to noise power.

$$
\operatorname{SNR}_{dB}
=
10\log_{10}
\left(
\frac{P_{\text{signal}}}{P_{\text{noise}}}
\right)
$$

**M1 distinction:** T08 only reports comparison-based SNR when the caller explicitly identifies the comparison as additive-noise-only. M1 does not currently implement a channel simulator in T01–T08.

---

## 9. Dataset and Machine-Learning Terminology

The following terms are important for understanding the broader RF dataset workflow. Some describe future dataset-generation or machine-learning stages rather than current M1 functionality.

### 9.1 Dataset

A dataset is an organized collection of samples and associated labels or metadata.

### 9.2 Dataset Sample

A dataset sample is one individual input item used for analysis or machine learning.

For an RF classification dataset, a sample may contain a fixed-length complex I/Q sequence and associated labels.

### 9.3 Signal Segmentation

Signal segmentation divides a longer signal into smaller sections or windows.

Example:

A signal containing 1,024 samples can be divided into fixed-length windows.

**M1 distinction:** Fixed-length dataset-window segmentation is not part of the current T01–T08 implementation.

### 9.4 Window Length

Window length is the number of samples contained in one segment.

Example:

A window length of 128 means each segment contains 128 complex I/Q samples.

### 9.5 Window Overlap

Window overlap is the number of samples shared by consecutive windows.

For example:

- Window length: 128.
- Shift: 64.
- Overlap: 64 samples.

### 9.6 Training Dataset

The training dataset is used to fit model parameters.

### 9.7 Validation Dataset

The validation dataset is used to evaluate model behavior during development and support model selection.

### 9.8 Test Dataset

The test dataset is used for final evaluation on data not used for training or model selection.

### 9.9 Data Leakage

Data leakage occurs when information from an evaluation dataset improperly overlaps with information used during training.

For RF datasets, splitting windows from the same original signal across training and test sets can create source-level leakage.

A source-group split keeps related windows from the same original signal within one dataset partition.

### 9.10 Source-Level Split

A source-level split assigns complete original signals or source groups to training, validation, or test partitions before windows are distributed.

This helps prevent related windows from appearing across different partitions.

### 9.11 Modulation Classification

Modulation classification identifies the modulation scheme associated with an observed signal.

Examples:

- BPSK.
- QPSK.
- 8PSK.
- 16QAM.

**M1 distinction:** M1 generates modulation-labelled signals. It does not currently train or execute a modulation-classification model.

### 9.12 RFML — Radio Frequency Machine Learning

RFML refers to applying machine-learning methods to RF signal data.

Possible applications include:

- Modulation classification.
- Signal detection.
- Signal identification.
- RF anomaly detection.
- Unknown-signal discovery.

### 9.13 TorchSig

TorchSig is a toolkit for RF signal generation, processing, and machine-learning dataset development.

**M1 context:** TorchSig is a research and implementation reference, not a dependency or feature automatically provided by the current M1 implementation.

### 9.14 Open-Set Recognition

Open-set recognition concerns identifying known classes while recognizing that an input may belong to an unknown class not represented during training.

**M1 distinction:** Open-set recognition belongs to the broader research direction, not the current M1 implementation.

---

## 10. Configuration and Software Engineering Terms

### 10.1 YAML

YAML is a human-readable data serialization format commonly used for configuration files.

**M1 context:** T01 loads experiment configuration from YAML.

### 10.2 Configuration Manager

A component responsible for loading and organizing experiment settings.

**M1 context:** T01 provides configuration dataclasses, loading, and validation functionality.

### 10.3 Configuration Validation

Configuration validation checks whether supplied parameters satisfy expected types, allowed values, and constraints.

### 10.4 Dataclass

A Python language feature for defining classes primarily used to store structured data.

**M1 context:** T01 uses dataclasses for experiment configuration.

### 10.5 Reproducibility

Reproducibility is the ability to repeat an experiment and obtain consistent results under the same relevant conditions.

Random seeds and recorded configuration values help support reproducibility.

### 10.6 Random Seed

A random seed initializes a pseudorandom number generator.

Using the same seed with the same generator and generation procedure supports repeatable pseudorandom sequences.

**M1 context:** T02 uses NumPy's random generator with configurable seeds.

### 10.7 API — Application Programming Interface

An API defines how software components interact.

**M1 context:** Each task exposes classes and methods used by other parts of the project.

### 10.8 Unit Test

A unit test checks an individual function, class, or component.

### 10.9 Integration Test

An integration test checks whether multiple components work together correctly.

### 10.10 Functional Verification

Functional verification checks whether an implemented feature behaves according to its expected requirements.

---

## 11. Important M1 Scope Distinctions

The following table prevents confusion between existing M1 functionality and broader RF system concepts.

| Concept | Current M1 status |
|---|---|
| Random information generation | Implemented in T02 |
| Text-to-UTF-8 byte conversion | Implemented in T02 |
| Byte/symbol-to-bit conversion | Implemented in T03 |
| BPSK, QPSK, 8PSK, 16QAM | Implemented in T04 |
| Complex baseband I/Q symbols | Implemented in T04 |
| Zero-insertion upsampling | Implemented in T05 |
| RRC pulse shaping | Implemented in T06 |
| Signal-level ground truth | Implemented in T07 |
| Signal-level metadata | Implemented in T07 |
| Time/frequency-domain analysis | Implemented in T08 |
| EVM with supplied synchronized references | Implemented in T08 |
| Physical RF carrier generation | Not implemented |
| DAC and antenna transmission | Not implemented |
| Hardware RF capture and ADC | Not implemented |
| Channel simulation in T01–T08 | Not implemented |
| Signal conditioning and denoising | Not implemented |
| Fixed-length dataset window generation | Not implemented |
| ML model training | Not implemented |
| Modulation classification inference | Not implemented |
| Open-set signal recognition | Not implemented |

---

## 12. Abbreviation Reference

| Abbreviation | Full form |
|---|---|
| ADC | Analog-to-Digital Converter |
| API | Application Programming Interface |
| AWGN | Additive White Gaussian Noise |
| BPSK | Binary Phase Shift Keying |
| DFT | Discrete Fourier Transform |
| DSP | Digital Signal Processing |
| EVM | Error Vector Magnitude |
| FFT | Fast Fourier Transform |
| FIR | Finite Impulse Response |
| I/Q | In-phase / Quadrature |
| ISI | Intersymbol Interference |
| LSB | Least Significant Bit |
| ML | Machine Learning |
| MSB | Most Significant Bit |
| NPY | NumPy Array File |
| NPZ | NumPy Compressed Archive |
| PAPR | Peak-to-Average Power Ratio |
| PSD | Power Spectral Density |
| PSK | Phase Shift Keying |
| QAM | Quadrature Amplitude Modulation |
| QPSK | Quadrature Phase Shift Keying |
| RF | Radio Frequency |
| RFML | Radio Frequency Machine Learning |
| RRC | Root Raised Cosine |
| RMS | Root Mean Square |
| SNR | Signal-to-Noise Ratio |
| SPS | Samples Per Symbol |
| SigMF | Signal Metadata Format |
| T01–T08 | M1 implementation tasks |
| UTF-8 | Unicode Transformation Format — 8-bit |
| YAML | YAML Ain't Markup Language |

---

## 13. Recommended Learning Sequence

For a reader who is new to digital communication and RF signal processing, the following sequence is recommended.

1. **Information representation:** Bits, bytes, UTF-8, bit order, padding.
2. **Digital modulation:** BPSK, QPSK, 8PSK, 16QAM, constellation mapping.
3. **Complex signals:** I/Q representation, complex symbols, sample rate.
4. **Upsampling:** SPS, zero insertion, interpolation.
5. **Pulse shaping:** FIR, RRC, roll-off, filter taps, group delay, convolution.
6. **Metadata:** Ground truth, signal IDs, experiment IDs, SigMF.
7. **Signal analysis:** FFT, power, PSD, RMS, PAPR, EVM.
8. **Dataset concepts:** Segmentation, labels, training, validation, test, data leakage.

---

## 14. Related M1 Documentation

| Document | Purpose |
|---|---|
| `M1_ARCHITECTURE.md` | Overall M1 architecture and task responsibilities |
| `M1_DATA_FLOW.md` | Inputs, processing, outputs, and task-to-task data flow |
| `M1_RESEARCH_REFERENCES.md` | Research papers, standards, textbooks, and technical references |
| `T01/README.md` | Configuration management |
| `T02/README.md` | Information source management |
| `T03/README.md` | Information processing |
| `T04/README.md` | Digital modulation |
| `T05/README.md` | I/Q signal generation |
| `T06/README.md` | Pulse shaping |
| `T07/README.md` | Ground truth and metadata |
| `T08/README.md` | Signal analysis and characterization |

---

## 15. Conclusion

This glossary provides a common technical vocabulary for understanding M1.

The most important signal-generation relationship is:

**Information → Bits → Modulation Symbols → Complex I/Q → Upsampling → Pulse Shaping → Signal Metadata and Analysis**

Understanding this sequence provides the foundation for working with M1 and for extending the broader RF signal-processing and dataset-generation platform.

The glossary should be updated whenever new tasks, signal-processing methods, data formats, or research concepts are introduced.
