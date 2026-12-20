from .analysis_report import AnalysisReport
from .constellation_analyzer import ConstellationAnalyzer
from .frequency_domain_analyzer import FrequencyDomainAnalyzer
from .input_validator import IQInputValidator
from .pulse_filter_analyzer import PulseFilterAnalyzer
from .signal_comparison_analyzer import SignalComparisonAnalyzer
from .signal_quality_analyzer import SignalQualityAnalyzer
from .time_domain_analyzer import TimeDomainAnalyzer


class SignalAnalysisEngine:
    """Coordinate T08 waveform analyzers and build a unified report."""

    @staticmethod
    def analyze(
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
    ):
        if input_context is None:
            input_context = {}

        if not isinstance(input_context, dict):
            raise TypeError("input_context must be a dictionary.")

        # Quality analysis runs before strict finite-sample validation.
        quality_result = SignalQualityAnalyzer.analyze(
            iq_samples,
            clipping_threshold=clipping_threshold,
        )

        # A signal with non-finite samples must not be silently cleaned.
        if quality_result["invalid_sample_count"] > 0:
            return AnalysisReport.build(
                input_context=input_context,
                signal_quality=quality_result,
                additional_warnings=[
                    "Time-domain, frequency-domain, constellation, "
                    "and pulse analysis were skipped because the input "
                    "contains non-finite samples.",
                    "Signal comparison was skipped because the received "
                    "waveform is not fully finite.",
                ],
            )

        # Validate common signal and optional sample-rate requirements.
        samples = IQInputValidator.validate_signal(iq_samples)
        sample_rate = IQInputValidator.validate_sample_rate(sample_rate)

        time_result = TimeDomainAnalyzer.analyze(samples)

        frequency_result = FrequencyDomainAnalyzer.analyze(
            samples,
            sample_rate=sample_rate,
        )

        constellation_result = ConstellationAnalyzer.analyze(
            samples,
            symbol_synchronized=symbol_synchronized,
            reference_symbols=reference_symbols,
        )

        pulse_result = PulseFilterAnalyzer.analyze_pulse(samples)

        filter_result = None
        if filter_coefficients is not None:
            filter_result = PulseFilterAnalyzer.analyze_filter(
                filter_coefficients,
                group_delay_samples=group_delay_samples,
            )
        elif group_delay_samples is not None:
            raise ValueError(
                "group_delay_samples cannot be supplied without "
                "filter_coefficients."
            )

        pulse_filter_result = {
            "pulse_analysis": pulse_result,
            "filter_analysis": filter_result,
        }

        comparison_result = None
        if original_signal is not None:
            comparison_result = SignalComparisonAnalyzer.compare(
                original_signal,
                samples,
                additive_noise_only=additive_noise_only,
            )
        elif additive_noise_only:
            raise ValueError(
                "additive_noise_only requires original_signal."
            )

        return AnalysisReport.build(
            input_context=input_context,
            time_domain=time_result,
            frequency_domain=frequency_result,
            signal_quality=quality_result,
            constellation=constellation_result,
            pulse_filter=pulse_filter_result,
            signal_comparison=comparison_result,
        )
