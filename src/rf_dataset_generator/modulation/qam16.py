
import numpy as np

from .base_modulator import BaseModulator


class QAM16Modulator(BaseModulator):
    """
    16-QAM modulator using Gray-coded rectangular constellation.

    Bit mapping for each I/Q component:
        00 -> +3
        01 -> +1
        11 -> -1
        10 -> -3

    First two bits determine I.
    Last two bits determine Q.

    Average symbol energy is normalized to one.
    """

    _LEVEL_MAPPING = {
        (0, 0): 3,
        (0, 1): 1,
        (1, 1): -1,
        (1, 0): -3,
    }

    @property
    def modulation_name(self) -> str:
        return "16QAM"

    @property
    def bits_per_symbol(self) -> int:
        return 4

    def modulate(self, bits: np.ndarray) -> np.ndarray:
        """
        Convert binary input bits into 16-QAM complex symbols.

        Args:
            bits: One-dimensional binary NumPy array.
                  Number of bits must be divisible by four.

        Returns:
            Complex64 array containing 16-QAM symbols.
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
                "Number of input bits must be divisible by 4 for 16QAM."
            )

        # Group bits into four-bit symbols.
        bit_groups = bits.reshape(-1, 4)

        # First two bits determine I; last two determine Q.
        i_components = np.array([
            self._LEVEL_MAPPING[tuple(group[:2])]
            for group in bit_groups
        ])

        q_components = np.array([
            self._LEVEL_MAPPING[tuple(group[2:])]
            for group in bit_groups
        ])

        # Normalize average symbol energy to one.
        symbols = (i_components + 1j * q_components) / np.sqrt(10.0)

        return symbols.astype(np.complex64)
