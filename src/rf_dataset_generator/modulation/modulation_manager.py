
from typing import Type

from .base_modulator import BaseModulator
from .bpsk import BPSKModulator
from .qpsk import QPSKModulator
from .psk8 import PSK8Modulator
from .qam16 import QAM16Modulator


class ModulationManager:
    """
    Factory for creating digital modulation instances.
    """

    _modulators: dict[str, Type[BaseModulator]] = {
        "BPSK": BPSKModulator,
        "QPSK": QPSKModulator,
        "8PSK": PSK8Modulator,
        "16QAM": QAM16Modulator,
    }

    @classmethod
    def create(cls, modulation_type: str) -> BaseModulator:
        """
        Create a modulator using its registered name.

        Args:
            modulation_type: Name of the modulation scheme.

        Returns:
            An instance of the requested modulator.
        """

        if not isinstance(modulation_type, str):
            raise TypeError("modulation_type must be a string.")

        modulation_type = modulation_type.upper()

        if modulation_type not in cls._modulators:
            available = ", ".join(cls._modulators.keys())

            raise ValueError(
                f"Unknown modulation type: '{modulation_type}'. "
                f"Available modulators: {available}"
            )

        modulator_class = cls._modulators[modulation_type]

        return modulator_class()
