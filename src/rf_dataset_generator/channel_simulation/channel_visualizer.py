
import numpy as np
import matplotlib.pyplot as plt


class ChannelVisualizer:
    """Visualize transmitted and received RF I/Q signals."""

    @staticmethod
    def _validate_signal(signal, name="signal"):
        if not isinstance(signal, np.ndarray):
            raise TypeError(f"{name} must be a NumPy array.")

        if signal.ndim != 1 or signal.size == 0:
            raise ValueError(
                f"{name} must be a non-empty 1D array."
            )

        if not np.iscomplexobj(signal):
            raise TypeError(
                f"{name} must contain complex I/Q samples."
            )

        if not np.all(np.isfinite(signal)):
            raise ValueError(
                f"{name} must contain finite values."
            )

    def _validate_pair(self, original, received):
        self._validate_signal(original, "original_signal")
        self._validate_signal(received, "received_signal")

    def plot_time_domain(
        self,
        original_signal,
        received_signal,
        num_samples=300
    ):
        """Compare I and Q components in the time domain."""

        self._validate_pair(original_signal, received_signal)

        if not isinstance(num_samples, int) or num_samples <= 0:
            raise ValueError("num_samples must be a positive integer.")

        original = original_signal[:num_samples]
        received = received_signal[:num_samples]

        fig, axes = plt.subplots(2, 1, figsize=(12, 7))

        axes[0].plot(np.real(original), label="Transmitted I")
        axes[0].plot(np.real(received), label="Received I", alpha=0.75)
        axes[0].set_title("In-phase (I) Component")
        axes[0].set_xlabel("Sample Index")
        axes[0].set_ylabel("Amplitude")
        axes[0].legend()
        axes[0].grid(True)

        axes[1].plot(np.imag(original), label="Transmitted Q")
        axes[1].plot(np.imag(received), label="Received Q", alpha=0.75)
        axes[1].set_title("Quadrature (Q) Component")
        axes[1].set_xlabel("Sample Index")
        axes[1].set_ylabel("Amplitude")
        axes[1].legend()
        axes[1].grid(True)

        fig.tight_layout()
        return fig, axes

    def plot_constellation(
        self,
        original_signal,
        received_signal,
        max_points=3000
    ):
        """Compare transmitted and received complex-plane samples."""

        self._validate_pair(original_signal, received_signal)

        if not isinstance(max_points, int) or max_points <= 0:
            raise ValueError("max_points must be a positive integer.")

        fig, axes = plt.subplots(1, 2, figsize=(12, 5))

        original = original_signal[:max_points]
        received = received_signal[:max_points]

        axes[0].scatter(
            original.real,
            original.imag,
            s=8,
            alpha=0.5
        )
        axes[0].set_title("Transmitted Signal")
        axes[0].set_xlabel("In-phase (I)")
        axes[0].set_ylabel("Quadrature (Q)")
        axes[0].grid(True)
        axes[0].axis("equal")

        axes[1].scatter(
            received.real,
            received.imag,
            s=8,
            alpha=0.5
        )
        axes[1].set_title("Received Signal")
        axes[1].set_xlabel("In-phase (I)")
        axes[1].set_ylabel("Quadrature (Q)")
        axes[1].grid(True)
        axes[1].axis("equal")

        fig.tight_layout()
        return fig, axes

    def plot_power_comparison(
        self,
        original_signal,
        received_signal
    ):
        """Compare average and peak signal power."""

        self._validate_pair(original_signal, received_signal)

        original_power = np.abs(original_signal) ** 2
        received_power = np.abs(received_signal) ** 2

        average_powers = [
            np.mean(original_power),
            np.mean(received_power)
        ]

        peak_powers = [
            np.max(original_power),
            np.max(received_power)
        ]

        labels = ["Transmitted", "Received"]
        x = np.arange(len(labels))
        width = 0.35

        fig, ax = plt.subplots(figsize=(8, 5))

        ax.bar(
            x - width / 2,
            average_powers,
            width,
            label="Average Power"
        )

        ax.bar(
            x + width / 2,
            peak_powers,
            width,
            label="Peak Power"
        )

        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylabel("Power")
        ax.set_title("Transmitted vs Received Power")
        ax.legend()
        ax.grid(axis="y", alpha=0.3)

        fig.tight_layout()
        return fig, ax

    def plot_frequency_spectrum(
        self,
        original_signal,
        received_signal,
        sampling_frequency_hz
    ):
        """Compare normalized FFT magnitude spectra."""

        self._validate_pair(original_signal, received_signal)

        if (
            not isinstance(sampling_frequency_hz, (int, float))
            or isinstance(sampling_frequency_hz, bool)
            or not np.isfinite(sampling_frequency_hz)
            or sampling_frequency_hz <= 0
        ):
            raise ValueError(
                "sampling_frequency_hz must be positive and finite."
            )

        def calculate_spectrum(signal):
            spectrum = np.fft.fftshift(
                np.fft.fft(signal)
            )

            frequencies = np.fft.fftshift(
                np.fft.fftfreq(
                    signal.size,
                    d=1 / sampling_frequency_hz
                )
            )

            magnitude = np.abs(spectrum)
            magnitude_db = 20 * np.log10(
                magnitude / (np.max(magnitude) + 1e-12) + 1e-12
            )

            return frequencies, magnitude_db

        original_freq, original_db = calculate_spectrum(
            original_signal
        )

        received_freq, received_db = calculate_spectrum(
            received_signal
        )

        fig, ax = plt.subplots(figsize=(12, 5))

        ax.plot(
            original_freq,
            original_db,
            label="Transmitted"
        )

        ax.plot(
            received_freq,
            received_db,
            label="Received",
            alpha=0.75
        )

        ax.set_title("Frequency Spectrum Comparison")
        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Normalized Magnitude (dB)")
        ax.legend()
        ax.grid(True)

        fig.tight_layout()
        return fig, ax
