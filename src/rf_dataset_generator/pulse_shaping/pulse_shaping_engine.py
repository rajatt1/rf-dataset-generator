
import numpy as np

from .rrc_filter import RRCFilterDesigner


class PulseShapingEngine:
    """
    Applies pulse shaping to complex I/Q samples using
    an RRC filter.
    """

    def __init__(self, filter_designer: RRCFilterDesigner):
        if not isinstance(filter_designer, RRCFilterDesigner):
            raise TypeError(
                "filter_designer must be an RRCFilterDesigner instance."
            )

        self.filter_designer = filter_designer
        self.coefficients = filter_designer.design()

    @staticmethod
    def _validate_iq_samples(iq_samples: np.ndarray):
        if not isinstance(iq_samples, np.ndarray):
            raise TypeError("iq_samples must be a NumPy array.")

        if iq_samples.ndim != 1:
            raise ValueError("iq_samples must be one-dimensional.")

        if iq_samples.size == 0:
            raise ValueError("iq_samples cannot be empty.")

        if not np.iscomplexobj(iq_samples):
            raise TypeError("iq_samples must contain complex values.")

        if not np.all(np.isfinite(iq_samples)):
            raise ValueError("iq_samples must contain finite values.")

    def shape(self, iq_samples: np.ndarray) -> np.ndarray:
        """
        Apply RRC pulse shaping using full convolution.

        Returns
        -------
        np.ndarray
            Pulse-shaped complex I/Q samples.
        """

        self._validate_iq_samples(iq_samples)

        output = np.convolve(
            iq_samples,
            self.coefficients,
            mode="full"
        )

        return output.astype(np.complex64)

    def get_info(self) -> dict:
        """Return pulse-shaping configuration information."""

        return {
            "filter_type": "Root Raised Cosine",
            "roll_off": self.filter_designer.roll_off,
            "samples_per_symbol": (
                self.filter_designer.samples_per_symbol
            ),
            "filter_span": self.filter_designer.span,
            "num_taps": len(self.coefficients),
            "group_delay_samples": (
                self.filter_designer.group_delay_samples
            ),
        }
