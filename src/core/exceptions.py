"""Errors that cross the voice channel contract.

They derive from ``RuntimeError`` so that broad handlers keep catching them.
"""


class VoiceChannelError(RuntimeError):
    """Base class for voice channel failures."""


class VoiceConnectionError(VoiceChannelError):
    """The voice connection cannot be established, restored or kept."""


class VoicePermissionError(VoiceChannelError):
    """Discord explicitly refused a voice operation for lack of permission."""


class RuntimeShuttingDownError(RuntimeError):
    """The process is shutting down and can no longer start new work."""
