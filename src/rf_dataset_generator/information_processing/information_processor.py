from dataclasses import dataclass
import numpy as np

from .byte_to_bit_converter import ByteToBitConverter
from .symbol_to_bit_converter import SymbolToBitConverter


@dataclass
class ProcessingMetadata:
    """Metadata describing information processing."""

    source_type: str
    original_input_length: int
    original_input_dtype: str
    encoding: str
    bit_order: str
    padding_policy: str
    modulation_scheme: str
    bits_per_symbol: int
    original_bit_count: int
    padding_bits: int
    final_bit_count: int


@dataclass
class ProcessingResult:
    """Output of the information processing stage."""

    bits: np.ndarray
    metadata: ProcessingMetadata


class InformationProcessor:
    """Convert information source outputs into modulation-ready bits."""

    MODULATION_BITS = {
        "BPSK": 1,
        "QPSK": 2,
        "8PSK": 3,
        "16QAM": 4,
    }

    SUPPORTED_SOURCES = {
        "random_bit",
        "random_byte",
        "random_symbol",
        "text",
    }

    def process(self, data: np.ndarray, config) -> ProcessingResult:
        """
        Process source data using an M1ExperimentConfig.

        Returns:
            ProcessingResult containing binary bits and metadata.
        """

        source_type = config.source.source_type.lower()

        if source_type not in self.SUPPORTED_SOURCES:
            raise ValueError(
                f"Unsupported source type: {source_type}"
            )

        if config.processing.encoding != "binary":
            raise ValueError("Only binary encoding is supported.")

        bit_order = config.processing.bit_order
        padding_policy = config.processing.padding_policy

        if bit_order not in {"msb_first", "lsb_first"}:
            raise ValueError(f"Unsupported bit order: {bit_order}")

        if padding_policy not in {"error", "zero_pad"}:
            raise ValueError(
                f"Unsupported padding policy: {padding_policy}"
            )

        scheme = config.modulation.scheme.upper()

        if scheme not in self.MODULATION_BITS:
            raise ValueError(f"Unsupported modulation: {scheme}")

        bits_per_symbol = self.MODULATION_BITS[scheme]

        data = np.asarray(data)

        if data.ndim != 1:
            raise ValueError("Input data must be one-dimensional.")

        if data.size == 0:
            raise ValueError("Input data must not be empty.")

        original_length = int(data.size)
        original_dtype = str(data.dtype)

        # --------------------------------------------------
        # 1. Convert source data into bits
        # --------------------------------------------------

        if source_type == "random_bit":

            if (
                not np.issubdtype(data.dtype, np.integer)
                or np.issubdtype(data.dtype, np.bool_)
            ):
                raise TypeError(
                    "Random bit input must contain integer 0/1 values."
                )

            if not np.all((data == 0) | (data == 1)):
                raise ValueError(
                    "Random bit input can contain only 0 and 1."
                )

            bits = data.astype(np.uint8, copy=True)

        elif source_type in {"random_byte", "text"}:

            if data.dtype != np.uint8:
                raise TypeError(
                    f"{source_type} input must have dtype uint8."
                )

            bits = ByteToBitConverter.convert(
                data,
                bit_order=bit_order
            )

        elif source_type == "random_symbol":

            if config.source.alphabet_size is None:
                raise ValueError(
                    "alphabet_size is required for random_symbol."
                )

            bits = SymbolToBitConverter.convert(
                data,
                alphabet_size=config.source.alphabet_size,
                bit_order=bit_order
            )

        # --------------------------------------------------
        # 2. Apply modulation-compatible padding
        # --------------------------------------------------

        original_bit_count = int(bits.size)

        remainder = original_bit_count % bits_per_symbol

        padding_bits = (
            (bits_per_symbol - remainder) % bits_per_symbol
        )

        if padding_bits > 0:

            if padding_policy == "error":
                raise ValueError(
                    f"{original_bit_count} bits cannot be grouped into "
                    f"{scheme} symbols "
                    f"({bits_per_symbol} bits per symbol). "
                    f"Required padding: {padding_bits} bit(s)."
                )

            bits = np.concatenate([
                bits,
                np.zeros(padding_bits, dtype=np.uint8)
            ])

        # --------------------------------------------------
        # 3. Prepare metadata
        # --------------------------------------------------

        metadata = ProcessingMetadata(
            source_type=source_type,
            original_input_length=original_length,
            original_input_dtype=original_dtype,
            encoding=config.processing.encoding,
            bit_order=bit_order,
            padding_policy=padding_policy,
            modulation_scheme=scheme,
            bits_per_symbol=bits_per_symbol,
            original_bit_count=original_bit_count,
            padding_bits=padding_bits,
            final_bit_count=int(bits.size),
        )

        return ProcessingResult(
            bits=bits,
            metadata=metadata
        )
