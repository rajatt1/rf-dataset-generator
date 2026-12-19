
import numpy as np

from .base_source import BaseSignalSource


class RandomByteSource(BaseSignalSource):
    """
    Generate random byte sequences.

    Output:
        NumPy array with dtype uint8.
        Values range from 0 to 255.
    """

    def __init__(self, seed: int = 42):
        self.seed = seed
        self.rng = np.random.default_rng(seed)

    def generate(self, num_bytes: int) -> np.ndarray:

        if not isinstance(num_bytes, (int, np.integer)):
            raise TypeError("num_bytes must be an integer.")

        if isinstance(num_bytes, (bool, np.bool_)) or num_bytes <= 0:
            raise ValueError("num_bytes must be greater than zero.")

        return self.rng.integers(
            low=0,
            high=256,
            size=num_bytes,
            dtype=np.uint8,
        )
