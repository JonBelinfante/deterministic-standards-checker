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
from javacheck.syntax import tree_base, tree_decls, tree_stmts, tree_types

type Spelling = Callable[[int], str]
type Entry = tuple[int, str]


def _text(kind: tree_base.Node | None, spelling: Spelling, extra: int) -> str:
    # Write a type with `extra` more pairs of array brackets.
    if kind is None:
        return ""
    words = [spelling(index) for index in range(kind.first, kind.last + 1)]
    written = "".join(words)
    return "" if written == "var" else written + "[]" * extra


def _declarators(found: tree_base.Node, spelling: Spelling) -> Iterator[Entry]:
    for item in found.declarators:
        yield item.name, _text(found.type, spelling, item.dimensions)


def _parameter(
    found: tree_types.Parameter, spelling: Spelling
) -> Iterator[Entry]:
    extra = found.dimensions + int(found.is_varargs)
    yield found.name, _text(found.type, spelling, extra)


def _catch(
    found: tree_stmts.CatchClause, spelling: Spelling
) -> Iterator[Entry]:
    texts = (_text(kind, spelling, 0) for kind in found.types)
    yield found.name, "|".join(texts)


def _resource(
    found: tree_stmts.Resource, spelling: Spelling
) -> Iterator[Entry]:
    if found.name is not None:
        yield found.name, _text(found.type, spelling, 0)


def _typed(found: tree_base.Node, spelling: Spelling) -> Iterator[Entry]:
    # Give the one name that a node with a `type` and a `name` declares.
    yield found.name, _text(found.type, spelling, 0)


def _constant(
    found: tree_decls.EnumConstant, spelling: Spelling
) -> Iterator[Entry]:
    yield found.name, ""


_READERS: tuple[
    tuple[type[tree_base.Node], Callable[..., Iterator[Entry]]], ...
] = (
    (tree_decls.FieldDecl, _declarators),
    (tree_stmts.LocalVariableStatement, _declarators),
    (tree_types.Parameter, _parameter),
    (tree_stmts.CatchClause, _catch),
    (tree_stmts.Resource, _resource),
    (tree_stmts.ForEachStatement, _typed),
    (tree_types.TypePattern, _typed),
    (tree_decls.EnumConstant, _constant),
)


def _entries(
    unit: tree_decls.CompilationUnit, spelling: Spelling
) -> Iterator[Entry]:
    # Give the name token and the type text of every declaration.
    for item in nodes.below(unit):
        for kind, read in _READERS:
            if isinstance(item, kind):
                yield from read(item, spelling)


def declared_types(
    unit: tree_decls.CompilationUnit, spelling: Spelling
) -> dict[str, tuple[str, ...]]:
    """Give the written type of every declaration of every name.

    Args:
        unit: The compilation unit.
        spelling: The text of a token, from its index.

    Returns:
        For each simple name, the type texts of its declarations in the
        order of the source, one for each declaration.
    """
    found: dict[str, tuple[str, ...]] = {}
    for index, text in _entries(unit, spelling):
        name = spelling(index)
        found[name] = (*found.get(name, ()), text)
    return found


def one_type(types: Mapping[str, Sequence[str]], name: str) -> str | None:
    """Give the type that every declaration of a name has, if any.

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
