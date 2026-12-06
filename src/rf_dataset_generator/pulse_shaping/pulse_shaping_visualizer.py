
import numpy as np
import matplotlib.pyplot as plt


class PulseShapingVisualizer:
    """
    Visualizes original and pulse-shaped complex I/Q signals.
    """

    @staticmethod
    def _validate_signal(iq_samples, name):

        if not isinstance(iq_samples, np.ndarray):
            raise TypeError(f"{name} must be a NumPy array.")

        if iq_samples.ndim != 1:
            raise ValueError(f"{name} must be one-dimensional.")

        if iq_samples.size == 0:
            raise ValueError(f"{name} cannot be empty.")

        if not np.iscomplexobj(iq_samples):
            raise TypeError(f"{name} must contain complex values.")

        if not np.all(np.isfinite(iq_samples)):
            raise ValueError(f"{name} must contain finite values.")

    @staticmethod
    def plot_time_domain(
        original_iq,
        shaped_iq,
        max_samples=200
    ):

        PulseShapingVisualizer._validate_signal(
            original_iq, "original_iq"
        )

        PulseShapingVisualizer._validate_signal(
            shaped_iq, "shaped_iq"
        )

        if (
            not isinstance(max_samples, (int, np.integer))
            or isinstance(max_samples, (bool, np.bool_))
        ):
            raise TypeError("max_samples must be an integer.")

        if max_samples <= 0:
            raise ValueError("max_samples must be positive.")

        original_count = min(max_samples, original_iq.size)
        shaped_count = min(max_samples, shaped_iq.size)

        fig, axes = plt.subplots(2, 1, figsize=(14, 8))

        axes[0].plot(
            np.arange(original_count),
            original_iq.real[:original_count],
            label="I Component"
        )

        axes[0].plot(
            np.arange(original_count),
            original_iq.imag[:original_count],
            label="Q Component"
        )

        axes[0].set_title("Original Upsampled I/Q Signal")
        axes[0].set_xlabel("Sample Index")
        axes[0].set_ylabel("Amplitude")
        axes[0].legend()
        axes[0].grid(True)

        axes[1].plot(
            np.arange(shaped_count),
            shaped_iq.real[:shaped_count],
            label="I Component"
        )

        axes[1].plot(
            np.arange(shaped_count),
            shaped_iq.imag[:shaped_count],
            label="Q Component"
        )

        axes[1].set_title("Pulse-Shaped I/Q Signal (RRC)")
        axes[1].set_xlabel("Sample Index")
        axes[1].set_ylabel("Amplitude")
        axes[1].legend()
        axes[1].grid(True)

        plt.tight_layout()

        return fig, axes

    @staticmethod
    def plot_frequency_domain(
        original_iq,
        shaped_iq,
        sample_rate=1.0
    ):
        """
        Compare normalized frequency spectra before and
        after pulse shaping.

        Parameters
        ----------
        original_iq : np.ndarray
            Original upsampled complex I/Q samples.

        shaped_iq : np.ndarray
            Pulse-shaped complex I/Q samples.

        sample_rate : float
            Sampling frequency in samples per second.
            Default 1.0 gives frequency in cycles per sample.
        """

        PulseShapingVisualizer._validate_signal(
            original_iq, "original_iq"
        )

        PulseShapingVisualizer._validate_signal(
            shaped_iq, "shaped_iq"
        )

        if (
            not isinstance(sample_rate, (int, float, np.number))
            or isinstance(sample_rate, (bool, np.bool_))
        ):
            raise TypeError("sample_rate must be numeric.")

        if not np.isfinite(sample_rate) or sample_rate <= 0:
            raise ValueError("sample_rate must be positive and finite.")

        # Use a common FFT size for both signals.
        max_length = max(
            original_iq.size,
            shaped_iq.size
        )

        nfft = max(
            4096,
            2 ** int(np.ceil(np.log2(max_length)))
        )

        # Apply a Hann window to reduce spectral leakage.
        original_window = np.hanning(original_iq.size)
        shaped_window = np.hanning(shaped_iq.size)

        original_windowed = original_iq * original_window
        shaped_windowed = shaped_iq * shaped_window

        # Calculate complex FFT.
        original_fft = np.fft.fftshift(
            np.fft.fft(original_windowed, n=nfft)
        )

        shaped_fft = np.fft.fftshift(
            np.fft.fft(shaped_windowed, n=nfft)
        )

        # Normalize each spectrum independently.
        original_magnitude = np.abs(original_fft)
        shaped_magnitude = np.abs(shaped_fft)

        original_magnitude /= max(
            np.max(original_magnitude), 1e-12
        )

        shaped_magnitude /= max(
            np.max(shaped_magnitude), 1e-12
        )

        # Convert magnitude to dB.
        original_db = 20 * np.log10(
            np.maximum(original_magnitude, 1e-12)
        )

        shaped_db = 20 * np.log10(
            np.maximum(shaped_magnitude, 1e-12)
        )

        # Generate centered frequency axis.
        frequencies = np.fft.fftshift(
            np.fft.fftfreq(nfft, d=1.0 / sample_rate)
        )

        fig, axes = plt.subplots(2, 1, figsize=(14, 8))

        axes[0].plot(frequencies, original_db)
        axes[0].set_title("Original Upsampled Signal Spectrum")
        axes[0].set_xlabel("Frequency (Hz)")
        axes[0].set_ylabel("Normalized Magnitude (dB)")
        axes[0].set_ylim(-80, 5)
        axes[0].grid(True)

        axes[1].plot(frequencies, shaped_db)
        axes[1].set_title("Pulse-Shaped Signal Spectrum (RRC)")
        axes[1].set_xlabel("Frequency (Hz)")
        axes[1].set_ylabel("Normalized Magnitude (dB)")
        axes[1].set_ylim(-80, 5)
        axes[1].grid(True)

        plt.tight_layout()

        return fig, axes


    @staticmethod
    def plot_filter_response(
        coefficients,
        samples_per_symbol=4,
        sample_rate=1.0,
        roll_off=0.35
    ):
        """Plot the frequency response of an RRC FIR filter."""

        if not isinstance(coefficients, np.ndarray):
            raise TypeError("coefficients must be a NumPy array.")

        if coefficients.ndim != 1 or coefficients.size == 0:
            raise ValueError("coefficients must be a non-empty 1D array.")

        if not np.all(np.isfinite(coefficients)):
            raise ValueError("coefficients must be finite.")

        if (
            not isinstance(samples_per_symbol, (int, np.integer))
            or isinstance(samples_per_symbol, (bool, np.bool_))
        ):
            raise TypeError("samples_per_symbol must be an integer.")

        if samples_per_symbol <= 0:
            raise ValueError("samples_per_symbol must be positive.")

        if (
            not isinstance(sample_rate, (int, float, np.number))
            or isinstance(sample_rate, (bool, np.bool_))
        ):
            raise TypeError("sample_rate must be numeric.")

        if not np.isfinite(sample_rate) or sample_rate <= 0:
            raise ValueError("sample_rate must be positive and finite.")

        if (
            not isinstance(roll_off, (int, float, np.number))
            or isinstance(roll_off, (bool, np.bool_))
        ):
            raise TypeError("roll_off must be numeric.")

        if not np.isfinite(roll_off) or not 0 <= roll_off <= 1:
            raise ValueError("roll_off must be between 0 and 1.")

        nfft = 4096

        response = np.fft.fftshift(
            np.fft.fft(coefficients, n=nfft)
        )

        frequencies = np.fft.fftshift(
            np.fft.fftfreq(nfft, d=1.0 / sample_rate)
        )

        magnitude = np.abs(response)
        magnitude /= max(np.max(magnitude), 1e-12)

        magnitude_db = 20 * np.log10(
            np.maximum(magnitude, 1e-12)
        )

        symbol_rate = sample_rate / samples_per_symbol

        passband_edge = (
            (1 - roll_off) * symbol_rate / 2
        )

        bandwidth_edge = (
            (1 + roll_off) * symbol_rate / 2
        )

        fig, ax = plt.subplots(figsize=(14, 6))

        ax.plot(
            frequencies,
            magnitude_db,
            label="RRC Filter Response"
        )

        ax.axvline(
            passband_edge,
            linestyle="--",
            label="Positive passband edge"
        )

        ax.axvline(
            -passband_edge,
            linestyle="--",
            label="Negative passband edge"
        )

        ax.axvline(
            bandwidth_edge,
            linestyle=":",
            label="Positive bandwidth edge"
        )

        ax.axvline(
            -bandwidth_edge,
            linestyle=":",
            label="Negative bandwidth edge"
        )

        ax.set_title("Root Raised Cosine Filter Frequency Response")
        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Normalized Magnitude (dB)")
        ax.set_ylim(-80, 5)
        ax.grid(True)
        ax.legend()

        plt.tight_layout()

        return fig, ax
