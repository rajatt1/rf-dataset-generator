
from typing import Type

from .base_source import BaseSignalSource
from .random_bit_source import RandomBitSource
from .random_byte_source import RandomByteSource
from .random_symbol_source import RandomSymbolSource
from .text_source import TextSource


class SourceManager:
    """
    Factory and registry for creating signal source instances.
    """

    _sources: dict[str, Type[BaseSignalSource]] = {
        "random_bit": RandomBitSource,
        "random_byte": RandomByteSource,
        "random_symbol": RandomSymbolSource,
        "text": TextSource,
    }

    @classmethod
    def create(
        cls,
        source_type: str,
        **kwargs
    ) -> BaseSignalSource:
        """
        Create a registered signal source.

        Args:
            source_type: Registered source identifier.
            **kwargs: Arguments passed to the source constructor.

        Returns:
            An instance of a registered signal source.
        """

        if not isinstance(source_type, str):
            raise TypeError("source_type must be a string.")

        if source_type not in cls._sources:
            available = ", ".join(sorted(cls._sources.keys()))

            raise ValueError(
                f"Unknown source type: '{source_type}'. "
                f"Available sources: {available}"
            )

        source_class = cls._sources[source_type]

        return source_class(**kwargs)

    @classmethod
    def register(
        cls,
        source_type: str,
        source_class: Type[BaseSignalSource],
        overwrite: bool = False
    ) -> None:
        """
        Register a new signal source class.

        Args:
            source_type: Name used to create the source.
            source_class: Concrete BaseSignalSource subclass.
            overwrite: Whether to replace an existing registration.
        """

        if not isinstance(source_type, str):
            raise TypeError("source_type must be a string.")

        if not source_type.strip():
            raise ValueError("source_type must not be empty.")

        if not isinstance(source_class, type):
            raise TypeError("source_class must be a class.")

        if not issubclass(source_class, BaseSignalSource):
            raise TypeError(
                "source_class must inherit from BaseSignalSource."
            )

        if source_class is BaseSignalSource:
            raise TypeError(
                "BaseSignalSource itself cannot be registered."
            )

        if source_type in cls._sources and not overwrite:
            raise ValueError(
                f"Source type '{source_type}' is already registered."
            )

        cls._sources[source_type] = source_class

    @classmethod
    def available_sources(cls) -> list[str]:
        """
        Return the names of all registered sources.
        """

        return sorted(cls._sources.keys())
