
import numpy as np

from .base_modulator import BaseModulator


class QPSKModulator(BaseModulator):
    """
    Quadrature Phase Shift Keying (QPSK) modulator.

    Gray-coded mapping:
        00 -> (+1 + j) / sqrt(2)
        01 -> (-1 + j) / sqrt(2)
        11 -> (-1 - j) / sqrt(2)
        10 -> (+1 - j) / sqrt(2)

    Each symbol represents two input bits.
    """

    @property
    def modulation_name(self) -> str:
        return "QPSK"

    @property
    def bits_per_symbol(self) -> int:
        return 2

    def modulate(self, bits: np.ndarray) -> np.ndarray:
        """
        Convert binary input bits into QPSK complex symbols.

        Args:
            bits: One-dimensional binary NumPy array.
                  Number of bits must be divisible by two.

        Returns:
            Complex64 array containing QPSK symbols.
        """

        bits = np.asarray(bits)

        if bits.ndim != 1:
            raise ValueError("Input bits must be a one-dimensional array.")

        if bits.size == 0:
            raise ValueError("Input bits cannot be empty.")

        if not np.all(np.isin(bits, [0, 1])):
            raise ValueError("Input must contain only binary values (0 and 1).")

        if bits.size % self.bits_per_symbol != 0:
            raise ValueError(
                "Number of input bits must be divisible by 2 for QPSK."
            )

        # Group input bits into pairs.
        bit_pairs = bits.reshape(-1, 2)

        # Convert each bit pair into its I and Q components.
        i_component = 1.0 - 2.0 * bit_pairs[:, 1]
        q_component = 1.0 - 2.0 * bit_pairs[:, 0]

        # Normalize average symbol energy to one.
        normalization = np.sqrt(2.0)

        symbols = (
            i_component + 1j * q_component
        ) / normalization

        return symbols.astype(np.complex64)
