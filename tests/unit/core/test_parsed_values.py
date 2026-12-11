"""The coercion helpers must accept and reject exactly what the builtins do."""

from decimal import Decimal

import pytest

from src.core.parsed_values import coerce_float, coerce_int, require_json_object

VALUES = [1, True, 1.9, "12", " 12 ", "1.5", "x", b"7", Decimal("3"), float("inf"), float("nan"), None, [], {}]


def _outcome(function, value):
    try:
        return repr(function(value))
    except Exception as exc:
        return type(exc)


@pytest.mark.parametrize("value", VALUES, ids=repr)
@pytest.mark.parametrize(("coerce", "builtin"), [(coerce_int, int), (coerce_float, float)])
def test_coercion_matches_the_builtin(coerce, builtin, value):
    assert _outcome(coerce, value) == _outcome(builtin, value)


def test_require_json_object_raises_what_get_raised():
    with pytest.raises(AttributeError, match="'str' object has no attribute 'get'"):
        require_json_object("text")
