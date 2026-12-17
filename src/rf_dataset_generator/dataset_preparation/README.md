# M6 — RF Dataset Preparation

## 1. Overview

M6 prepares received complex I/Q signals for machine learning experiments.

It converts continuous I/Q signals into fixed-length, labeled, normalized
and validated datasets divided into training, validation and testing subsets.

## 2. Processing Pipeline

Raw Complex I/Q Signals
        |
        v
M6.1 Signal Segmentation
        |
        v
M6.2 Label Generation
        |
        v
M6.3 Signal Normalization
        |
        v
M6.4 Dataset Splitting
        |
        v
M6.5 Dataset Validation
        |
        v
Prepared RF Dataset

M6.6 Dataset Preparation Engine coordinates these components.

## 3. Module Components

### M6.1 — Signal Segmentation

File: segmentation.py

Purpose:
Divide continuous I/Q signals into fixed-length overlapping windows.

Parameters:
- window_length: Number of samples in each window.
- stride: Number of samples between consecutive window starts.

Example:
- Input signal length: 1024 samples
- Window length: 128
- Stride: 64
- Generated windows: 15

Formula:

Number of windows = floor((N - W) / S) + 1

Where:
- N = Input signal length
- W = Window length
- S = Stride

### M6.2 — Label Generation

File: label_generator.py

Purpose:
Generate ground-truth modulation labels and metadata for each signal window.

Default modulation mapping:

| Modulation | Class ID |
|---|---:|
| BPSK | 0 |
| QPSK | 1 |
| 8PSK | 2 |
| 16QAM | 3 |

Each window receives:
- experiment_id
- signal_id
- window_id
- modulation
- modulation_id
- Additional metadata supplied with the input signal

Metadata can include:
- source_group_id
- snr_db
- channel information
- Other experiment-specific information

The metadata is copied into each corresponding window label.

### M6.3 — Signal Normalization

File: normalization.py

Purpose:
Normalize I/Q windows before machine learning.

Supported methods:

1. RMS normalization
   Divides each window by its root mean square complex amplitude.

2. Peak normalization
   Divides each window by its maximum magnitude.

3. None
   Keeps the original amplitude values.

Important:
Original average power is preserved in window metadata before normalization.

Independent per-window normalization can remove absolute amplitude
information. The original power metadata is retained for later analysis.

### M6.4 — Dataset Splitting

File: dataset_splitter.py

Purpose:
Divide windows into training, validation and test subsets while preventing
related signals or recordings from appearing in different splits.

Default ratios:
- Training: 70%
- Validation: 15%
- Testing: 15%

Grouping strategy:

1. If source_group_id is available, all windows associated with that
   source group are assigned to the same split.

2. If source_group_id is unavailable, signal_id is used as the grouping key.

3. All windows from one signal remain together.

Class stratification is performed using independent groups per modulation.

The group allocation uses a largest-remainder strategy.

Important constraints:
- Each modulation requires at least three independent groups.
- The current splitter expects each source group to contain only one
  modulation class.
- A signal_id cannot be associated with multiple source groups.
- Actual window ratios can differ from requested ratios because groups
  are indivisible.

This strategy is intended to reduce data leakage between training,
validation and testing.

### M6.5 — Dataset Validation

File: dataset_validator.py

Purpose:
Check dataset correctness and integrity.

Validation includes:
- Split structure
- Expected window dimensions
- Finite numerical values
- Complex I/Q data
- Label consistency
- Expected modulation classes
- Class distribution
- Signal-level leakage
- Source-group-level leakage
- Window index consistency
- Sample count consistency
- ML-ready I/Q representation shape, dtype and numerical values
- I/Q channel consistency with original complex windows
- Modulation target shape, dtype and label alignment

Validation status:
- PASS
- WARNING
- ERROR

A source-group leakage error occurs when windows associated with the
same source group appear in multiple splits.

### M6.6 — Dataset Preparation Engine

File: dataset_preparation_engine.py

Purpose:
Coordinate all M6 components through a single interface.

Main methods:

| Method | Responsibility |
|---|---|
| add_signal() | Validate and register an input I/Q signal |
| process_signals() | Segment, label and normalize signals |
| prepare_dataset() | Split and validate the dataset |
| get_dataset() | Retrieve prepared dataset |
| get_summary() | Return dataset statistics |
| get_config() | Return configuration |
| reset() | Clear stored data |

## 4. Input Record Format

Each signal is registered using a dictionary:

    {
        "signal": complex_iq_array,
        "modulation": "BPSK",
        "signal_id": "SIG_001",
        "experiment_id": "EXP_001",
        "metadata": {
            "source_group_id": "REC_001",
            "snr_db": 10,
            "channel": "AWGN"
        }
    }

Required:
- signal
- modulation
- signal_id

Optional:
- experiment_id
- metadata

The source_group_id is supplied inside metadata, not as a top-level field.

When multiple signals originate from the same source recording,
they should share the same source_group_id.

If source_group_id is omitted, the splitter falls back to signal_id.

## 5. Output Dataset Structure

The prepared dataset contains:

    {
        "train": {
            "windows": ...,
            "X_iq": ...,
            "y_modulation": ...,
            "labels": ...,
            "indices": ...
        },
        "validation": {
            "windows": ...,
            "X_iq": ...,
            "y_modulation": ...,
            "labels": ...,
            "indices": ...
        },
        "test": {
            "windows": ...,
            "X_iq": ...,
            "y_modulation": ...,
            "labels": ...,
            "indices": ...
        },
        "class_mapping": ...,
        "validation_report": ...,
        "metadata": ...
    }

Current window representation:

Each window:
    (window_length,)

Complete window array:
    (number_of_windows, window_length)

The windows currently contain complex-valued I/Q samples.

The engine also produces a real-valued two-channel ML representation:

    X_iq: (number_of_windows, 2, window_length)

where:
- Channel 0 represents the real component (I).
- Channel 1 represents the imaginary component (Q).
- Data type: float32.

The original complex-valued windows are retained separately.

The modulation target array is:

    y_modulation: (number_of_windows,)

Data type: int64.

Class IDs:
- BPSK: 0
- QPSK: 1
- 8PSK: 2
- 16QAM: 3

The validator checks I/Q shape, dtype, finite values, channel consistency,
target shape, target dtype and alignment with modulation labels.

SNR values may be preserved as metadata when supplied. A separate
validated SNR target array is not yet part of the M6 interface.

## 6. Basic Usage

    from rf_dataset_generator.dataset_preparation import (
        DatasetPreparationEngine
    )

    engine = DatasetPreparationEngine(
        window_length=128,
        stride=64,
        normalization_method="rms"
    )

    engine.add_signal({
        "signal": iq_signal,
        "modulation": "BPSK",
        "signal_id": "SIG_001",
        "metadata": {
            "source_group_id": "REC_001",
            "snr_db": 10
        }
    })

    engine.process_signals()

    dataset = engine.prepare_dataset()

    print(engine.get_summary())

## 7. Current Implementation Scope

Implemented:
- Fixed-length overlapping segmentation
- Modulation label generation
- Metadata propagation to window labels
- RMS, peak and no normalization
- Preservation of original average power
- Source-group-aware dataset splitting
- Signal-level fallback grouping
- Signal and source-group leakage validation
- Dataset integrity validation
- Integrated dataset preparation engine
- Complex-to-real I/Q conversion
- ML-ready X_iq and y_modulation generation
- ML representation validation

Not yet included:
- RF signal augmentation
- Real-world dataset ingestion
- Time-varying channel-aware dataset preparation
- Advanced class balancing
- Multi-label classification
- Mixed-modulation source-group splitting
- Dedicated SNR target generation and validation
- Automatic dataset versioning
- Export and storage management (planned for M7)

## 8. Verification

### Historical M6 integration test

The following results are from an earlier synthetic integration experiment
and are retained as historical verification records.

- Registered signals: 20
- Modulations: 4
- Signals per modulation: 5
- Samples per signal: 512
- Window length: 128
- Stride: 64
- Total generated windows: 140

Observed split:

| Split | Signals | Windows |
|---|---:|---:|
| Train | 12 | 84 |
| Validation | 4 | 28 |
| Test | 4 | 28 |

Dataset validation:
- Total checks: 20
- Passed: 20
- Warnings: 0
- Errors: 0

Result: PASS

### Source-group leakage verification

Synthetic test:
- Source groups: 24
- Signals: 48
- Windows: 384

Observed split:

| Split | Source groups | Signals | Windows |
|---|---:|---:|---:|
| Train | 16 | 32 | 256 |
| Validation | 4 | 8 | 64 |
| Test | 4 | 8 | 64 |

Source-group overlap between splits: 0

Result: PASS

### Legacy compatibility verification

Tested records without source_group_id.

- Windows: 48
- Unique signals: 24
- Train: 32 windows
- Validation: 8 windows
- Test: 8 windows

All windows assigned exactly once.
No signal leakage detected.

Result: PASS

### Permanent automated test suite

Latest automated test run:

| Test module | Tests | Result |
|---|---:|---|
| Dataset Preparation Engine | 8 | PASS |
| Dataset Splitter | 6 | PASS |
| Dataset Validator | 17 | PASS |
| I/Q Converter | 7 | PASS |
| **Total** | **38** | **PASS** |

Command:

    PYTHONPATH=src python -m pytest -v tests/

These tests cover engine integration, segmentation and label alignment,
group-aware splitting, leakage detection, I/Q conversion and ML
representation validation.

### Permanent automated splitter tests

Test file:
tests/test_dataset_splitter.py

Test coverage:
1. Source groups never cross splits.
2. Legacy records fall back to signal grouping.
3. Splitting is reproducible.
4. A signal cannot belong to multiple source groups.
5. A source group cannot contain multiple modulation classes.
6. Each modulation requires at least three independent groups.

Result:
6 tests passed.

Note:
These results demonstrate software integration and data-integrity testing
using synthetic complex-valued signals. They do not establish RF realism
or modulation-classification performance.
