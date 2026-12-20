import numpy as np

from .input_validator import IQInputValidator


class FrequencyDomainAnalyzer:
    """Analyze the frequency distribution of complex baseband I/Q samples."""

    @staticmethod
    def analyze(
        iq_samples,
        sample_rate=None,
        n_peaks=5,
        occupied_bandwidth_fraction=0.99,
    ):
        samples = IQInputValidator.validate_signal(iq_samples)
        sample_rate = IQInputValidator.validate_sample_rate(sample_rate)

        if (
            not isinstance(n_peaks, (int, np.integer))
            or isinstance(n_peaks, (bool, np.bool_))
            or n_peaks <= 0
        ):
            raise ValueError("n_peaks must be a positive integer.")

        if (
            not isinstance(occupied_bandwidth_fraction, (int, float))
            or isinstance(occupied_bandwidth_fraction, (bool, np.bool_))
            or not np.isfinite(occupied_bandwidth_fraction)
            or not 0.0 < occupied_bandwidth_fraction < 1.0
        ):
            raise ValueError(
                "occupied_bandwidth_fraction must be between 0 and 1."
            )

        sample_count = samples.size

        # Complex FFT, shifted so zero frequency is in the center.
        fft_values = np.fft.fftshift(np.fft.fft(samples))
        frequency_normalized = np.fft.fftshift(
            np.fft.fftfreq(sample_count, d=1.0)
        )

        # Power per FFT bin, normalized by the square of sample count.
        power_spectrum = (np.abs(fft_values) ** 2) / (sample_count ** 2)

        # PSD in power/Hz is available only when sample rate is known.
        if sample_rate is not None:
            psd = (np.abs(fft_values) ** 2) / (
                sample_count * sample_rate
            )
            frequency_hz = frequency_normalized * sample_rate
        else:
            psd = None
            frequency_hz = None

        # Find local spectral maxima.
        if sample_count >= 3:
            local_peak_indices = np.where(
                (power_spectrum[1:-1] > power_spectrum[:-2])
                & (power_spectrum[1:-1] >= power_spectrum[2:])
            )[0] + 1
        else:
            local_peak_indices = np.array([], dtype=int)

        # Fall back to the strongest bin if no local maximum is found.
        if local_peak_indices.size == 0:
            local_peak_indices = np.array(
                [int(np.argmax(power_spectrum))]
            )

        strongest_indices = local_peak_indices[
            np.argsort(power_spectrum[local_peak_indices])[::-1]
        ][:int(n_peaks)]

        dominant_peaks_normalized = [
            float(frequency_normalized[index])
            for index in strongest_indices
        ]

        dominant_peaks_hz = (
            [
                float(frequency_hz[index])
                for index in strongest_indices
            ]
            if frequency_hz is not None
            else None
        )

        # Estimate occupied bandwidth from the central cumulative-power
        # interval containing the requested fraction of total power.
        total_power = float(np.sum(power_spectrum))

        if total_power == 0.0:
            lower_frequency = 0.0
            upper_frequency = 0.0
        else:
            cumulative_power = np.cumsum(power_spectrum) / total_power
            tail_fraction = (1.0 - occupied_bandwidth_fraction) / 2.0

            lower_index = int(
                np.searchsorted(cumulative_power, tail_fraction)
            )
            upper_index = int(
                np.searchsorted(cumulative_power, 1.0 - tail_fraction)
            )

            lower_index = min(lower_index, sample_count - 1)
            upper_index = min(upper_index, sample_count - 1)

            lower_frequency = float(frequency_normalized[lower_index])
            upper_frequency = float(frequency_normalized[upper_index])

        occupied_bandwidth_normalized = (
            upper_frequency - lower_frequency
        )

        occupied_bandwidth_hz = (
            occupied_bandwidth_normalized * sample_rate
            if sample_rate is not None
            else None
        )

        return {
            "sample_count": int(sample_count),
            "frequency_axis_normalized": frequency_normalized,
            "frequency_axis_hz": frequency_hz,
            "power_spectrum": power_spectrum,
            "psd": psd,
            "dominant_frequency_peaks_normalized": (
                dominant_peaks_normalized
            ),
            "dominant_frequency_peaks_hz": dominant_peaks_hz,
            "occupied_bandwidth_fraction": float(
                occupied_bandwidth_fraction
            ),
            "occupied_bandwidth_normalized": float(
                occupied_bandwidth_normalized
            ),
            "occupied_bandwidth_hz": (
                float(occupied_bandwidth_hz)
                if occupied_bandwidth_hz is not None
                else None
            ),
            "total_spectral_power": total_power,
        }
