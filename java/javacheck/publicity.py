# python-kind: library
"""Which declarations are public API, by the standard's Definitions.

A type, method, constructor or field is public API when it is `public`
or `protected` and every type that encloses it is `public` or
`protected`; a top-level type must be `public`. A member of an
interface or annotation type is public without the modifier unless it
is `private`. This is the one place that decides it, so that DOC, CONC
and IMM cannot disagree. It judges nothing.

An enum constant, a record component and an initialiser are not
declarations of those kinds and are never listed. A declaration that
sits in a method body, a lambda, an anonymous class or the body of an
enum constant is never public API.
"""

__all__ = ["has_annotation", "is_public_api", "modifier_words", "public_api"]

from collections.abc import Sequence

from javacheck.nodes import walk
from javacheck.syntax.tokens import Token
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import (
    AnnotationTypeDecl,
    CompactConstructorDecl,
    CompilationUnit,
    ConstructorDecl,
    FieldDecl,
    InterfaceDecl,
    MethodDecl,
    TypeDecl,
)
from javacheck.syntax.tree_types import Modifiers

_DECLARATIONS = (
    TypeDecl,
    MethodDecl,
    ConstructorDecl,
    CompactConstructorDecl,
    FieldDecl,
)
_OPEN = frozenset(("public", "protected"))
_NO_ACCESS = "private"
_PUBLIC = "public"


def modifier_words(
    modifiers: Modifiers | None, tokens: Sequence[Token]
) -> frozenset[str]:
    """Give the keywords of a declaration's modifiers.

    Args:
        modifiers: The modifiers, or None.
        tokens: The tokens of the file.

    Returns:
        The text of each modifier word (annotations are not words).
    """
    if modifiers is None:
        return frozenset()
    return frozenset(tokens[index].text for index in modifiers.words)


def has_annotation(
    modifiers: Modifiers | None, tokens: Sequence[Token], name: str
) -> bool:
    """Say whether a declaration carries an annotation of a name.

    Args:
        modifiers: The modifiers, or None.
        tokens: The tokens of the file.
        name: The name as written, such as "Override" or
            "java.lang.Override".

    Returns:
        True when an annotation's dotted name, as written, is the name.
    """
    if modifiers is None:
        return False
    return any(
        ".".join(tokens[part].text for part in found.name.parts) == name
        for found in modifiers.annotations
    )


def _modifiers(declaration: Node) -> Modifiers | None:
    return getattr(declaration, "modifiers", None)


def _implicitly_public(parent: Node) -> bool:
    return isinstance(parent, (InterfaceDecl, AnnotationTypeDecl))


def _open(declaration: Node, parent: Node, tokens: Sequence[Token]) -> bool:
    words = modifier_words(_modifiers(declaration), tokens)
    if isinstance(parent, CompilationUnit):
        return _PUBLIC in words
    if _implicitly_public(parent):
        return _NO_ACCESS not in words
    return bool(_OPEN & words)


def is_public_api(
    declaration: Node, parents: tuple[Node, ...], tokens: Sequence[Token]
) -> bool:
    """Say whether a declaration is public API.

    Args:
        declaration: A node found by `nodes.walk` from the unit.
        parents: Its parents, from the unit to the direct parent.
        tokens: The tokens of the file.

    Returns:
        True for a type, method, constructor or field that is open and
        held only by open types, from the unit down. False for any
        other node.
    """
    if not isinstance(declaration, _DECLARATIONS) or not parents:
        return False
    chain = (*parents, declaration)
    if not isinstance(chain[0], CompilationUnit):
        return False
    return all(
        isinstance(
            chain[index], TypeDecl if index < len(chain) - 1 else _DECLARATIONS
        )
        and _open(chain[index], chain[index - 1], tokens)
        for index in range(1, len(chain))
    )


def public_api(
    unit: CompilationUnit, tokens: Sequence[Token]
) -> tuple[Node, ...]:
    """List the public API of a file.

    Args:
        unit: The compilation unit.
        tokens: The tokens of the file.

    Returns:
        Each type, method, constructor and field that is public API,
        in document order.
    """
    return tuple(
        found
        for found, parents in walk(unit)
        if is_public_api(found, parents, tokens)
    )
