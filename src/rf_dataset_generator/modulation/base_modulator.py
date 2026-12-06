
from abc import ABC, abstractmethod
import numpy as np


class BaseModulator(ABC):
    """
    Abstract interface for digital modulation schemes.

    Every concrete modulator must implement modulate().
    """

    @property
    @abstractmethod
    def modulation_name(self) -> str:
        """Return the modulation scheme name."""
        raise NotImplementedError

    @property
    @abstractmethod
    def bits_per_symbol(self) -> int:
        """Return the number of bits represented by one symbol."""
        raise NotImplementedError

    @property
    def constellation_size(self) -> int:
        """Return the number of possible constellation points."""
        return 2 ** self.bits_per_symbol

    @abstractmethod
    def modulate(self, bits: np.ndarray) -> np.ndarray:
        """
        Convert binary input data into complex modulation symbols.

        Args:
            bits: One-dimensional binary NumPy array.

        Returns:
            One-dimensional array of complex symbols.
        """
        raise NotImplementedError
