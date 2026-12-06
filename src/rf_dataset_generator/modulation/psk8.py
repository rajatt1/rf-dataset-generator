
import numpy as np

from .base_modulator import BaseModulator


class PSK8Modulator(BaseModulator):
    """
    8-PSK modulator using Gray-coded bit mapping.

    Mapping:
        000 -> 0 degrees
        001 -> 45 degrees
        011 -> 90 degrees
        010 -> 135 degrees
        110 -> 180 degrees
        111 -> 225 degrees
        101 -> 270 degrees
        100 -> 315 degrees
    """

    @property
    def modulation_name(self) -> str:
        return "8PSK"

    @property
    def bits_per_symbol(self) -> int:
        return 3

    def modulate(self, bits: np.ndarray) -> np.ndarray:
        """
        Convert binary input bits into 8PSK complex symbols.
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
                "Number of input bits must be divisible by 3 for 8PSK."
            )

        # Group bits into triples.
        bit_groups = bits.reshape(-1, 3)

        # Convert Gray-coded groups to phase indices.
        gray_to_binary = {
            (0, 0, 0): 0,
            (0, 0, 1): 1,
            (0, 1, 1): 2,
            (0, 1, 0): 3,
            (1, 1, 0): 4,
            (1, 1, 1): 5,
            (1, 0, 1): 6,
            (1, 0, 0): 7,
        }

        phase_indices = np.array([
            gray_to_binary[tuple(group)]
            for group in bit_groups
        ])

        # Calculate phase angles.
        phases = 2.0 * np.pi * phase_indices / 8

        # Generate complex symbols.
        symbols = np.exp(1j * phases)

        return symbols.astype(np.complex64)
