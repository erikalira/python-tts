"""Recognize the shutdown failure raised by the standard library."""


def is_shutdown_error(error: BaseException) -> bool:
    """Return whether an error was caused by an executor that is shutting down.

    CPython reports this only as a plain ``RuntimeError``, so its message is the
    one signal available. Client libraries wrap it, hence the cause chain. Keep
    the text match here: callers rely on ``RuntimeShuttingDownError``.
    """
    seen: set[int] = set()
    current: BaseException | None = error
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if isinstance(current, RuntimeError):
            message = str(current).lower()
            if "interpreter shutdown" in message or "cannot schedule new futures" in message:
                return True
        current = current.__cause__ or current.__context__
    return False
