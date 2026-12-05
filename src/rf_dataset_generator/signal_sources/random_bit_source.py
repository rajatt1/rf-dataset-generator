
import numpy as np


class RandomBitSource:
    """
    Generate reproducible random binary sequences.
    """

    def __init__(self, seed: int = 42):
        self.seed = seed
        self.rng = np.random.default_rng(seed)

    def generate(self, num_bits: int) -> np.ndarray:

        if not isinstance(num_bits, (int, np.integer)):
            raise TypeError("num_bits must be an integer.")

        if isinstance(num_bits, (bool, np.bool_)) or num_bits <= 0:
            raise ValueError("num_bits must be greater than zero.")

        bits = self.rng.integers(
            low=0,
            high=2,
            size=num_bits,
            dtype=np.uint8
        )

        return bits
