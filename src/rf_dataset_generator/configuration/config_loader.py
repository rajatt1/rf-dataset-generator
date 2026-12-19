
"""
M1-T01: Experiment Configuration Loader.

Supports Python dictionaries and YAML files.
Also supports loading and validating in one operation.
"""

from pathlib import Path
from collections.abc import Mapping
import yaml

from .experiment_config import (
    ExperimentSettings,
    SourceConfig,
    ProcessingConfig,
    ModulationConfig,
    SignalConfig,
    PulseShapingConfig,
    OutputConfig,
    M1ExperimentConfig,
)


class ConfigLoader:
    """Loads M1 experiment configurations."""

    REQUIRED_SECTIONS = {
        "experiment",
        "source",
        "modulation",
    }

    OPTIONAL_SECTIONS = {
        "processing",
        "signal",
        "pulse_shaping",
        "output",
    }

    SECTION_CLASSES = {
        "experiment": ExperimentSettings,
        "source": SourceConfig,
        "processing": ProcessingConfig,
        "modulation": ModulationConfig,
        "signal": SignalConfig,
        "pulse_shaping": PulseShapingConfig,
        "output": OutputConfig,
    }

    @classmethod
    def load_from_dict(cls, data: dict) -> M1ExperimentConfig:
        """Convert a dictionary into M1ExperimentConfig."""

        if not isinstance(data, Mapping):
            raise TypeError("Configuration must be a dictionary or mapping.")

        allowed_sections = cls.REQUIRED_SECTIONS | cls.OPTIONAL_SECTIONS

        unknown_sections = set(data) - allowed_sections
        if unknown_sections:
            raise ValueError(
                f"Unknown configuration sections: {sorted(unknown_sections)}"
            )

        missing_sections = cls.REQUIRED_SECTIONS - set(data)
        if missing_sections:
            raise ValueError(
                f"Missing required sections: {sorted(missing_sections)}"
            )

        config_objects = {}

        for section_name, section_class in cls.SECTION_CLASSES.items():

            if section_name not in data:
                continue

            section_data = data[section_name]

            if not isinstance(section_data, Mapping):
                raise TypeError(
                    f"Section '{section_name}' must be a dictionary."
                )

            allowed_fields = set(section_class.__dataclass_fields__)

            unknown_fields = set(section_data) - allowed_fields
            if unknown_fields:
                raise ValueError(
                    f"Unknown fields in '{section_name}': "
                    f"{sorted(unknown_fields)}"
                )

            try:
                config_objects[section_name] = section_class(**section_data)
            except TypeError as exc:
                raise ValueError(
                    f"Invalid fields in section '{section_name}': {exc}"
                ) from exc

        # Create omitted optional sections using their defaults.
        for section_name in cls.OPTIONAL_SECTIONS:
            if section_name not in config_objects:
                config_objects[section_name] = (
                    cls.SECTION_CLASSES[section_name]()
                )

        return M1ExperimentConfig(**config_objects)

    @classmethod
    def load_from_yaml(cls, file_path: str | Path) -> M1ExperimentConfig:
        """Load an experiment configuration from a YAML file."""

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {file_path}"
            )

        if not file_path.is_file():
            raise ValueError(
                f"Configuration path is not a file: {file_path}"
            )

        try:
            with file_path.open("r", encoding="utf-8") as file:
                data = yaml.safe_load(file)
        except yaml.YAMLError as exc:
            raise ValueError(
                f"Invalid YAML configuration: {exc}"
            ) from exc

        if data is None:
            raise ValueError("YAML configuration file is empty.")

        return cls.load_from_dict(data)

    @classmethod
    def load_and_validate_from_dict(cls, data: dict) -> M1ExperimentConfig:
        """Load and validate an experiment from a dictionary."""

        from .config_validator import ConfigValidator

        config = cls.load_from_dict(data)
        return ConfigValidator.validate(config)

    @classmethod
    def load_and_validate_from_yaml(
        cls,
        file_path: str | Path
    ) -> M1ExperimentConfig:
        """Load and validate an experiment from a YAML file."""

        from .config_validator import ConfigValidator

        config = cls.load_from_yaml(file_path)
        return ConfigValidator.validate(config)
