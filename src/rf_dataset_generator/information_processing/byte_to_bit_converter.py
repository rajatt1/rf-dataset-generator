import numpy as np


class ByteToBitConverter:
    """Convert uint8 byte sequences into binary bit sequences."""

    SUPPORTED_BIT_ORDERS = {"msb_first", "lsb_first"}

    @classmethod
    def convert(cls, data: np.ndarray, bit_order: str = "msb_first") -> np.ndarray:

        if bit_order not in cls.SUPPORTED_BIT_ORDERS:
            raise ValueError(
                f"Unsupported bit order: {bit_order}"
            )

        data = np.asarray(data)

        if data.ndim != 1:
            raise ValueError("Byte input must be a one-dimensional array.")

        if data.size == 0:
            raise ValueError("Byte input must not be empty.")

        if data.dtype != np.uint8:
            raise TypeError("Byte input must have dtype uint8.")

        numpy_bit_order = (
            "big" if bit_order == "msb_first" else "little"
        )

        return np.unpackbits(
            data,
            bitorder=numpy_bit_order
        ).astype(np.uint8, copy=False)
