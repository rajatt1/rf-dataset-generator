
import numpy as np

from .base_modulator import BaseModulator


class BPSKModulator(BaseModulator):
    """
    Binary Phase Shift Keying (BPSK) modulator.

    Mapping:
        0 -> -1 + 0j
        1 -> +1 + 0j
    """

    @property
    def modulation_name(self) -> str:
        return "BPSK"

    @property
    def bits_per_symbol(self) -> int:
        return 1

    def modulate(self, bits: np.ndarray) -> np.ndarray:
        """
        Convert binary bits into BPSK complex symbols.

        Args:
            bits: One-dimensional binary NumPy array.

        Returns:
            Complex-valued BPSK symbols.
        """

        bits = np.asarray(bits)

        if bits.ndim != 1:
            raise ValueError("Input bits must be a one-dimensional array.")

        if bits.size == 0:
            raise ValueError("Input bits cannot be empty.")

        if not np.all(np.isin(bits, [0, 1])):
            raise ValueError("Input must contain only binary values (0 and 1).")

        symbols = 2.0 * bits.astype(np.float32) - 1.0

        return symbols.astype(np.complex64)
