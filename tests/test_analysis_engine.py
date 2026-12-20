import numpy as np
import pytest

from rf_dataset_generator.signal_analysis.analysis_engine import (
    SignalAnalysisEngine,
)


def make_tone(frequency=0.125, sample_count=128):
    n = np.arange(sample_count)
    return np.exp(2j * np.pi * frequency * n)


def test_engine_runs_available_analysis_components():
    signal = make_tone()

    report = SignalAnalysisEngine.analyze(
        signal,
        input_context={
            "signal_id": "test_001",
            "source": "M1",
        },
        sample_rate=1000.0,
    )

    assert report["analysis_status"] == "partial"
    assert report["summary"]["available_sections"] == 5
    assert report["summary"]["unavailable_sections"] == 1

    sections = report["sections"]

    assert sections["time_domain"]["availability"] == "available"
    assert sections["frequency_domain"]["availability"] == "available"
    assert sections["signal_quality"]["availability"] == "available"
    assert sections["constellation"]["availability"] == "available"
    assert sections["pulse_filter"]["availability"] == "available"
    assert sections["signal_comparison"]["availability"] == "unavailable"


def test_engine_produces_complete_report_with_comparison():
    signal = make_tone()

    report = SignalAnalysisEngine.analyze(
        signal,
        input_context={"signal_id": "test_002"},
        sample_rate=1000.0,
        original_signal=signal.copy(),
    )

    assert report["analysis_status"] == "complete"
    assert report["summary"]["available_sections"] == 6
    assert report["summary"]["unavailable_sections"] == 0

    comparison = report["sections"]["signal_comparison"]["data"]

    assert comparison["error_power"] == pytest.approx(0.0)


def test_engine_integrates_filter_analysis():
    signal = make_tone()

    report = SignalAnalysisEngine.analyze(
        signal,
        filter_coefficients=np.array([1.0, 2.0, 1.0]),
        group_delay_samples=1.0,
    )

    pulse_filter = report["sections"]["pulse_filter"]["data"]

    assert pulse_filter["filter_analysis"]["filter_length"] == 3
    assert pulse_filter["filter_analysis"]["filter_energy"] == pytest.approx(
        6.0
    )


def test_engine_integrates_reference_evm():
    reference = np.array(
        [1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j],
        dtype=np.complex128,
    )

    received = reference * 1.1

    report = SignalAnalysisEngine.analyze(
        received,
        symbol_synchronized=True,
        reference_symbols=reference,
    )

    constellation = report["sections"]["constellation"]["data"]

    assert constellation["evm_percent"] == pytest.approx(10.0)
    assert constellation["analysis_status"] == "complete"


def test_engine_handles_non_finite_input_without_cleaning():
    signal = np.array(
        [1 + 1j, 2 + 2j, complex(float("nan"), 1)],
        dtype=np.complex128,
    )
    original = signal.copy()

    report = SignalAnalysisEngine.analyze(signal)

    assert report["analysis_status"] == "partial"
    assert report["summary"]["available_sections"] == 1
    assert report["summary"]["unavailable_sections"] == 5

    quality = report["sections"]["signal_quality"]["data"]

    assert quality["invalid_sample_count"] == 1
    assert quality["quality_status"] == "warning"

    assert (
        report["sections"]["time_domain"]["availability"]
        == "unavailable"
    )

    np.testing.assert_equal(signal, original)


def test_engine_reports_missing_sample_rate_correctly():
    signal = make_tone()

    report = SignalAnalysisEngine.analyze(signal)

    frequency = report["sections"]["frequency_domain"]["data"]

    assert frequency["frequency_axis_hz"] is None
    assert frequency["psd"] is None
    assert frequency["frequency_axis_normalized"] is not None


def test_engine_rejects_invalid_sample_rate():
    signal = make_tone()

    with pytest.raises(ValueError):
        SignalAnalysisEngine.analyze(
            signal,
            sample_rate=0,
        )


def test_engine_rejects_invalid_input_context():
    signal = make_tone()

    with pytest.raises(TypeError):
        SignalAnalysisEngine.analyze(
            signal,
            input_context="invalid",
        )


def test_engine_rejects_group_delay_without_filter():
    signal = make_tone()

    with pytest.raises(ValueError):
        SignalAnalysisEngine.analyze(
            signal,
            group_delay_samples=2.0,
        )


def test_engine_rejects_noise_assumption_without_original():
    signal = make_tone()

    with pytest.raises(ValueError):
        SignalAnalysisEngine.analyze(
            signal,
            additive_noise_only=True,
        )


def test_engine_preserves_input_signal():
    signal = make_tone()
    original = signal.copy()

    SignalAnalysisEngine.analyze(signal)

    np.testing.assert_array_equal(signal, original)


def test_engine_handles_zero_power_signal():
    signal = np.zeros(32, dtype=np.complex128)

    report = SignalAnalysisEngine.analyze(signal)

    quality = report["sections"]["signal_quality"]["data"]
    time_domain = report["sections"]["time_domain"]["data"]

    assert quality["is_zero_power"] is True
    assert time_domain["average_power"] == 0.0
    assert report["analysis_status"] == "partial"


def test_engine_preserves_input_context():
    signal = make_tone()
    context = {
        "signal_id": "signal_100",
        "source": "M2",
        "format": "SigMF",
    }

    report = SignalAnalysisEngine.analyze(
        signal,
        input_context=context,
    )

    assert report["input_context"] == context
