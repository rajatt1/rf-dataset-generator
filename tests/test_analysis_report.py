import pytest

from rf_dataset_generator.signal_analysis.analysis_report import (
    AnalysisReport,
)


def test_report_with_all_sections_available():
    result = {"average_power": 1.0}

    report = AnalysisReport.build(
        input_context={"signal_id": "signal_001"},
        time_domain=result,
        frequency_domain={"dominant_frequency_peaks_normalized": [0.1]},
        signal_quality={"quality_status": "pass", "warnings": []},
        constellation={"point_count": 128},
        pulse_filter={"filter": {"filter_length": 41}},
        signal_comparison={"error_power": 0.01},
    )

    assert report["schema_version"] == "1.0"
    assert report["analysis_status"] == "complete"
    assert report["summary"]["total_sections"] == 6
    assert report["summary"]["available_sections"] == 6
    assert report["summary"]["unavailable_sections"] == 0


def test_report_with_missing_sections_is_partial():
    report = AnalysisReport.build(
        input_context={"signal_id": "acquired_001"},
        time_domain={"average_power": 1.0},
        signal_quality={"quality_status": "pass"},
    )

    assert report["analysis_status"] == "partial"
    assert report["summary"]["available_sections"] == 2
    assert report["summary"]["unavailable_sections"] == 4

    assert (
        report["sections"]["frequency_domain"]["availability"]
        == "unavailable"
    )
    assert report["sections"]["frequency_domain"]["data"] is None


def test_report_with_no_analysis_results():
    report = AnalysisReport.build(
        input_context={"source": "M2"}
    )

    assert report["analysis_status"] == "partial"
    assert report["summary"]["available_sections"] == 0
    assert report["summary"]["unavailable_sections"] == 6


def test_section_warnings_are_collected():
    report = AnalysisReport.build(
        input_context={"signal_id": "signal_002"},
        signal_quality={
            "quality_status": "warning",
            "warnings": ["DC offset detected."],
        },
        constellation={
            "analysis_status": "partial",
            "warnings": ["Symbol synchronization unavailable."],
        },
    )

    assert "DC offset detected." in report["warnings"]
    assert (
        "Symbol synchronization unavailable."
        in report["warnings"]
    )


def test_additional_warnings_are_preserved():
    report = AnalysisReport.build(
        input_context={"signal_id": "signal_003"},
        additional_warnings=["Sample rate metadata unavailable."],
    )

    assert (
        "Sample rate metadata unavailable."
        in report["warnings"]
    )


def test_duplicate_warnings_are_not_repeated():
    report = AnalysisReport.build(
        input_context={},
        time_domain={
            "warnings": ["Signal warning."]
        },
        signal_quality={
            "warnings": ["Signal warning."]
        },
        additional_warnings=["Signal warning."],
    )

    assert report["warnings"].count("Signal warning.") == 1


def test_original_input_data_is_not_modified():
    input_context = {"signal_id": "signal_004"}
    time_domain = {"average_power": 2.0}

    AnalysisReport.build(
        input_context=input_context,
        time_domain=time_domain,
    )

    assert input_context == {"signal_id": "signal_004"}
    assert time_domain == {"average_power": 2.0}


def test_report_data_is_independent_of_original_data():
    time_domain = {"measurements": [1.0, 2.0]}

    report = AnalysisReport.build(
        input_context={},
        time_domain=time_domain,
    )

    time_domain["measurements"].append(3.0)

    assert report["sections"]["time_domain"]["data"]["measurements"] == [
        1.0, 2.0
    ]


def test_input_context_must_be_dictionary():
    with pytest.raises(TypeError):
        AnalysisReport.build(input_context="invalid")


def test_section_data_must_be_dictionary():
    with pytest.raises(TypeError):
        AnalysisReport.build(
            input_context={},
            time_domain=[1, 2, 3],
        )


def test_additional_warnings_must_be_list_or_tuple():
    with pytest.raises(TypeError):
        AnalysisReport.build(
            input_context={},
            additional_warnings="invalid",
        )


def test_warning_entries_must_be_strings():
    with pytest.raises(TypeError):
        AnalysisReport.build(
            input_context={},
            additional_warnings=["valid", 123],
        )


def test_section_warnings_must_be_list_or_tuple():
    with pytest.raises(TypeError):
        AnalysisReport.build(
            input_context={},
            signal_quality={"warnings": "invalid"},
        )
