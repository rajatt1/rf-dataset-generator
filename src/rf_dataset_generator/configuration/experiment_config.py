
"""
M1-T01: RF Signal Generation Experiment Configuration.

Defines structured configuration classes for the M1 signal
generation pipeline.

Configuration loading and validation are handled separately.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ExperimentSettings:
    """General experiment identification and reproducibility settings."""

    experiment_id: str
    name: str
    description: str = ""
    random_seed: Optional[int] = None


@dataclass
class SourceConfig:
    """Configuration for information source generation."""

    source_type: str
    num_bits: Optional[int] = None
    num_bytes: Optional[int] = None
    num_symbols: Optional[int] = None
    alphabet_size: Optional[int] = None
    text: Optional[str] = None


@dataclass
class ProcessingConfig:
    """Configuration for information processing before modulation."""

    encoding: str = "binary"
    bit_order: str = "msb_first"
    padding_policy: str = "error"


@dataclass
class ModulationConfig:
    """Digital modulation configuration."""

    scheme: str


@dataclass
class SignalConfig:
    """Baseband signal generation configuration."""

    samples_per_symbol: int = 4
    symbol_rate: Optional[float] = None


@dataclass
class PulseShapingConfig:
    """Pulse shaping configuration."""

    enabled: bool = True
    filter_type: str = "RRC"
    roll_off: float = 0.35
    span_symbols: int = 10


@dataclass
class OutputConfig:
    """Generated signal output representation."""

    dtype: str = "complex64"


@dataclass
class M1ExperimentConfig:
    """
    Complete configuration for one M1 signal generation experiment.
    """

    experiment: ExperimentSettings
    source: SourceConfig
    processing: ProcessingConfig
    modulation: ModulationConfig
    signal: SignalConfig
    pulse_shaping: PulseShapingConfig
    output: OutputConfig
