# M1 — Research Papers, Standards and Technical References

**Document:** M1 Research References  
**Version:** 1.0  
**Status:** Research documentation  
**Scope:** M1 tasks T01–T08

---

## 1. Introduction

This document collects the research papers, textbooks, technical standards, and software documentation relevant to M1 (RF Signal Generation and Dataset Generation).

The purpose is to:

1. Maintain a central reference library for M1.
2. Identify the technical foundations of each task.
3. Connect implemented methods with appropriate references.
4. Support future research and development.
5. Help identify possible improvements and extensions.

The references are organized by technical area and mapped to the relevant M1 tasks.

**Important:** A reference supporting a mathematical concept does not mean that M1 implements every method described in that reference. The current implementation scope is described separately from potential future work.

---

## 2. Reference Categories

The references are divided into the following categories:

| Category | Related M1 tasks |
|---|---|
| Configuration and software architecture | T01 |
| Random data generation and source representation | T02 |
| Bit representation and information processing | T03 |
| Digital modulation and constellation mapping | T04 |
| Discrete-time upsampling and complex I/Q representation | T05 |
| Pulse shaping and RRC filtering | T06 |
| Signal metadata and RF datasets | T07 |
| Frequency-domain and signal-quality analysis | T08 |
| General digital communications and signal processing | T01–T08 |

---

## 3. Configuration and Software Architecture — T01

T01 provides structured experiment configuration, YAML loading, Python dataclasses, and parameter validation.

### 3.1 YAML specification

**Reference 1**

YAML Language Development Team. *YAML Ain't Markup Language (YAML) Version 1.2.2*. 2021.

Official specification:

https://yaml.org/spec/1.2.2/

**Relevance to T01**

- YAML document structure.
- Configuration representation.
- Mapping and sequence structures.
- Scalar values and data types.

### 3.2 PyYAML

**Reference 2**

PyYAML Documentation.

https://pyyaml.org/wiki/PyYAMLDocumentation

**Relevance to T01**

- Loading YAML configuration files.
- Converting YAML structures into Python objects.
- Safe YAML loading.

### 3.3 Python dataclasses

**Reference 3**

Python Software Foundation. *Python Dataclasses Documentation*.

https://docs.python.org/3.13/library/dataclasses.html

**Relevance to T01**

- Structured configuration objects.
- Dataclass fields and defaults.
- Organizing experiment parameters.

**Implementation relationship:** These are software and configuration references, not RF signal-processing research papers.

---

## 4. Random Data Generation and Source Representation — T02

T02 generates information data using random bits, random bytes, random symbol indices, and text.

### 4.1 NumPy random generator

**Reference 4**

NumPy Documentation — Random sampling and Generator API.

https://numpy.org/doc/stable/reference/random/generator.html

**Relevance to T02**

- Pseudorandom number generation.
- Random generator objects.
- Reproducible random generation through seeds.

### 4.2 NumPy integer generation

**Reference 5**

NumPy Documentation — `Generator.integers()`.

https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html

**Relevance to T02**

- Generating random integer values.
- Generating byte and symbol values.
- Controlling integer ranges.

### 4.3 UTF-8 text encoding

**Reference 6**

Yergeau, F. *UTF-8, a transformation format of ISO 10646*. RFC 3629, Internet Engineering Task Force, 2003.

https://www.rfc-editor.org/rfc/rfc3629

**Relevance to T02**

- Converting Unicode text into UTF-8 bytes.
- Representing text as byte sequences.
- Understanding the relationship between characters and encoded bytes.

### 4.4 Python abstract base classes

**Reference 7**

Python Software Foundation — Abstract Base Classes.

https://docs.python.org/3/library/abc.html

**Relevance to T02**

- Common interfaces for information sources.
- Abstract source classes.
- Extensible source implementations.

---

## 5. Bit Representation and Information Processing — T03

T03 converts byte and symbol representations into binary information suitable for modulation.

### 5.1 NumPy unpackbits

**Reference 8**

NumPy Documentation — `numpy.unpackbits()`.

https://numpy.org/doc/stable/reference/generated/numpy.unpackbits.html

**Relevance to T03**

- Converting byte values into individual bits.
- MSB-first and LSB-first bit ordering.
- Representing information as binary-valued arrays.

### 5.2 NumPy frombuffer

**Reference 9**

NumPy Documentation — `numpy.frombuffer()`.

https://numpy.org/doc/stable/reference/generated/numpy.frombuffer.html

**Relevance to T03**

- Interpreting byte buffers as NumPy arrays.
- Understanding byte-oriented data representation.

### 5.3 UTF-8 encoding

**Reference 10**

Yergeau, F. *UTF-8, a transformation format of ISO 10646*. RFC 3629, Internet Engineering Task Force, 2003.

https://www.rfc-editor.org/rfc/rfc3629

**Relevance to T03**

- Understanding the byte representation of text.
- Processing UTF-8 encoded information before binary conversion.

### 5.4 Digital communication fundamentals

**Reference 11**

Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.

**Relevance to T03**

- Binary information representation.
- Bit-to-symbol relationships.
- Preparation of digital information for modulation.

---

## 6. Digital Modulation — T04

T04 maps information bits to complex constellation symbols.

The current implementation supports:

- BPSK.
- QPSK.
- 8PSK.
- 16QAM.

### 6.1 Digital Communications

**Reference 12**

Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.

**Relevant topics**

- Digital modulation.
- Phase-shift keying.
- Quadrature amplitude modulation.
- Constellation diagrams.
- Signal-space representation.
- Communication-system performance.

### 6.2 Digital Communications: Fundamentals and Applications

**Reference 13**

Sklar, B. *Digital Communications: Fundamentals and Applications*, 2nd Edition. Prentice Hall, 2001.

**Relevant topics**

- Digital modulation fundamentals.
- Signal-space representation.
- PSK and QAM.
- Communication-system performance.

### 6.3 Gray coding

**Reference 14**

Gray, F. *Pulse Code Communication*. U.S. Patent 2,632,058, 1953.

**Relevance to T04**

- Historical reference associated with Gray coding.
- Adjacent codewords differing by one bit.
- Motivation for Gray-coded constellation mappings.

### 6.4 Digital signal representation

**Reference 15**

Proakis, J. G., and Manolakis, D. G. *Digital Signal Processing: Principles, Algorithms, and Applications*, 4th Edition. Pearson, 2007.

**Relevance to T04**

- Complex-valued discrete-time signal representation.
- Digital signal-processing foundations.

---

## 7. I/Q Signal Generation and Upsampling — T05

T05 performs zero-insertion upsampling of complex modulation symbols.

### 7.1 Discrete-Time Signal Processing

**Reference 16**

Oppenheim, A. V., Schafer, R. W., and Buck, J. R. *Discrete-Time Signal Processing*, 2nd Edition. Prentice Hall, 1999.

**Relevant topics**

- Discrete-time sequences.
- Multirate signal processing.
- Integer-factor upsampling.
- Interpolation.
- Digital filtering.

### 7.2 Sampling-rate alteration and upsampling

**Reference 17**

Sezen, U. *Digital Signal Processing — Sampling Rate Alteration and Upsampling*. Hacettepe University lecture material.

https://www.ee.hacettepe.edu.tr/~usezen/eem401/time_domain1-2p.pdf

**Relevance to T05**

- Upsampling by inserting zero-valued samples.
- Relationship between input and output sampling rates.

### 7.3 Digital signal processing — Interpolation

**Reference 18**

Tan F. Wong. *Foundations of Digital Signal Processing — Interpolation*.

https://tanfwong.github.io/dsp_notes/ch7/interp.html

**Relevance to T05**

- Mathematical definition of upsampling.
- Zero insertion.
- Relationship between upsampling and interpolation filtering.

### 7.4 Complex I/Q representation

**Reference 19**

Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.

**Relevance to T05**

- Complex signal representation.
- In-phase and quadrature components.
- Digital communication signal models.

**Implementation distinction:** T05 currently performs zero insertion. It does not itself perform interpolation filtering or pulse shaping; the latter belongs to T06.

---

## 8. Pulse Shaping and RRC Filtering — T06

T06 designs and applies a Root Raised Cosine FIR filter.

### 8.1 Analog Devices pulse-shaping reference

**Reference 20**

Analog Devices. *AN-922: Digital Pulse-Shaping Filter Basics*.

https://www.analog.com/en/resources/app-notes/an-922.html

**Relevant topics**

- Digital pulse shaping.
- Raised-cosine filtering.
- Roll-off factor.
- Transmitter and receiver filtering.

### 8.2 MathWorks RRC and raised-cosine filter design

**Reference 21**

MathWorks. *Raised Cosine FIR Filters — `rcosdesign`*.

https://www.mathworks.com/help/signal/ref/rcosdesign.html

**Relevant topics**

- Finite-length raised-cosine filters.
- Square-root raised-cosine filter design.
- Filter span.
- Samples per symbol.
- Roll-off factor.

### 8.3 Raised-cosine filtering

**Reference 22**

MathWorks. *Raised Cosine Filtering*.

https://www.mathworks.com/help/comm/ug/raised-cosine-filtering.html

**Relevant topics**

- Roll-off factor.
- Square-root raised-cosine filtering.
- Transmitter and receiver filter relationship.
- Pulse shaping and intersymbol interference.

### 8.4 Discrete-Time Signal Processing

**Reference 23**

Oppenheim, A. V., Schafer, R. W., and Buck, J. R. *Discrete-Time Signal Processing*, 2nd Edition. Prentice Hall, 1999.

**Relevant topics**

- FIR filters.
- Discrete-time convolution.
- Linear-phase filter properties.
- Filter impulse responses.

### 8.5 Digital Communications

**Reference 24**

Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.

**Relevant topics**

- Nyquist pulse shaping.
- Raised-cosine pulse design.
- Intersymbol interference.
- Digital communication systems.

**Implementation relationship:** These sources explain the theory and design principles behind the RRC filter used in T06. They do not imply that the implementation is a complete standardized transmitter and receiver.

---

## 9. Signal Metadata and RF Datasets — T07

T07 creates signal-level ground truth and metadata.

### 9.1 Signal Metadata Format

**Reference 25**

Signal Metadata Format (SigMF), Specification v1.2.6.

Official specification:

https://sigmf.org/

**Relevant topics**

- Signal recording metadata.
- Sample representation.
- Sample rate.
- Recording information.
- Signal-related metadata.

**Relevance to T07**

SigMF is a useful interoperability reference for future metadata export.

The current T07 metadata dictionary is not automatically SigMF-compliant.

### 9.2 SigMF GitHub repository

**Reference 26**

SigMF GitHub Repository.

https://github.com/sigmf/SigMF

**Relevance to T07**

- Metadata examples.
- Recording representation.
- Interoperability resources.
- Reference implementations.

### 9.3 Large-scale RF signal classification

**Reference 27**

Boegner, L., Gulati, M., Vanhoy, G., Vallance, P., Comar, B., Kokalj-Filipovic, S., Lennon, C., and Miller, R. D. (2022). *Large Scale Radio Frequency Signal Classification.*

GNU Radio Conference proceedings.

https://arxiv.org/abs/2207.09918

This work introduces the Sig53 dataset and TorchSig toolkit for large-scale synthetic RF signal classification.

**Relevance to T07**

- Structured signal classes.
- RF dataset diversity.
- Signal-processing context.
- Metadata and dataset organization.

### 9.4 TorchSig

**Reference 28**

TorchSig — A PyTorch Signals Toolkit.

https://torchsig.com/

**Relevance to T07**

- RF signal datasets.
- Signal-processing transforms.
- Impairment models.
- Machine-learning dataset tools.

**Implementation distinction:** SigMF and TorchSig are references for interoperability and future development. T07 does not currently implement the complete SigMF standard or TorchSig functionality.

---

## 10. Signal Analysis and Characterization — T08

T08 calculates time-domain, frequency-domain, signal-quality, constellation, pulse/filter, and comparison measurements.

### 10.1 NumPy Fourier analysis

**Reference 29**

NumPy Documentation — Discrete Fourier Transform (`numpy.fft`).

https://numpy.org/doc/stable/reference/routines.fft.html

**Relevant topics**

- Discrete Fourier Transform.
- FFT computation.
- Frequency-bin generation.
- Frequency-axis shifting.
- Frequency-domain signal analysis.

**Relevance to T08**

Supports the FFT and frequency-axis calculations used by the frequency-domain analyzer.

### 10.2 Welch power spectral density estimation

**Reference 30**

SciPy Documentation — `scipy.signal.welch`.

https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html

**Relevant topics**

- Periodogram-based PSD estimation.
- Averaging periodograms.
- Segmenting signals.
- Windowing.

**Relevance to T08**

This is a useful reference for a possible future PSD improvement.

The current T08 frequency analyzer uses a single FFT-based periodogram, not Welch's averaged method.

### 10.3 Error Vector Magnitude

**Reference 31**

Keysight. *Making and Interpreting EVM Measurements*.

https://www.keysight.com/mx/en/assets/7018-01305/application-notes/5989-3144.pdf

**Relevant topics**

- Error Vector Magnitude.
- Ideal reference symbols.
- Measured I/Q symbols.
- Modulation-quality interpretation.

**Relevance to T08**

Supports the reference-based EVM calculations in the constellation analyzer.

### 10.4 Understanding and improving EVM

**Reference 32**

Keysight. *Understanding and Improving Error Vector Magnitude (EVM)*.

https://www.keysight.com/content/dam/keysight/en/doc/gate/application-notes/Understanding-and-Improving-Error-Vector-Magnitude-with-IQ-NC-and-ccEVM-Technologies.pdf

**Relevant topics**

- EVM as a modulation-quality measurement.
- Error vectors between ideal and measured I/Q points.
- Modulation-quality interpretation.

### 10.5 Digital Communications

**Reference 33**

Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.

**Relevant topics**

- Digital modulation.
- Noise.
- Communication-system performance.
- Signal quality.

### 10.6 Discrete-Time Signal Processing

**Reference 34**

Oppenheim, A. V., Schafer, R. W., and Buck, J. R. *Discrete-Time Signal Processing*, 2nd Edition. Prentice Hall, 1999.

**Relevant topics**

- Fourier analysis.
- Discrete-time signals.
- Filtering.
- Spectral measurements.

**Implementation distinction:** The current T08 implementation is an analysis component, not a complete standardized RF measurement instrument or receiver.

---

## 11. Cross-Task Reference Mapping

The following table provides a consolidated view of the references and their relationship to the M1 tasks.

| Reference area | Main references | Related tasks |
|---|---|---|
| YAML and configuration | YAML 1.2.2, PyYAML, Python dataclasses | T01 |
| Random data generation | NumPy Generator API | T02 |
| Text and byte representation | RFC 3629 | T02, T03 |
| Bit conversion | NumPy `unpackbits`, `frombuffer` | T03 |
| Digital modulation | Proakis, Sklar | T03, T04 |
| Gray coding | Gray patent | T04 |
| Upsampling | Oppenheim, Sezen, Wong | T05 |
| Complex I/Q representation | Proakis | T04, T05 |
| RRC pulse shaping | Analog Devices AN-922, MathWorks | T06 |
| FIR filtering and convolution | Oppenheim, Proakis | T06 |
| Signal metadata | SigMF | T07 |
| RF dataset development | Sig53, TorchSig | T07 |
| FFT and PSD | NumPy, SciPy | T08 |
| EVM | Keysight application notes | T08 |
| General communications | Proakis, Sklar | T01–T08 |
| General DSP | Oppenheim, Proakis and Manolakis | T01–T08 |

---

## 12. Implemented Methods Versus Future Research Directions

It is important to distinguish references that support the current implementation from references that may guide future work.

### 12.1 Current implementation

| Area | Current M1 implementation | Supporting references |
|---|---|---|
| Configuration | YAML loading and dataclass-based configuration | YAML, PyYAML, Python |
| Information generation | Random bits, bytes, symbols, and UTF-8 text | NumPy, RFC 3629 |
| Information processing | Byte-to-bit and symbol-to-bit conversion | NumPy, Proakis |
| Modulation | BPSK, QPSK, 8PSK, 16QAM | Proakis, Sklar |
| Upsampling | Zero-insertion upsampling | Oppenheim, Sezen, Wong |
| Pulse shaping | RRC FIR filter and full convolution | Analog Devices, MathWorks, Oppenheim |
| Metadata | Signal-level labels and metadata | SigMF as an interoperability reference |
| Signal analysis | FFT, power, PSD, EVM, and waveform measurements | NumPy, Keysight, Proakis, Oppenheim |

### 12.2 Potential future research directions

| Research direction | Useful references | Possible future capability |
|---|---|---|
| Standardized metadata exchange | SigMF | SigMF-compatible metadata export |
| Large-scale synthetic RF datasets | TorchSig / Sig53 | More diverse signal and impairment generation |
| Improved PSD estimation | SciPy Welch | Averaged PSD estimation |
| Standardized modulation-quality testing | Keysight EVM material | More complete EVM measurement and alignment |
| Advanced pulse-shaping methods | Proakis, Oppenheim | Additional pulse shapes and receiver filtering |
| Advanced signal classification | Sig53 and related RFML literature | ML-based modulation recognition and open-set classification |

These are possible extensions, not claims about existing M1 functionality.

---

## 13. Recommended Reading Order

For understanding M1 from the fundamentals, the following reading sequence is recommended.

### Stage 1 — Information and digital communication

1. RFC 3629 — UTF-8.
2. NumPy `unpackbits()` documentation.
3. Proakis and Salehi — *Digital Communications*.

Focus:

- How text becomes bytes.
- How bytes become bits.
- How bits are grouped into modulation symbols.

### Stage 2 — Modulation and I/Q signals

4. Proakis and Salehi — digital modulation chapters.
5. Sklar — digital modulation and signal-space representation.
6. Oppenheim and Schafer — discrete-time signal processing.

Focus:

- BPSK.
- QPSK.
- PSK.
- QAM.
- Complex baseband representation.
- Discrete-time upsampling.

### Stage 3 — Pulse shaping

7. Analog Devices AN-922.
8. MathWorks raised-cosine filtering.
9. Oppenheim and Schafer — FIR filtering and convolution.

Focus:

- Nyquist pulse shaping.
- RRC filter.
- Roll-off factor.
- Filter span.
- Group delay.
- Intersymbol interference.

### Stage 4 — Metadata and RF datasets

10. SigMF specification.
11. Sig53 / TorchSig paper.
12. TorchSig documentation.

Focus:

- Signal metadata.
- RF dataset organization.
- Signal labels.
- Dataset diversity.

### Stage 5 — Signal analysis

13. NumPy FFT documentation.
14. SciPy Welch documentation.
15. Keysight EVM application notes.

Focus:

- FFT.
- PSD.
- Signal power.
- Constellation analysis.
- EVM.
- Signal-quality evaluation.

---

## 14. Citation and Research Usage Guidelines

When using these references in M1 research papers, technical reports, or academic presentations:

1. Cite the original publication or official technical specification whenever possible.
2. Cite software documentation when describing a specific library function.
3. Cite research papers when discussing research contributions, datasets, or proposed methods.
4. Do not describe a textbook as the source of a particular implementation unless that relationship has been established.
5. Distinguish mathematical foundations from implementation details.
6. Record the version of standards and software documentation used.
7. Verify the final bibliographic details before submitting academic work.
8. Do not claim that M1 reproduces an existing research paper unless the implementation and experimental methodology have been compared carefully.

---

## 15. Conclusion

The M1 implementation is based on established concepts from digital communications, discrete-time signal processing, software configuration, numerical computation, and RF dataset research.

The references in this document provide a central technical foundation for understanding and extending T01–T08.

They also provide starting points for future work involving standardized metadata, more diverse RF datasets, improved spectral analysis, and advanced modulation-quality measurements.

**The key distinction is that the references support the technical principles and future research directions, while the individual task READMEs define what is actually implemented in the current M1 codebase.**
