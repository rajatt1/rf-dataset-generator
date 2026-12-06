
from abc import ABC, abstractmethod
import numpy as np


class BaseChannel(ABC):
    """Abstract base class for RF channel models."""

    @abstractmethod
    def apply(
        self,
        signal: np.ndarray,
        snr_db: float
    ) -> np.ndarray:
        """Apply channel effects to an input complex signal."""
        raise NotImplementedError

    @abstractmethod
    def get_info(self) -> dict:
        """Return channel configuration information."""
        raise NotImplementedError
