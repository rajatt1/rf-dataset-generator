
import numpy as np

from .base_source import BaseSignalSource


class TextSource(BaseSignalSource):
    """
    Convert user-provided text into UTF-8 bytes.

    Output:
        NumPy array with dtype uint8.
    """

    def __init__(self, text: str):

        if not isinstance(text, str):
            raise TypeError("text must be a string.")

        if not text:
            raise ValueError("text must not be empty.")

        self.text = text
        self.encoding = "utf-8"

    def generate(self) -> np.ndarray:
        """
        Encode the complete text into UTF-8 bytes.
        """

        encoded_bytes = self.text.encode(self.encoding)

        return np.frombuffer(
            encoded_bytes,
            dtype=np.uint8
        ).copy()
