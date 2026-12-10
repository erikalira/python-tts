"""Typed errors that adapters raise so callers never classify by message text."""


class VoiceChannelError(RuntimeError):
    """A voice channel operation failed."""


class VoiceConnectionError(VoiceChannelError):
    """The voice connection could not be established or was lost."""


class VoicePermissionError(VoiceChannelError):
    """The platform refused the voice operation for lack of permission."""


class RuntimeShuttingDownError(RuntimeError):
    """The process is shutting down and can no longer start new work."""
