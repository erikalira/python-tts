"""Narrowing for values parsed from JSON or read from storage."""

from __future__ import annotations

from typing import SupportsFloat, SupportsIndex, SupportsInt, TypeGuard


def is_json_object(value: object) -> TypeGuard[dict[str, object]]:
    """Narrow a value that came out of a JSON parser to an object.

    JSON object keys are always strings, so the ``dict`` check proves the whole
    type. Do not use it on a dictionary built any other way.
    """
    return isinstance(value, dict)


def is_json_array(value: object) -> TypeGuard[list[object]]:
    return isinstance(value, list)


def require_json_object(value: object) -> dict[str, object]:
    """Return ``value`` as a JSON object, for readers that only ever called ``.get`` on it.

    Anything else raises the ``AttributeError`` that call would have raised.
    """
    if not is_json_object(value):
        raise AttributeError(f"'{type(value).__name__}' object has no attribute 'get'")
    return value


def coerce_int(value: object) -> int:
    """``int(value)`` for an unproven value, with ``int``'s own accept and reject rules."""
    if isinstance(value, str | bytes | bytearray | SupportsInt | SupportsIndex):
        return int(value)
    raise TypeError(f"int() argument must be a string, a bytes-like object or a real number, not '{_name(value)}'")


def coerce_float(value: object) -> float:
    """``float(value)`` for an unproven value, with ``float``'s own accept and reject rules."""
    if isinstance(value, str | bytes | bytearray | SupportsFloat | SupportsIndex):
        return float(value)
    raise TypeError(f"float() argument must be a string or a real number, not '{_name(value)}'")


def _name(value: object) -> str:
    return type(value).__name__
