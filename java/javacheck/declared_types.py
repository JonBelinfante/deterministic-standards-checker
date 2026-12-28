# python-kind: library
"""The types a file gives to a simple name, in every declaration of it.

A name is declared by a field, a local variable, a parameter (of a
method, a constructor, a lambda or a record), the variable of an
enhanced `for`, a resource, a `catch`, a type pattern or an enum
constant. The file is read as a whole: a name has one entry for each
declaration, whatever the scope, so a rule that asks for "every
declaration" is true for every scope. The module judges nothing.

A type is written as its tokens joined with no space, with `[]` for each
pair of array brackets and for `...`. A declaration with no written type
(a `var`, a lambda parameter with no type, an enum constant) has the
text "" so that it is never taken for one type.
"""

__all__ = ["declared_types", "one_type"]

from collections.abc import Callable, Iterator, Mapping, Sequence

from javacheck import nodes
from javacheck.syntax import tree

Spelling = Callable[[int], str]
Entry = tuple[int, str]


def _text(kind: tree.Node | None, spelling: Spelling, extra: int) -> str:
    """Write a type with `extra` more pairs of array brackets."""
    if kind is None:
        return ""
    words = [spelling(index) for index in range(kind.first, kind.last + 1)]
    written = "".join(words)
    return "" if written == "var" else written + "[]" * extra


def _declarators(found: tree.Node, spelling: Spelling) -> Iterator[Entry]:
    for item in found.declarators:
        yield item.name, _text(found.type, spelling, item.dimensions)


def _parameter(found: tree.Parameter, spelling: Spelling) -> Iterator[Entry]:
    extra = found.dimensions + int(found.is_varargs)
    yield found.name, _text(found.type, spelling, extra)


def _catch(found: tree.CatchClause, spelling: Spelling) -> Iterator[Entry]:
    texts = (_text(kind, spelling, 0) for kind in found.types)
    yield found.name, "|".join(texts)


def _resource(found: tree.Resource, spelling: Spelling) -> Iterator[Entry]:
    if found.name is not None:
        yield found.name, _text(found.type, spelling, 0)


def _typed(found: tree.Node, spelling: Spelling) -> Iterator[Entry]:
    """Give the one name that a node with a `type` and a `name` declares."""
    yield found.name, _text(found.type, spelling, 0)


def _constant(found: tree.EnumConstant, spelling: Spelling) -> Iterator[Entry]:
    yield found.name, ""


_READERS: tuple[tuple[type[tree.Node], Callable[..., Iterator[Entry]]], ...] = (
    (tree.FieldDecl, _declarators),
    (tree.LocalVariableStatement, _declarators),
    (tree.Parameter, _parameter),
    (tree.CatchClause, _catch),
    (tree.Resource, _resource),
    (tree.ForEachStatement, _typed),
    (tree.TypePattern, _typed),
    (tree.EnumConstant, _constant),
)


def _entries(unit: tree.CompilationUnit, spelling: Spelling) -> Iterator[Entry]:
    """Give the name token and the type text of every declaration."""
    for item in nodes.below(unit):
        for kind, read in _READERS:
            if isinstance(item, kind):
                yield from read(item, spelling)


def declared_types(
    unit: tree.CompilationUnit, spelling: Spelling
) -> dict[str, tuple[str, ...]]:
    """Give the written type of every declaration of every name in a file.

    Args:
        unit: The compilation unit.
        spelling: The text of a token, from its index.

    Returns:
        For each simple name, the type texts of its declarations in the
        order of the source, one for each declaration.
    """
    found: dict[str, list[str]] = {}
    for index, text in _entries(unit, spelling):
        found.setdefault(spelling(index), []).append(text)
    return {name: tuple(texts) for name, texts in found.items()}


def one_type(types: Mapping[str, Sequence[str]], name: str) -> str | None:
    """Give the type that every declaration of a name has, if there is one.

    Args:
        types: The result of `declared_types`.
        name: A simple name.

    Returns:
        The text of the type when the name is declared and every
        declaration writes that same type, or None when it is not
        declared, when two declarations differ, or when one has no
        written type.
    """
    texts = set(types.get(name, ()))
    if len(texts) != 1:
        return None
    (text,) = texts
    return text or None
