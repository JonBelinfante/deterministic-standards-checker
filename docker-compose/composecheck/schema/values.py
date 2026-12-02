# python-kind: library
"""What a tree node is, in the terms the schema uses: its JSON type, its Python value, and whether it is a bare
interpolation reference (decision 011). Plain scalars are resolved as YAML 1.2 core values; quoted and block scalars
are strings."""

from __future__ import annotations

from decimal import Decimal
import re
from typing import Any

from composecheck.interpolation import whole_reference
from composecheck.yaml.tree import Alias, Mapping, Scalar, Sequence

NULL_WORDS = ("~", "null", "Null", "NULL")
BOOLEAN_WORDS = {
    "true": True,
    "True": True,
    "TRUE": True,
    "false": False,
    "False": False,
    "FALSE": False
}
INTEGER = re.compile(r"[-+]?[0-9]+")
NUMBER = re.compile(r"[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?")
ALIAS_MARK = object()  # an alias is not resolved, so its value is unknown


def type_of(node) -> tuple[str, Any]:
    if isinstance(node, Mapping):
        return "object", None
    if isinstance(node, Sequence):
        return "array", None
    if isinstance(node, Alias):
        return "alias", ALIAS_MARK
    if node.style == "empty":
        return "null", None
    if node.style != "plain":
        return "string", node.value
    return _plain_type(node.value)


def _plain_type(text: str) -> tuple[str, Any]:
    """The type of a plain scalar, from its text."""
    if text == "" or text in NULL_WORDS:
        return "null", None
    if text in BOOLEAN_WORDS:
        return "boolean", BOOLEAN_WORDS[text]
    if INTEGER.fullmatch(text):
        return "integer", int(text)
    if NUMBER.fullmatch(text):
        # exact, and no float is used (the verdict holds no floats)
        return "number", Decimal(text)
    return "string", text


def to_python(node) -> Any:
    """The node as plain Python data, for enum and uniqueItems comparisons."""
    if isinstance(node, Mapping):
        return {key.value: to_python(value) for key, value in node.entries}
    if isinstance(node, Sequence):
        return [to_python(item) for item in node.items]
    return type_of(node)[1]


def is_bare(node) -> bool:
    """True for a scalar that is one `${NAME...}` reference. Its value is unknown until the environment is given,
    so it is accepted where a string, number, integer or boolean is expected (decision 011)."""
    return isinstance(node, Scalar) and whole_reference(node.value) is not None
