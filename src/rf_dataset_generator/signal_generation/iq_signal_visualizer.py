import numpy as np
import matplotlib.pyplot as plt


class IQSignalVisualizer:
    """
    Visualize complex I/Q signals in time domain and complex plane.
    """

    @staticmethod
    def _validate(iq_samples: np.ndarray) -> np.ndarray:
        iq_samples = np.asarray(iq_samples)

        if iq_samples.ndim != 1:
            raise ValueError("I/Q samples must be one-dimensional.")

        if iq_samples.size == 0:
            raise ValueError("I/Q samples cannot be empty.")

        if not np.iscomplexobj(iq_samples):
            raise TypeError("I/Q samples must be complex-valued.")

        if not np.all(np.isfinite(iq_samples)):
            raise ValueError("I/Q samples must contain finite values.")

        return iq_samples

    def plot_time_domain(self, iq_samples: np.ndarray):
        """
        Plot the in-phase and quadrature components against sample index.
        """
        iq_samples = self._validate(iq_samples)

        sample_indices = np.arange(iq_samples.size)

        fig, ax = plt.subplots(figsize=(12, 4))

        ax.plot(
            sample_indices,
            iq_samples.real,
            marker="o",
            label="In-phase (I)"
        )

        ax.plot(
            sample_indices,
            iq_samples.imag,
            marker="x",
            label="Quadrature (Q)"
        )

        ax.set_title("I/Q Signal - Time Domain")
        ax.set_xlabel("Sample Index")
        ax.set_ylabel("Amplitude")
        ax.grid(True)
        ax.legend()

        fig.tight_layout()

        return fig, ax

    def plot_complex_plane(self, iq_samples: np.ndarray):
        """
        Plot the I/Q samples in the complex plane.
        """
        iq_samples = self._validate(iq_samples)

        fig, ax = plt.subplots(figsize=(6, 6))

        ax.scatter(
            iq_samples.real,
            iq_samples.imag,
            marker="o",
            label="I/Q samples"
        )

        ax.axhline(0, linewidth=0.8)
        ax.axvline(0, linewidth=0.8)

        ax.set_title("I/Q Signal - Complex Plane")
        ax.set_xlabel("In-phase (I)")
        ax.set_ylabel("Quadrature (Q)")
        ax.grid(True)
        ax.legend()
        ax.set_aspect("equal", adjustable="box")

        fig.tight_layout()

        return fig, ax

    def plot(self, iq_samples: np.ndarray):
        """
        Generate both time-domain and complex-plane visualizations.
        """
        time_fig, time_ax = self.plot_time_domain(iq_samples)
        plane_fig, plane_ax = self.plot_complex_plane(iq_samples)

        return {
            "time_domain": (time_fig, time_ax),
            "complex_plane": (plane_fig, plane_ax),
        }
