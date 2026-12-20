from copy import deepcopy


class AnalysisReport:
    """Build a unified report from available T08 analysis results."""

    SECTION_NAMES = (
        "time_domain",
        "frequency_domain",
        "signal_quality",
        "constellation",
        "pulse_filter",
        "signal_comparison",
    )

    @staticmethod
    def _validate_dict(value, name):
        if not isinstance(value, dict):
            raise TypeError(f"{name} must be a dictionary.")

    @staticmethod
    def build(
        input_context,
        time_domain=None,
        frequency_domain=None,
        signal_quality=None,
        constellation=None,
        pulse_filter=None,
        signal_comparison=None,
        additional_warnings=None,
    ):
        AnalysisReport._validate_dict(input_context, "input_context")

        supplied_sections = {
            "time_domain": time_domain,
            "frequency_domain": frequency_domain,
            "signal_quality": signal_quality,
            "constellation": constellation,
            "pulse_filter": pulse_filter,
            "signal_comparison": signal_comparison,
        }

        if additional_warnings is None:
            additional_warnings = []

        if not isinstance(additional_warnings, (list, tuple)):
            raise TypeError(
                "additional_warnings must be a list or tuple."
            )

        if not all(
            isinstance(item, str) for item in additional_warnings
        ):
            raise TypeError("Every additional warning must be a string.")

        sections = {}
        report_warnings = list(additional_warnings)

        for section_name, section_data in supplied_sections.items():
            if section_data is None:
                sections[section_name] = {
                    "availability": "unavailable",
                    "data": None,
                }
                continue

            AnalysisReport._validate_dict(
                section_data,
                section_name,
            )

            copied_data = deepcopy(section_data)

            sections[section_name] = {
                "availability": "available",
                "data": copied_data,
            }

            section_warnings = copied_data.get("warnings", [])

            if not isinstance(section_warnings, (list, tuple)):
                raise TypeError(
                    f"{section_name}.warnings must be a list or tuple."
                )

            if not all(
                isinstance(item, str) for item in section_warnings
            ):
                raise TypeError(
                    f"{section_name}.warnings must contain strings."
                )

            for warning in section_warnings:
                if warning not in report_warnings:
                    report_warnings.append(warning)

        available_count = sum(
            section["availability"] == "available"
            for section in sections.values()
        )

        unavailable_count = len(sections) - available_count

        analysis_status = (
            "complete"
            if unavailable_count == 0
            else "partial"
        )

        return {
            "schema_version": "1.0",
            "input_context": deepcopy(input_context),
            "analysis_status": analysis_status,
            "summary": {
                "total_sections": len(sections),
                "available_sections": available_count,
                "unavailable_sections": unavailable_count,
            },
            "sections": sections,
            "warnings": report_warnings,
        }
