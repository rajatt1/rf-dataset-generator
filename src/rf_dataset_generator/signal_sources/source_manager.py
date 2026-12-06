
from typing import Type

from .base_source import BaseSignalSource
from .random_bit_source import RandomBitSource


class SourceManager:
    """
    Factory for creating signal source instances.
    """

    _sources: dict[str, Type[BaseSignalSource]] = {
        "random_bit": RandomBitSource,
    }

    @classmethod
    def create(
        cls,
        source_type: str,
        **kwargs
    ) -> BaseSignalSource:
        """
        Create a signal source using its registered name.

        Args:
            source_type: Registered source identifier.
            **kwargs: Arguments passed to the source constructor.

        Returns:
            An instance of a BaseSignalSource subclass.

        Raises:
            ValueError: If the source type is not registered.
        """

        if source_type not in cls._sources:
            available = ", ".join(cls._sources.keys())

            raise ValueError(
                f"Unknown source type: '{source_type}'. "
                f"Available sources: {available}"
            )

        source_class = cls._sources[source_type]

        return source_class(**kwargs)
