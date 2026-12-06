
import numpy as np


class RRCFilterDesigner:
    """
    Designs a Root Raised Cosine (RRC) FIR filter.

    Parameters
    ----------
    roll_off : float
        Roll-off factor between 0 and 1.
    samples_per_symbol : int
        Number of samples per symbol.
    span : int
        Filter length expressed in symbol durations.
    """

    def __init__(
        self,
        roll_off: float = 0.35,
        samples_per_symbol: int = 4,
        span: int = 10,
    ):
        self._validate_parameters(
            roll_off,
            samples_per_symbol,
            span
        )

        self.roll_off = float(roll_off)
        self.samples_per_symbol = samples_per_symbol
        self.span = span

        self.num_taps = span * samples_per_symbol + 1
        self.group_delay_samples = (self.num_taps - 1) // 2

    @staticmethod
    def _validate_parameters(roll_off, samples_per_symbol, span):

        if not isinstance(roll_off, (int, float)):
            raise TypeError("roll_off must be numeric.")

        if not np.isfinite(roll_off) or not 0 <= roll_off <= 1:
            raise ValueError("roll_off must be between 0 and 1.")

        if (
            not isinstance(samples_per_symbol, (int, np.integer))
            or isinstance(samples_per_symbol, (bool, np.bool_))
        ):
            raise TypeError("samples_per_symbol must be an integer.")

        if samples_per_symbol <= 0:
            raise ValueError("samples_per_symbol must be positive.")

        if (
            not isinstance(span, (int, np.integer))
            or isinstance(span, (bool, np.bool_))
        ):
            raise TypeError("span must be an integer.")

        if span <= 0:
            raise ValueError("span must be positive.")

        if (span * samples_per_symbol) % 2 != 0:
            raise ValueError(
                "span * samples_per_symbol must be even "
                "for an integer group delay."
            )

    def _calculate_impulse_response(self, t):
        """
        Calculate the RRC impulse response using normalized
        time t/T, where T is the symbol duration.
        """

        beta = self.roll_off

        # Special case: beta = 0 (ideal sinc pulse).
        if beta == 0:
            return np.sinc(t)

        h = np.zeros_like(t, dtype=np.float64)

        # Special case 1: t/T = 0.
        at_zero = np.isclose(t, 0.0, atol=1e-12)

        h[at_zero] = (
            1 - beta + (4 * beta / np.pi)
        )

        # Special case 2: t/T = +/- 1/(4*beta).
        at_singularity = np.isclose(
            np.abs(t),
            1 / (4 * beta),
            atol=1e-10
        )

        special_value = (
            beta / np.sqrt(2)
            * (
                (1 + 2 / np.pi)
                * np.sin(np.pi / (4 * beta))
                +
                (1 - 2 / np.pi)
                * np.cos(np.pi / (4 * beta))
            )
        )

        h[at_singularity] = special_value

        # General case: all remaining time positions.
        regular = ~(at_zero | at_singularity)

        x = t[regular]

        numerator = (
            np.sin(np.pi * (1 - beta) * x)
            +
            4 * beta * x
            * np.cos(np.pi * (1 + beta) * x)
        )

        denominator = (
            np.pi * x
            * (1 - (4 * beta * x) ** 2)
        )

        h[regular] = numerator / denominator

        return h

    def design(self) -> np.ndarray:
        """
        Generate and return unit-energy RRC filter coefficients.
        """

        # Center the filter around zero.
        center = (self.num_taps - 1) / 2

        sample_indices = np.arange(self.num_taps)

        # Normalized time positions: t/T.
        time_positions = (
            sample_indices - center
        ) / self.samples_per_symbol

        # Calculate RRC impulse response.
        coefficients = self._calculate_impulse_response(
            time_positions
        )

        # Normalize to unit energy.
        energy = np.sum(coefficients ** 2)

        if energy <= 0 or not np.isfinite(energy):
            raise ValueError("Invalid RRC filter energy.")

        coefficients = coefficients / np.sqrt(energy)

        return coefficients.astype(np.float32)

    def get_info(self) -> dict:
        """Return filter configuration information."""

        return {
            "filter_type": "Root Raised Cosine",
            "roll_off": self.roll_off,
            "samples_per_symbol": self.samples_per_symbol,
            "span": self.span,
            "num_taps": self.num_taps,
            "group_delay_samples": self.group_delay_samples,
        }
