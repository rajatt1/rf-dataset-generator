
import numpy as np

from .base_channel import BaseChannel


class ChannelManager:
    """Manage and execute a sequence of RF channel models."""

    def __init__(self):
        self.channels = []

    def add_channel(self, channel: BaseChannel) -> None:
        """Register a channel in the processing pipeline."""

        if not isinstance(channel, BaseChannel):
            raise TypeError(
                "channel must be an instance of BaseChannel."
            )

        self.channels.append(channel)

    def remove_channel(self, channel_name: str) -> None:
        """Remove the first channel matching its class name."""

        if not isinstance(channel_name, str) or not channel_name.strip():
            raise ValueError("channel_name must be a non-empty string.")

        for index, channel in enumerate(self.channels):
            if channel.__class__.__name__ == channel_name:
                del self.channels[index]
                return

        raise ValueError(
            f"Channel '{channel_name}' is not registered."
        )

    def apply_channels(self, signal: np.ndarray) -> np.ndarray:
        """Apply registered channels sequentially."""

        if not isinstance(signal, np.ndarray):
            raise TypeError("signal must be a NumPy array.")

        if signal.ndim != 1 or signal.size == 0:
            raise ValueError("signal must be a non-empty 1D array.")

        if not np.iscomplexobj(signal):
            raise TypeError("signal must contain complex I/Q samples.")

        if not np.all(np.isfinite(signal)):
            raise ValueError("signal must contain finite values.")

        if not self.channels:
            raise ValueError("No channels have been registered.")

        output = signal.copy()

        for channel in self.channels:
            output = channel.apply(output)

        return output

    def get_channel_info(self) -> list:
        """Return information about all registered channels."""

        return [
            channel.get_info()
            for channel in self.channels
        ]

    def clear_channels(self) -> None:
        """Remove all registered channels."""

        self.channels.clear()

    def __len__(self) -> int:
        return len(self.channels)
