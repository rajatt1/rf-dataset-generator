
# M6 — RF Dataset Preparation

## 1. Overview

M6 prepares received complex I/Q signals for machine learning experiments.

It converts continuous I/Q signals into labeled, normalized, validated
datasets divided into training, validation, and testing subsets.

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
Generate metadata and class labels for each signal window.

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
- Additional metadata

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

### M6.4 — Dataset Splitting

File: dataset_splitter.py

Purpose:
Divide windows into training, validation, and test subsets.

Default ratios:
- Training: 70%
- Validation: 15%
- Testing: 15%

The splitter uses signal-level grouping to prevent windows
from the same original signal appearing in different splits.

Class stratification is also considered.

Note:
Actual ratios can differ from requested ratios because
signals are assigned as indivisible groups.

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
- Signal leakage
- Window index consistency
- Sample count consistency

Validation status:
- PASS
- WARNING
- ERROR

### M6.6 — Dataset Preparation Engine

File: dataset_preparation_engine.py

Purpose:
Coordinate all M6 components through a single interface.

Main methods:

| Method | Responsibility |
|---|---|
| add_signal() | Register an input I/Q signal |
| process_signals() | Segment, label, and normalize |
| prepare_dataset() | Split and validate |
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
            "source": "synthetic"
        }
    }

Required:
- signal
- modulation
- signal_id

Optional:
- experiment_id
- metadata

## 5. Output Dataset Structure

The prepared dataset contains:

    {
        "train": {
            "windows": ...,
            "labels": ...,
            "indices": ...
        },
        "validation": {
            "windows": ...,
            "labels": ...,
            "indices": ...
        },
        "test": {
            "windows": ...,
            "labels": ...,
            "indices": ...
        },
        "class_mapping": ...,
        "validation_report": ...,
        "metadata": ...
    }

Each window has shape:

    (window_length,)

The complete window array has shape:

    (number_of_windows, window_length)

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
        "signal_id": "SIG_001"
    })

    engine.process_signals()

    dataset = engine.prepare_dataset()

    print(engine.get_summary())

## 7. Current Implementation Scope

Implemented:
- Fixed-length overlapping segmentation
- Modulation label generation
- RMS, peak, and no normalization
- Signal-group-aware dataset splitting
- Dataset integrity validation
- Integrated dataset preparation engine

Not yet included:
- RF signal augmentation
- Real-world dataset ingestion
- Time-varying channel-aware dataset preparation
- Advanced class balancing
- Multi-label classification
- Automatic dataset versioning
- Export and storage management (planned for M7)

## 8. Verification

M6 integration test:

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

Note:
These results demonstrate software integration and data-integrity
testing using synthetic complex-valued signals. They do not establish
RF realism or modulation-classification performance.
