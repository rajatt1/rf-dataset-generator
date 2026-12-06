
from abc import ABC, abstractmethod
import numpy as np


class BaseSignalSource(ABC):

    @abstractmethod
    def generate(self, num_samples: int) -> np.ndarray:
        """
        Generate samples from the signal source.
        """
        raise NotImplementedError(
            "Subclasses must implement generate()."
        )
