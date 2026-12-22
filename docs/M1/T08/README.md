# T08 — Signal Analysis and Characterization

## 1. Overview

T08 (Signal Analysis and Characterization) analyzes complex baseband I/Q waveforms generated or supplied to the M1 platform.

It calculates signal measurements, examines frequency-domain characteristics, evaluates basic signal quality, analyzes I/Q point distributions, measures pulse and filter properties, and optionally compares an original waveform with a received or processed waveform.

The main implementation components are:

- `IQInputValidator`
- `TimeDomainAnalyzer`
- `FrequencyDomainAnalyzer`
- `SignalQualityAnalyzer`
- `ConstellationAnalyzer`
- `PulseFilterAnalyzer`
- `SignalComparisonAnalyzer`
- `AnalysisReport`
- `SignalAnalysisEngine`

The main entry point is:

```python
SignalAnalysisEngine.analyze(...)
```

It coordinates the analysis components and returns a unified report.

**Important:** T08 analyzes the supplied waveform. It does not perform signal conditioning, denoising, modulation classification, channel compensation, or automatic symbol-timing recovery.

---

## 2. Problem Addressed

An I/Q waveform contains information about a signal, but the raw samples alone do not explain its characteristics or quality.

For example, suppose M1 generates a QPSK waveform and applies pulse shaping.

We may want to answer:

- How many samples are present?
- What are the average and peak signal powers?
- Is there a DC offset?
- What frequencies dominate the waveform?
- What is its estimated occupied bandwidth?
- Does the waveform contain invalid or non-finite samples?
- Are samples reaching a configured clipping threshold?
- What does the I/Q point distribution look like?
- How much does the waveform differ from an original reference?
- What filter and pulse characteristics can be measured?

T08 provides analysis components to answer these questions.

The results can help validate generated signals, inspect signal quality, compare processing stages, and prepare evidence for later RF machine-learning experiments.

---

## 3. Responsibilities

T08 is responsible for:

1. Validating complex I/Q analysis inputs.
2. Calculating time-domain measurements.
3. Calculating FFT-based frequency-domain measurements.
4. Estimating occupied bandwidth using a cumulative spectral-power interval.
5. Identifying dominant spectral peaks.
6. Detecting non-finite samples.
7. Measuring DC offset and basic signal-quality indicators.
8. Checking samples against an optional clipping threshold.
9. Analyzing I/Q point distributions.
10. Calculating reference-based EVM when synchronization and reference inputs are supplied.
11. Analyzing pulse and filter characteristics.
12. Comparing aligned original and received signals.
13. Estimating SNR under an explicitly supplied additive-noise-only assumption.
14. Combining available results into a unified analysis report.

T08 does not:

- Generate information bits.
- Perform digital modulation.
- Generate I/Q samples.
- Apply pulse shaping.
- Apply channel impairments.
- Perform denoising or signal conditioning.
- Perform carrier recovery.
- Perform timing recovery.
- Perform automatic symbol synchronization.
- Classify unknown modulation schemes.
- Generate dataset windows.
- Train machine-learning models.

---

## 4. Architecture and Components

The implementation is located in:

`src/rf_dataset_generator/signal_analysis/`

| File | Component | Responsibility |
|---|---|---|
| `input_validator.py` | `IQInputValidator` | Validates complex I/Q samples and optional sample rate. |
| `time_domain_analyzer.py` | `TimeDomainAnalyzer` | Calculates time-domain measurements. |
| `frequency_domain_analyzer.py` | `FrequencyDomainAnalyzer` | Calculates FFT-based spectrum, spectral peaks, and occupied bandwidth. |
| `signal_quality_analyzer.py` | `SignalQualityAnalyzer` | Checks basic waveform quality, non-finite samples, DC offset, and clipping threshold. |
| `constellation_analyzer.py` | `ConstellationAnalyzer` | Analyzes I/Q point distributions and optional reference EVM. |
| `pulse_filter_analyzer.py` | `PulseFilterAnalyzer` | Analyzes pulse waveforms and filter coefficients. |
| `signal_comparison_analyzer.py` | `SignalComparisonAnalyzer` | Compares aligned original and received waveforms. |
| `analysis_report.py` | `AnalysisReport` | Builds a structured report from available analysis sections. |
| `analysis_engine.py` | `SignalAnalysisEngine` | Coordinates the analysis components. |
| `__init__.py` | Package interface | Exposes the T08 analysis classes. |

### 4.1 IQInputValidator

The validator provides two methods:

```python
IQInputValidator.validate_signal(iq_samples)
IQInputValidator.validate_sample_rate(sample_rate)
```

Signal validation checks:

- Input can be converted to a NumPy array.
- The array is one-dimensional.
- The array is not empty.
- Samples are complex-valued.
- All samples are finite.

Sample-rate validation accepts `None` or a positive finite numeric value.

### 4.2 TimeDomainAnalyzer

Main method:

```python
result = TimeDomainAnalyzer.analyze(iq_samples)
```

Calculates:

- Sample count.
- I-component mean.
- Q-component mean.
- Average power.
- Peak power.
- RMS amplitude.
- Peak amplitude.
- PAPR in dB.

### 4.3 FrequencyDomainAnalyzer

Main method:

```python
result = FrequencyDomainAnalyzer.analyze(
    iq_samples,
    sample_rate=4_000_000,
    n_peaks=5,
    occupied_bandwidth_fraction=0.99,
)
```

Calculates:

- Normalized frequency axis.
- Frequency axis in Hz when sample rate is available.
- Power spectrum.
- PSD when sample rate is available.
- Dominant frequency peaks.
- Occupied bandwidth.
- Total spectral power.

### 4.4 SignalQualityAnalyzer

Main method:

```python
result = SignalQualityAnalyzer.analyze(
    iq_samples,
    clipping_threshold=2.0,
)
```

Calculates:

- Finite and invalid sample counts.
- Invalid sample ratio.
- I and Q means.
- DC-offset magnitude.
- Average power.
- Peak amplitude.
- Zero-power status.
- Optional clipping measurements.
- Quality status and warnings.

Unlike the strict input validator, this analyzer intentionally accepts non-finite samples so that it can report them.

### 4.5 ConstellationAnalyzer

Main method:

```python
result = ConstellationAnalyzer.analyze(
    iq_samples,
    symbol_synchronized=False,
    reference_symbols=None,
)
```

Calculates:

- I/Q point arrays.
- I and Q centroids.
- I and Q standard deviations.
- Radial statistics.
- Optional reference-based EVM.

The analyzer does not perform symbol synchronization. The caller must supply correctly synchronized samples and reference symbols when EVM is required.

### 4.6 PulseFilterAnalyzer

Two main methods:

```python
filter_result = PulseFilterAnalyzer.analyze_filter(
    coefficients,
    group_delay_samples=20,
)

pulse_result = PulseFilterAnalyzer.analyze_pulse(iq_samples)
```

Filter analysis includes:

- Filter length.
- Filter energy.
- Peak coefficient magnitude.
- Normalized energy.
- Symmetry.
- Optional group delay.

Pulse analysis includes:

- Sample count.
- Total energy.
- Average power.
- RMS amplitude.
- Peak amplitude.
- Peak sample index.
- Energy centroid.

### 4.7 SignalComparisonAnalyzer

Main method:

```python
result = SignalComparisonAnalyzer.compare(
    original_signal,
    received_signal,
    additive_noise_only=False,
)
```

Calculates:

- Original and received average power.
- Original and received RMS amplitude.
- Power and amplitude differences.
- Complex correlation coefficient.
- Error power.
- Relative error RMS.
- Optional SNR estimate under an additive-noise-only assumption.

The two input waveforms must have equal lengths and be aligned before comparison.

### 4.8 AnalysisReport

`AnalysisReport` combines the results into six standard sections:

1. Time domain.
2. Frequency domain.
3. Signal quality.
4. Constellation.
5. Pulse/filter.
6. Signal comparison.

It records which sections are available, which are unavailable, and the warnings generated by the analysis components.

### 4.9 SignalAnalysisEngine

`SignalAnalysisEngine` is the main coordinator.

It:

1. Validates the input context.
2. Runs signal-quality analysis first.
3. Checks for non-finite samples.
4. Runs the other analysis components when the signal is suitable.
5. Runs optional filter analysis.
6. Runs optional original-versus-received comparison.
7. Builds a unified report.

---

## 5. Time-Domain Analysis

Time-domain analysis measures the signal directly from its complex I/Q samples.

A complex sample is:

$$
x[n]=I[n]+jQ[n]
$$

The squared magnitude is:

$$
|x[n]|^2=I[n]^2+Q[n]^2
$$

### 5.1 Sample count

$$
N=\text{number of I/Q samples}
$$

For example, an array containing 128 complex samples has:

$$
N=128
$$

### 5.2 I and Q means

The mean I component is:

$$
I_{\text{mean}}=
\frac{1}{N}\sum_{n=0}^{N-1}I[n]
$$

The mean Q component is:

$$
Q_{\text{mean}}=
\frac{1}{N}\sum_{n=0}^{N-1}Q[n]
$$

These measurements can help identify a DC component in the complex baseband signal.

### 5.3 Average power

$$
P_{\text{avg}}=
\frac{1}{N}
\sum_{n=0}^{N-1}|x[n]|^2
$$

### 5.4 Peak power

$$
P_{\text{peak}}=
\max_n |x[n]|^2
$$

### 5.5 RMS amplitude

$$
A_{\text{RMS}}=
\sqrt{P_{\text{avg}}}
$$

### 5.6 Peak amplitude

$$
A_{\text{peak}}=
\max_n |x[n]|
$$

### 5.7 Peak-to-average power ratio

PAPR describes the ratio between peak power and average power.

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

If average power is zero, the current implementation returns PAPR as 0 dB.

### 5.8 Numerical example

Consider:

```python
signal = np.array(
    [
        1 + 0j,
        2 + 0j,
    ],
    dtype=np.complex128,
)
```

The sample powers are:

$$
P_1=|1|^2=1
$$

$$
P_2=|2|^2=4
$$

Average power:

$$
P_{\text{avg}}=\frac{1+4}{2}=2.5
$$

Peak power:

$$
P_{\text{peak}}=4
$$

RMS amplitude:

$$
A_{\text{RMS}}=\sqrt{2.5}\approx1.5811
$$

Peak amplitude:

$$
A_{\text{peak}}=2
$$

PAPR:

$$
\text{PAPR}_{dB}
=
10\log_{10}\left(\frac{4}{2.5}\right)
$$

$$
\text{PAPR}_{dB}\approx2.0412\text{ dB}
$$

These are the same calculations checked by the time-domain analyzer tests.

---

## 6. Frequency-Domain Analysis

Frequency-domain analysis examines how signal power is distributed across frequency.

The implementation uses the Discrete Fourier Transform through NumPy's FFT functions.

### 6.1 Discrete Fourier Transform

For a signal containing N samples:

$$
X[k]=
\sum_{n=0}^{N-1}
x[n]e^{-j2\pi kn/N}
$$

Where:

- $x[n]$ is the input complex I/Q sequence.
- $X[k]$ is the complex FFT output.
- $N$ is the number of samples.
- $k$ is the frequency-bin index.

The implementation uses:

```python
fft_values = np.fft.fftshift(
    np.fft.fft(samples)
)
```

`fftshift` moves the zero-frequency component to the center of the frequency axis.

### 6.2 Normalized frequency axis

Without a supplied sample rate, the analyzer calculates a normalized frequency axis:

```python
frequency_normalized = np.fft.fftshift(
    np.fft.fftfreq(sample_count, d=1.0)
)
```

The normalized frequency is expressed in cycles per sample.

For example, a normalized frequency of:

$$
f_n=0.125
$$

means 0.125 cycles per sample.

### 6.3 Frequency axis in Hz

If the sample rate is available:

$$
f_{\text{Hz}}=f_nF_s
$$

Where:

- $f_n$ is normalized frequency.
- $F_s$ is sample rate.

Example:

$$
f_n=0.125
$$

$$
F_s=1000\text{ Hz}
$$

Therefore:

$$
f_{\text{Hz}}=0.125\times1000
$$

$$
f_{\text{Hz}}=125\text{ Hz}
$$

If sample rate is not supplied, the frequency axis in Hz remains `None`.

### 6.4 Power spectrum

The current implementation calculates normalized power per FFT bin:

$$
P[k]=\frac{|X[k]|^2}{N^2}
$$

The total spectral power is:

$$
P_{\text{total}}=\sum_k P[k]
$$

By Parseval's relation for this normalization:

$$
\sum_k P[k]
=
\frac{1}{N}\sum_n |x[n]|^2
$$

Therefore, the sum of the power-spectrum bins equals the average sample power.

### 6.5 Power spectral density

When sample rate is known, the implementation calculates:

$$
PSD[k]=\frac{|X[k]|^2}{NF_s}
$$

The PSD is expressed in signal-power units per Hz, assuming the input sample values have a meaningful amplitude or voltage calibration.

Frequency-bin spacing is:

$$
\Delta f=\frac{F_s}{N}
$$

The integral approximation is:

$$
P_{\text{avg}}\approx
\sum_k PSD[k]\Delta f
$$

The tests check that the PSD integrates to the average signal power for a test tone.

**Important:** This implementation uses a single FFT-based periodogram. It does not use Welch's averaged periodogram method.

### 6.6 Dominant frequency peaks

The analyzer searches for local maxima in the power spectrum.

It returns up to the requested number of peaks, ordered by spectral power.

Default:

```python
n_peaks=5
```

If no local maximum is found, it falls back to the strongest frequency bin.

The returned peaks are available in:

- `dominant_frequency_peaks_normalized`
- `dominant_frequency_peaks_hz`

The Hz values remain unavailable when sample rate is not supplied.

### 6.7 Occupied bandwidth

The analyzer estimates occupied bandwidth using a central cumulative-spectral-power interval.

The default fraction is:

$$
\alpha=0.99
$$

The tail fraction on each side is:

$$
q=\frac{1-\alpha}{2}
$$

For 99%:

$$
q=\frac{1-0.99}{2}=0.005
$$

The implementation calculates cumulative normalized spectral power:

$$
C[k]=
\frac{\sum_{i=0}^{k}P[i]}
{\sum_{i=0}^{N-1}P[i]}
$$

It finds the lower and upper frequency bins corresponding to the cumulative fractions:

$$
q
$$

and

$$
1-q
$$

The estimated normalized occupied bandwidth is:

$$
B_n=f_{\text{upper}}-f_{\text{lower}}
$$

If sample rate is available:

$$
B_{\text{Hz}}=B_nF_s
$$

**Interpretation limitation:** This is a cumulative-power bandwidth estimate based on the FFT bins. It is not a regulatory occupied-bandwidth measurement or a standardized spectral-mask test.

For a zero-power signal, the current implementation returns zero occupied bandwidth.

---

## 7. Signal Quality Analysis

`SignalQualityAnalyzer` checks basic quality indicators of the complex I/Q waveform.

It is designed to report invalid samples rather than silently remove or replace them.

### 7.1 Finite and invalid samples

The analyzer identifies samples for which both I and Q are finite.

It calculates:

$$
N_{\text{invalid}}=
N_{\text{total}}-N_{\text{finite}}
$$

Invalid sample ratio:

$$
R_{\text{invalid}}=
\frac{N_{\text{invalid}}}{N_{\text{total}}}
$$

For example, if 100 samples are supplied and 5 are invalid:

$$
R_{\text{invalid}}=\frac{5}{100}=0.05
$$

The invalid sample ratio is 5%.

### 7.2 DC-offset magnitude

The analyzer calculates the I and Q means and combines them:

$$
A_{\text{DC}}=
\sqrt{
I_{\text{mean}}^2+
Q_{\text{mean}}^2
}
$$

Example:

$$
I_{\text{mean}}=2
$$

$$
Q_{\text{mean}}=3
$$

Therefore:

$$
A_{\text{DC}}=\sqrt{2^2+3^2}
$$

$$
A_{\text{DC}}=\sqrt{13}
$$

### 7.3 Zero-power detection

The analyzer checks whether average power is zero.

A zero-power signal produces a warning.

If no finite samples are available, the quality status becomes `error`.

### 7.4 Clipping-threshold analysis

Clipping analysis is optional.

The caller supplies a positive finite amplitude threshold:

```python
result = SignalQualityAnalyzer.analyze(
    iq_samples,
    clipping_threshold=1.0,
)
```

A sample is counted as clipped when:

$$
|x[n]|\geq A_{\text{threshold}}
$$

The clipped sample count is:

$$
N_{\text{clipped}}
=
\sum_n
\mathbf{1}
\left(
|x[n]|\geq A_{\text{threshold}}
\right)
$$

Clipping ratio:

$$
R_{\text{clipped}}=
\frac{N_{\text{clipped}}}{N_{\text{finite}}}
$$

If no threshold is supplied, clipping results remain `None`.

**Important:** The analyzer identifies samples meeting or exceeding a supplied threshold. It does not prove that hardware clipping occurred. The threshold must be chosen according to the signal scale and system under study.

### 7.5 Quality status

The analyzer returns one of three statuses:

| Status | Meaning |
|---|---|
| `pass` | No quality warnings were generated. |
| `warning` | One or more quality warnings were generated. |
| `error` | No finite I/Q samples are available. |

Warnings may include:

- Non-finite samples detected.
- Zero average power.
- Samples meeting or exceeding the clipping threshold.

---

## 8. Constellation Analysis

Constellation analysis examines the distribution of complex I/Q points.

A complex sample can be plotted using:

- Horizontal axis: I.
- Vertical axis: Q.

For example, ideal QPSK symbols can be represented by four points:

$$
\frac{1+j}{\sqrt{2}},
\quad
\frac{-1+j}{\sqrt{2}},
\quad
\frac{-1-j}{\sqrt{2}},
\quad
\frac{1-j}{\sqrt{2}}
$$

### 8.1 Point distribution

The analyzer returns:

- `point_count`
- `i_points`
- `q_points`

These are the real and imaginary components of the supplied samples.

### 8.2 I/Q centroids

The I centroid is:

$$
I_c=\frac{1}{N}\sum_n I[n]
$$

The Q centroid is:

$$
Q_c=\frac{1}{N}\sum_n Q[n]
$$

### 8.3 I/Q standard deviation

The analyzer calculates:

$$
\sigma_I=
\sqrt{
\frac{1}{N}
\sum_n(I[n]-I_c)^2
}
$$

$$
\sigma_Q=
\sqrt{
\frac{1}{N}
\sum_n(Q[n]-Q_c)^2
}
$$

### 8.4 Radial statistics

For each sample:

$$
r[n]=|x[n]|
$$

The analyzer calculates:

- Radial mean.
- Radial standard deviation.
- Radial minimum.
- Radial maximum.

These measurements describe the distribution of sample magnitudes.

### 8.5 Error Vector Magnitude

EVM measures the difference between measured complex samples and ideal reference samples.

The implementation requires:

- `symbol_synchronized=True`.
- A valid complex reference array.
- Equal input and reference lengths.
- Non-zero reference average power.

The error sequence is:

$$
e[n]=x_{\text{received}}[n]-x_{\text{reference}}[n]
$$

Error power:

$$
P_e=
\frac{1}{N}\sum_n|e[n]|^2
$$

Reference power:

$$
P_{\text{ref}}=
\frac{1}{N}\sum_n|x_{\text{reference}}[n]|^2
$$

RMS EVM:

$$
EVM_{\text{RMS}}=
\sqrt{\frac{P_e}{P_{\text{ref}}}}
$$

EVM percentage:

$$
EVM_{\%}=100EVM_{\text{RMS}}
$$

EVM in dB:

$$
EVM_{\text{dB}}=
20\log_{10}(EVM_{\text{RMS}})
$$

If the error is exactly zero, the implementation returns negative infinity for EVM in dB.

### 8.6 Numerical EVM example

Suppose the reference samples are:

$$
x_{\text{reference}}=[1,\ 1]
$$

The received samples are:

$$
x_{\text{received}}=[1.1,\ 0.9]
$$

The error samples are:

$$
e=[0.1,\ -0.1]
$$

Error power:

$$
P_e=\frac{0.1^2+(-0.1)^2}{2}=0.01
$$

Reference power:

$$
P_{\text{ref}}=1
$$

Therefore:

$$
EVM_{\text{RMS}}=
\sqrt{\frac{0.01}{1}}=0.1
$$

$$
EVM_{\%}=10\%
$$

$$
EVM_{\text{dB}}=20\log_{10}(0.1)=-20\text{ dB}
$$

### 8.7 Important synchronization limitation

The current analyzer does not perform:

- Symbol timing recovery.
- Carrier-frequency recovery.
- Carrier-phase recovery.
- Equalization.
- Reference-symbol alignment.
- Symbol-rate downsampling.

It calculates EVM directly between the supplied received and reference arrays after the caller confirms synchronization.

Therefore, the EVM output is meaningful only when the two arrays are already aligned and represent comparable sample positions.

Also, the analyzer reports the distribution of all supplied I/Q samples. If the input is an oversampled pulse-shaped waveform, those points are not automatically reduced to one point per symbol.

The `symbol_synchronized` flag is a caller-provided declaration, not the result of an automatic synchronization algorithm.

---

## 9. Pulse and Filter Analysis

`PulseFilterAnalyzer` provides two independent analysis operations.

### 9.1 Filter analysis

The method:

```python
PulseFilterAnalyzer.analyze_filter(
    coefficients,
    group_delay_samples=20,
)
```

calculates:

| Metric | Description |
|---|---|
| `filter_length` | Number of coefficients. |
| `filter_energy` | Sum of squared coefficient magnitudes. |
| `peak_coefficient_magnitude` | Largest coefficient magnitude. |
| `normalized_energy` | Filter energy divided by squared peak coefficient magnitude. |
| `is_symmetric` | Whether the coefficient sequence is symmetric within tolerance. |
| `group_delay_samples` | Optional supplied group delay. |

Filter energy:

$$
E_h=\sum_n|h[n]|^2
$$

Peak coefficient magnitude:

$$
h_{\text{peak}}=\max_n|h[n]|
$$

Normalized energy:

$$
E_{\text{norm}}=
\frac{E_h}{h_{\text{peak}}^2}
$$

If all coefficients are zero, normalized energy is returned as zero.

Symmetry is checked by comparing the coefficient sequence with its reversed sequence.

### 9.2 Pulse analysis

The method:

```python
PulseFilterAnalyzer.analyze_pulse(iq_samples)
```

calculates:

**Total energy:**

$$
E_x=\sum_n|x[n]|^2
$$

**Average power:**

$$
P_{\text{avg}}=
\frac{1}{N}\sum_n|x[n]|^2
$$

**RMS amplitude:**

$$
A_{\text{RMS}}=\sqrt{P_{\text{avg}}}
$$

**Peak amplitude:**

$$
A_{\text{peak}}=\max_n|x[n]|
$$

**Peak sample index:**

The index of the sample with the largest magnitude.

**Energy centroid:**

$$
n_c=
\frac{\sum_n n|x[n]|^2}
{\sum_n|x[n]|^2}
$$

The energy centroid indicates the weighted center of the waveform's energy along the sample index.

If total energy is zero, the energy centroid is returned as `None`.

---

## 10. Original-versus-Received Signal Comparison

`SignalComparisonAnalyzer` compares two complex I/Q waveforms:

- Original signal.
- Received or processed signal.

Both arrays must be one-dimensional, non-empty, finite, complex-valued, and have the same number of samples.

They must also be aligned before comparison.

### 10.1 Average power

Original:

$$
P_o=\frac{1}{N}\sum_n|x_o[n]|^2
$$

Received:

$$
P_r=\frac{1}{N}\sum_n|x_r[n]|^2
$$

Power difference:

$$
\Delta P=P_r-P_o
$$

### 10.2 RMS amplitude

$$
A_o=\sqrt{P_o}
$$

$$
A_r=\sqrt{P_r}
$$

Amplitude difference:

$$
\Delta A=A_r-A_o
$$

### 10.3 Error signal

The difference between the received and original signals is:

$$
e[n]=x_r[n]-x_o[n]
$$

Error power:

$$
P_e=\frac{1}{N}\sum_n|e[n]|^2
$$

Relative error RMS:

$$
E_{\text{relative}}=
\sqrt{\frac{P_e}{P_o}}
$$

This value is unavailable when original average power is zero.

### 10.4 Complex correlation coefficient

The analyzer first removes the mean from each signal:

$$
x_{o,c}=x_o-\overline{x_o}
$$

$$
x_{r,c}=x_r-\overline{x_r}
$$

It then calculates:

$$
\rho=
\frac{
x_{o,c}^{H}x_{r,c}
}{
\|x_{o,c}\|\|x_{r,c}\|
}
$$

Where $H$ denotes the complex conjugate transpose.

If either centered signal has zero norm, the correlation result is `None`.

### 10.5 SNR estimation

The analyzer does not automatically assume that every difference between two waveforms is noise.

The caller must explicitly set:

```python
additive_noise_only=True
```

Under this assumption:

$$
SNR=
\frac{P_o}{P_e}
$$

In decibels:

$$
SNR_{\text{dB}}=
10\log_{10}
\left(
\frac{P_o}{P_e}
\right)
$$

This estimate is available only when the original reference has non-zero average power.

If error power is zero under this assumption, the implementation returns positive infinity and status `valid_no_measurable_error`.

**Important:** If the received waveform contains filtering, gain changes, timing shifts, phase rotations, frequency offsets, nonlinear distortion, or other transformations, the difference signal is not necessarily additive noise. Do not interpret the result as physical channel SNR unless the assumptions are justified.

### 10.6 Example

Original:

$$
x_o=[1,\ 1]
$$

Received:

$$
x_r=[1.1,\ 0.9]
$$

Error:

$$
e=[0.1,\ -0.1]
$$

Original power:

$$
P_o=1
$$

Error power:

$$
P_e=0.01
$$

If the additive-noise-only assumption is appropriate:

$$
SNR_{\text{dB}}=
10\log_{10}\left(\frac{1}{0.01}\right)
$$

$$
SNR_{\text{dB}}=20\text{ dB}
$$

Without that explicit assumption, the analyzer returns SNR as unavailable.

---

## 11. Unified Analysis Report

`AnalysisReport` combines the available analysis results into a structured dictionary.

The report has six sections:

```python
{
    "time_domain": {...},
    "frequency_domain": {...},
    "signal_quality": {...},
    "constellation": {...},
    "pulse_filter": {...},
    "signal_comparison": {...}
}
```

Each section has two fields:

- `availability`
- `data`

Example of an unavailable section:

```python
{
    "availability": "unavailable",
    "data": None
}
```

Example of an available section:

```python
{
    "availability": "available",
    "data": {
        "average_power": 1.0
    }
}
```

### 11.1 Report schema

The current report structure is:

```python
{
    "schema_version": "1.0",
    "input_context": {...},
    "analysis_status": "partial",
    "summary": {
        "total_sections": 6,
        "available_sections": 5,
        "unavailable_sections": 1
    },
    "sections": {...},
    "warnings": [...]
}
```

### 11.2 Analysis status

The report uses:

| Status | Meaning |
|---|---|
| `complete` | All six report sections are available. |
| `partial` | One or more report sections are unavailable. |

This is an availability status, not a guarantee that the signal passed every quality check.

For example, a report can contain all six sections and still include a signal-quality warning.

### 11.3 Warnings

The report collects warnings from the analysis sections and additional warnings supplied by the engine.

Duplicate warning messages are not repeated.

### 11.4 Input context

The caller can supply context such as:

```python
input_context = {
    "signal_id": "EXP001_QPSK_000001",
    "experiment_id": "EXP001",
    "source": "M1",
    "format": "complex_baseband_iq",
}
```

The report preserves this context.

The engine does not automatically retrieve all T07 metadata. The caller must provide any context that should appear in the report.

---

## 12. SignalAnalysisEngine Workflow

The main method is:

```python
report = SignalAnalysisEngine.analyze(
    iq_samples,
    input_context=None,
    sample_rate=None,
    clipping_threshold=None,
    symbol_synchronized=False,
    reference_symbols=None,
    filter_coefficients=None,
    group_delay_samples=None,
    original_signal=None,
    additive_noise_only=False,
)
```

The processing sequence is:

```text
Complex baseband I/Q input
          |
          v
Input context validation
          |
          v
Signal quality analysis
          |
          v
Check for non-finite samples
          |
          +---- Invalid samples detected
          |          |
          |          v
          |    Return partial report
          |    with quality information
          |
          v
Strict I/Q and sample-rate validation
          |
          v
          +-----------------------------+
          |                             |
          v                             v
   Time-domain analysis          Frequency-domain analysis
          |                             |
          +--------------+--------------+
                         |
                         v
                Constellation analysis
                         |
                         v
                  Pulse analysis
                         |
                         v
             Optional filter analysis
                         |
                         v
           Optional signal comparison
                         |
                         v
                 AnalysisReport
                         |
                         v
                 Unified report
```

### 12.1 Default behavior

If a valid signal is supplied without an original reference:

- Time-domain analysis is available.
- Frequency-domain analysis is available.
- Signal-quality analysis is available.
- Constellation analysis is available.
- Pulse/filter analysis is available.
- Signal comparison is unavailable.

Therefore:

$$
N_{\text{available}}=5
$$

$$
N_{\text{unavailable}}=1
$$

The overall report status is `partial`.

### 12.2 With an original reference

If `original_signal` is supplied and valid:

- Signal comparison is also performed.
- All six sections can be available.

Therefore:

$$
N_{\text{available}}=6
$$

$$
N_{\text{unavailable}}=0
$$

The overall report status is `complete`.

### 12.3 When non-finite samples are present

The engine runs quality analysis first.

If invalid samples are detected:

- Signal-quality analysis remains available.
- Time-domain analysis is skipped.
- Frequency-domain analysis is skipped.
- Constellation analysis is skipped.
- Pulse/filter analysis is skipped.
- Signal comparison is skipped.

The engine returns a partial report with warnings rather than silently cleaning the waveform.

### 12.4 Optional filter analysis

Filter analysis requires:

```python
filter_coefficients=...
```

The group delay can also be supplied.

Supplying `group_delay_samples` without filter coefficients raises an error.

### 12.5 Optional signal comparison

Signal comparison requires:

```python
original_signal=...
```

The additive-noise-only assumption cannot be enabled without an original signal.

---

## 13. Complete Numerical Example

Consider a generated QPSK complex baseband waveform.

Assume:

- 120 information bits.
- QPSK modulation.
- Four samples per symbol.
- RRC pulse shaping with 41 filter taps.

### Step 1 — Number of symbols

QPSK carries two bits per symbol:

$$
N_{\text{symbols}}=\frac{120}{2}=60
$$

### Step 2 — Upsampling

With four samples per symbol:

$$
N_{\text{upsampled}}=60\times4=240
$$

### Step 3 — Pulse shaping

For 41 filter coefficients, full convolution produces:

$$
N_{\text{shaped}}=240+41-1
$$

$$
N_{\text{shaped}}=280
$$

### Step 4 — Analyze the waveform

T08 receives the 280-sample complex I/Q waveform.

It can calculate:

- Sample count: 280.
- Average power.
- Peak power.
- RMS amplitude.
- PAPR.
- Frequency spectrum.
- Dominant frequency peaks.
- Occupied bandwidth estimate.
- Signal-quality indicators.
- I/Q point statistics.
- Pulse energy and energy centroid.

### Step 5 — Optional reference comparison

If a corresponding original waveform is available and aligned, T08 can compare it with the received or processed waveform.

For example, this can help measure how much a later processing stage changed the waveform.

### Step 6 — Unified report

The engine returns one report containing the available analysis sections, summary counts, and warnings.

This report can be associated with the signal ID and experiment ID supplied through `input_context`.

---

## 14. Inputs and Outputs

### 14.1 Common I/Q input

Most T08 analysis components expect:

| Property | Requirement |
|---|---|
| Representation | Complex baseband I/Q |
| Dimensions | One-dimensional |
| Sample count | Non-zero |
| Values | Finite, except for the quality analyzer's diagnostic path |
| Data structure | NumPy array or array-convertible input |

### 14.2 Frequency-domain inputs

| Parameter | Default | Requirement |
|---|---:|---|
| `sample_rate` | `None` | Positive finite numeric value or `None`. |
| `n_peaks` | 5 | Positive integer. |
| `occupied_bandwidth_fraction` | 0.99 | Numeric value strictly between 0 and 1. |

### 14.3 Quality-analysis inputs

| Parameter | Default | Requirement |
|---|---:|---|
| `iq_samples` | Required | One-dimensional, non-empty complex array. |
| `clipping_threshold` | `None` | Positive finite numeric value or `None`. |

### 14.4 Constellation-analysis inputs

| Parameter | Default | Requirement |
|---|---:|---|
| `iq_samples` | Required | Valid complex I/Q array. |
| `symbol_synchronized` | `False` | Boolean. |
| `reference_symbols` | `None` | Optional valid complex reference array. |

### 14.5 Signal-comparison inputs

| Parameter | Default | Requirement |
|---|---:|---|
| `original_signal` | Required | Valid complex I/Q array. |
| `received_signal` | Required | Valid complex I/Q array. |
| `additive_noise_only` | `False` | Boolean. |

The original and received signals must have equal lengths and be aligned.

### 14.6 Analysis-engine inputs

The engine combines the parameters above and additionally accepts:

- `input_context`
- `filter_coefficients`
- `group_delay_samples`

Output:

A unified report dictionary with schema version `1.0`.

---

## 15. Validation and Error Handling

### 15.1 I/Q validation

The strict validator rejects:

- Empty arrays.
- Real-valued arrays.
- Multidimensional arrays.
- Non-finite complex samples.
- Invalid sample rates.

### 15.2 Frequency-domain validation

The frequency analyzer rejects:

- Invalid sample rate.
- Non-positive peak count.
- Non-integer peak count.
- Boolean peak count.
- Occupied-bandwidth fraction outside the open interval (0, 1).
- Non-finite occupied-bandwidth fraction.

### 15.3 Constellation validation

The constellation analyzer checks:

- Boolean synchronization flag.
- Valid reference signal when supplied.
- Equal received and reference lengths.
- Non-zero reference average power for EVM.

### 15.4 Signal-comparison validation

The comparison analyzer checks:

- Both input signals are valid.
- Equal sample counts.
- Boolean additive-noise-only flag.

### 15.5 Pulse/filter validation

The pulse/filter analyzer checks:

- One-dimensional coefficient array.
- Non-empty coefficients.
- Numeric and finite coefficients.
- Valid optional group delay.
- Valid complex I/Q pulse input.

### 15.6 Engine validation

The engine checks:

- `input_context` must be a dictionary.
- Sample rate must be valid.
- Filter group delay cannot be supplied without filter coefficients.
- Additive-noise-only assumption requires an original reference.

The engine does not silently remove invalid samples.

---

## 16. Connections with Other M1 Tasks

| Task | Relationship with T08 |
|---|---|
| T01 — Configuration Manager | Provides experiment settings and signal-generation context. |
| T02 — Information Source Manager | Generates the initial information data. |
| T03 — Information Processing | Converts information data into bits and provides processing metadata. |
| T04 — Modulation | Defines the modulation symbols and scheme. |
| T05 — I/Q Signal Generation | Produces complex baseband I/Q samples. |
| T06 — Pulse Shaping | Applies the RRC filter and produces pulse-shaped I/Q samples. |
| T07 — Ground Truth and Signal Metadata | Provides labels, identifiers, waveform metadata, and generation history. |
| T08 — Signal Analysis and Characterization | Measures and reports waveform characteristics and quality indicators. |

### T06 → T08

T06 supplies the pulse-shaped complex baseband waveform.

T08 can analyze its time-domain, frequency-domain, quality, constellation, and pulse characteristics.

### T07 → T08

T07 provides signal identifiers and metadata that can be supplied to T08 through `input_context`.

T08 does not automatically retrieve the T07 record. The caller must pass the required context.

### T08 → future processing stages

The analysis report can be used to:

- Validate generated signals.
- Identify invalid waveforms.
- Compare processing stages.
- Examine spectral characteristics.
- Record analysis warnings.
- Support later dataset-quality checks.

T08 does not itself perform denoising or signal conditioning.

---

## 17. Testing

The primary T08 test files are:

`tests/test_signal_analysis_input_validator.py`

Covers:

- Valid complex signals.
- Array conversion.
- Input immutability.
- Empty, real, multidimensional, and non-finite input rejection.
- Sample-rate validation.

`tests/test_time_domain_analyzer.py`

Covers:

- Known constant-power signals.
- Variable-power signals.
- I/Q means.
- Zero signal.
- Input immutability.
- Invalid signal rejection.
- Expected result fields.

`tests/test_frequency_domain_analyzer.py`

Covers:

- Normalized frequency axis.
- Dominant-frequency detection.
- Frequency detection in Hz.
- Power-spectrum and average-power consistency.
- PSD integration.
- Zero signal.
- Occupied bandwidth.
- Requested peak count.
- Invalid sample rate.
- Invalid peak count.
- Invalid bandwidth fraction.
- Input immutability.

`tests/test_signal_quality_analyzer.py`

Covers:

- Clean signal.
- Non-finite samples.
- All-invalid samples.
- Zero-power signal.
- DC offset.
- Clipping unavailable without threshold.
- Clipping detection with threshold.
- No clipping below threshold.
- Invalid threshold.
- Input immutability.

`tests/test_constellation_analyzer.py`

Covers:

- QPSK point distribution.
- I/Q centroids.
- Radial statistics.
- Unsynchronized-input behavior.
- Perfect-reference EVM.
- Known-error EVM.
- Reference-length validation.
- Zero-power reference rejection.
- Missing reference behavior.
- Input immutability.

`tests/test_pulse_filter_analyzer.py`

Covers:

- Filter measurements.
- Filter symmetry.
- Complex filter coefficients.
- Zero filter.
- Invalid coefficients.
- Group-delay validation.
- Pulse energy.
- Peak sample index.
- Energy centroid.
- Zero pulse.
- Input immutability.

`tests/test_signal_comparison_analyzer.py`

Covers:

- Identical signals.
- Power and amplitude comparison.
- Error power.
- Relative error.
- SNR unavailable without an explicit assumption.
- SNR estimation under the additive-noise-only assumption.
- Zero-error behavior.
- Zero-power reference.
- Correlation availability.
- Length mismatch.
- Invalid input signals.
- Input immutability.

`tests/test_analysis_report.py`

Covers:

- Complete report.
- Partial report.
- No analysis results.
- Warning collection.
- Duplicate warning removal.
- Input immutability.
- Deep-copy behavior.
- Invalid report inputs.

`tests/test_analysis_engine.py`

Covers:

- Integration of analysis components.
- Complete report when comparison is supplied.
- Filter analysis integration.
- Reference EVM integration.
- Non-finite input handling.
- Missing sample-rate behavior.
- Invalid sample rate.
- Invalid input context.
- Group delay without filter rejection.
- Noise assumption without original reference rejection.
- Input immutability.
- Zero-power signal.
- Input-context preservation.

**Testing distinction:** The T08 source and test files were inspected in the repository. This documentation does not claim a new test execution.

---

## 18. Current Limitations

The following points describe the current implementation.

1. The frequency-domain analyzer uses a single FFT-based periodogram rather than averaged Welch PSD estimation.
2. Occupied bandwidth is estimated using a cumulative spectral-power interval. It is not a regulatory bandwidth or spectral-mask measurement.
3. Frequency values in Hz and PSD require a valid sample rate.
4. The frequency-domain result depends on the finite input record and its FFT-bin resolution.
5. Signal-quality analysis uses a caller-provided clipping threshold. It does not determine a hardware clipping limit automatically.
6. The quality analyzer reports non-finite samples, while most other analyzers reject them.
7. Constellation analysis does not perform symbol-timing recovery or carrier recovery.
8. The constellation analyzer examines every supplied sample; it does not automatically extract one sample per symbol.
9. EVM requires caller-supplied synchronized received and reference arrays.
10. The EVM calculation does not automatically compensate for gain, phase, timing, or frequency differences.
11. Signal comparison requires equal-length, aligned waveforms.
12. SNR estimation is conditional on an explicit additive-noise-only assumption.
13. The analysis engine reports availability of sections, not an overall guarantee that the signal is suitable for ML training.
14. The analysis engine does not automatically retrieve all T07 metadata.
15. T08 does not perform signal conditioning, denoising, equalization, or modulation classification.

### Potential future improvements

These are proposals, not currently implemented features:

- Add Welch PSD estimation.
- Add configurable window functions and FFT lengths.
- Add spectral-mask and occupied-bandwidth compliance checks.
- Add automated carrier-frequency offset estimation.
- Add phase-offset estimation.
- Add symbol-timing recovery.
- Add automatic symbol-spaced constellation extraction.
- Add gain and phase alignment before EVM.
- Add EVM analysis at symbol decision instants.
- Add IQ imbalance analysis.
- Add adjacent-channel power ratio measurements.
- Add spectral flatness and other signal-quality indicators.
- Add signal-specific quality thresholds.
- Add automatic association with T07 metadata.
- Add analysis-report serialization.
- Add analysis comparison across multiple processing stages.

---

## 19. Research and Technical References

The following sources support the signal-analysis methods and concepts used by T08.

### Fourier and frequency-domain analysis

1. **NumPy — Discrete Fourier Transform (`numpy.fft`).**

   https://numpy.org/doc/stable/reference/routines.fft.html

   Reference for FFT calculation, frequency bins, amplitude and power spectra, and frequency-axis shifting.

2. **SciPy — Welch's Method (`scipy.signal.welch`).**

   https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html

   Reference for averaged periodogram-based power spectral density estimation.

   **Relevance to T08:** Useful for a future PSD-estimation improvement. The current implementation does not use Welch's method.

### Modulation quality and EVM

3. **Keysight — Making and Interpreting EVM Measurements.**

   https://www.keysight.com/mx/en/assets/7018-01305/application-notes/5989-3144.pdf

   Explains error-vector magnitude, ideal reference symbols, measured symbols, and EVM interpretation.

4. **Keysight — Understanding and Improving Error Vector Magnitude (EVM).**

   https://www.keysight.com/content/dam/keysight/en/doc/gate/application-notes/Understanding-and-Improving-Error-Vector-Magnitude-with-IQ-NC-and-ccEVM-Technologies.pdf

   Describes EVM as a modulation-quality measurement and explains the error vector between ideal and measured I/Q points.

### Digital communications and signal processing

5. Proakis, J. G., and Salehi, M. *Digital Communications*, 5th Edition. McGraw-Hill, 2008.

   Reference for digital modulation, signal quality, noise, and communication-system performance.

6. Oppenheim, A. V., Schafer, R. W., and Buck, J. R. *Discrete-Time Signal Processing*, 2nd Edition. Prentice Hall, 1999.

   Reference for Fourier analysis, discrete-time signals, filtering, and spectral measurements.

**Reference scope:** These sources support the mathematical and engineering principles used by T08. They do not imply that the current implementation is a complete standardized RF measurement instrument or receiver.

---

## 20. Source Code Reference

Main implementation:

```text
src/
└── rf_dataset_generator/
    └── signal_analysis/
        ├── __init__.py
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

Tests:

```text
tests/
├── test_signal_analysis_input_validator.py
├── test_time_domain_analyzer.py
├── test_frequency_domain_analyzer.py
├── test_signal_quality_analyzer.py
├── test_constellation_analyzer.py
├── test_pulse_filter_analyzer.py
├── test_signal_comparison_analyzer.py
├── test_analysis_report.py
└── test_analysis_engine.py
```

---

## 21. Summary

T08 analyzes and characterizes complex baseband I/Q signals generated or supplied to the M1 platform.

It provides time-domain measurements, FFT-based frequency analysis, signal-quality checks, I/Q point-distribution analysis, optional EVM, pulse/filter measurements, and original-versus-received signal comparison.

`SignalAnalysisEngine` coordinates these components and produces a unified report containing available measurements, analysis status, and warnings.

**The key distinction is that T08 measures and reports signal characteristics. It does not modify, condition, denoise, classify, or automatically synchronize the supplied waveform.**
