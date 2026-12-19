
import numpy as np

from .base_source import BaseSignalSource


class RandomSymbolSource(BaseSignalSource):
    """
    Generate random integer symbol indices.

    Symbols range from 0 to alphabet_size - 1.

    The output dtype is selected according to the alphabet size.
    """

    def __init__(self, alphabet_size: int, seed: int = 42):

        if not isinstance(alphabet_size, (int, np.integer)):
            raise TypeError("alphabet_size must be an integer.")

        if isinstance(alphabet_size, (bool, np.bool_)) or alphabet_size < 2:
            raise ValueError("alphabet_size must be at least 2.")

        if alphabet_size > np.iinfo(np.uint64).max:
            raise ValueError("alphabet_size exceeds uint64 capacity.")

        self.alphabet_size = int(alphabet_size)
        self.seed = seed
        self.rng = np.random.default_rng(seed)

        if self.alphabet_size <= 2**8:
            self.dtype = np.uint8
        elif self.alphabet_size <= 2**16:
            self.dtype = np.uint16
        elif self.alphabet_size <= 2**32:
            self.dtype = np.uint32
        else:
            self.dtype = np.uint64

    def generate(self, num_symbols: int) -> np.ndarray:

        if not isinstance(num_symbols, (int, np.integer)):
            raise TypeError("num_symbols must be an integer.")

        if isinstance(num_symbols, (bool, np.bool_)) or num_symbols <= 0:
            raise ValueError("num_symbols must be greater than zero.")

        return self.rng.integers(
            low=0,
            high=self.alphabet_size,
            size=num_symbols,
            dtype=self.dtype,
        )
