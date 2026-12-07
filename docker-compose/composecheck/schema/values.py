# python-kind: library
"""What a tree node is, in the terms the schema uses.

That is its JSON type, its Python value, and whether it is a bare
interpolation reference (decision 011). Plain scalars are resolved as
YAML 1.2 core values; quoted and block scalars are strings.
"""

from __future__ import annotations

__all__ = [
    "ALIAS_MARK",
    "BOOLEAN_WORDS",
    "INTEGER",
    "NULL_WORDS",
    "NUMBER",
    "is_bare",
    "to_python",
    "type_of",
]

from decimal import Decimal
import re

from composecheck.interpolation import whole_reference
from composecheck.yaml.tree import Alias, Mapping, Node, Scalar, Sequence

NULL_WORDS = ("~", "null", "Null", "NULL")
BOOLEAN_WORDS = {
    "true": True,
    "True": True,
    "TRUE": True,
    "false": False,
    "False": False,
    "FALSE": False,
}
INTEGER = re.compile(r"[-+]?[0-9]+")
NUMBER = re.compile(
    r"""
    [-+]?
    (\.[0-9]+ | [0-9]+(\.[0-9]*)?)   # the digits and the point
    ([eE][-+]?[0-9]+)?               # the exponent
    """,
    re.VERBOSE,
)
# An alias is not resolved, so its value is unknown.
ALIAS_MARK = object()
NULL = "null"


def type_of(node: Node) -> tuple[str, object]:
    """Give the type of a node and, for a scalar, its value.

    Args:
        node: The node.

    Returns:
        The JSON type name, and the value; None for a collection.
    """
    if isinstance(node, Scalar):
        return _scalar_type(node)
    if isinstance(node, Alias):
        return "alias", ALIAS_MARK
    kinds = ((Mapping, "object"), (Sequence, "array"))
    return next(
        name for kind, name in kinds if isinstance(node, kind)
    ), None


def _scalar_type(node: Scalar) -> tuple[str, object]:
    # The type of a scalar; only a plain one is resolved.
    if node.style == "empty":
        return NULL, None
    if node.style != "plain":
        return "string", node.value
    return _plain_type(node.value)


def _plain_type(text: str) -> tuple[str, object]:
    # The type of a plain scalar, from its text.
    if not text or text in NULL_WORDS:
        return NULL, None
    if text in BOOLEAN_WORDS:
        return "boolean", BOOLEAN_WORDS[text]
    return _number_type(text)


def _number_type(text: str) -> tuple[str, object]:
    # An integer, a number, or else a string.
    if INTEGER.fullmatch(text):
        return "integer", int(text)
    if NUMBER.fullmatch(text):
        # Exact, and no float is used (the verdict holds no floats).
        return "number", Decimal(text)
    return "string", text


def to_python(node: Node) -> object:
    """Give a node as plain Python data.

    The enum and uniqueItems keywords compare such data.

    Args:
        node: The node.

    Returns:
        A dict, a list or a scalar value.
    """
    if isinstance(node, Mapping):
        return {key.value: to_python(value) for key, value in node.entries}
    if isinstance(node, Sequence):
        return [to_python(item) for item in node.items]
    return type_of(node)[1]


def is_bare(node: Node) -> bool:
    """Say whether a node is one `${NAME...}` reference.

    Its value is unknown until the environment is given, so it is
    accepted where a string, number, integer or boolean is expected
    (decision 011).

    Args:
        node: The node.

    Returns:
        True for such a scalar.
    """
    return isinstance(node, Scalar) and whole_reference(node.value) is not None
