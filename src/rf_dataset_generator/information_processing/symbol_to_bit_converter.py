import numpy as np


class SymbolToBitConverter:
    """Convert integer symbol indices into fixed-width binary labels."""

    SUPPORTED_BIT_ORDERS = {"msb_first", "lsb_first"}

    @classmethod
    def convert(
        cls,
        symbols: np.ndarray,
        alphabet_size: int,
        bit_order: str = "msb_first"
    ) -> np.ndarray:

        if not isinstance(alphabet_size, (int, np.integer)):
            raise TypeError("alphabet_size must be an integer.")

        if isinstance(alphabet_size, (bool, np.bool_)) or alphabet_size < 2:
            raise ValueError("alphabet_size must be at least 2.")

        if alphabet_size > np.iinfo(np.uint64).max:
            raise ValueError("alphabet_size exceeds uint64 capacity.")

        if bit_order not in cls.SUPPORTED_BIT_ORDERS:
            raise ValueError(f"Unsupported bit order: {bit_order}")

        symbols = np.asarray(symbols)

        if symbols.ndim != 1:
            raise ValueError("Symbols must be a one-dimensional array.")

        if symbols.size == 0:
            raise ValueError("Symbols must not be empty.")

        if not np.issubdtype(symbols.dtype, np.integer):
            raise TypeError("Symbols must contain integer values.")

        if np.issubdtype(symbols.dtype, np.bool_):
            raise TypeError("Boolean values are not valid symbol indices.")

        width = (int(alphabet_size) - 1).bit_length()

        output = np.empty(
            symbols.size * width,
            dtype=np.uint8
        )

        position = 0

        for symbol in symbols:
            value = int(symbol)

            if value < 0 or value >= alphabet_size:
                raise ValueError(
                    f"Symbol index {value} is outside the valid range "
                    f"[0, {alphabet_size - 1}]."
                )

            for bit_position in range(width):
                shift = (
                    width - 1 - bit_position
                    if bit_order == "msb_first"
                    else bit_position
                )

                output[position] = (value >> shift) & 1
                position += 1

        return output
