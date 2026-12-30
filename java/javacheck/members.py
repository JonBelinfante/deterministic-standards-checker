# python-kind: library
"""What a type holds: methods, runs, fields, accessors, constants.

Only the direct members of a type are read, never those of a type
nested in it, of an anonymous class or of an enum constant's body. It
judges nothing: a rule decides what is too many or too far apart.
"""

__all__ = [
    "accessors",
    "declared_fields",
    "enum_constants",
    "instance_fields",
    "is_bean_accessor",
    "methods",
    "methods_by_name",
    "overload_runs",
    "record_components",
]

from collections.abc import Sequence

from javacheck.publicity import modifier_words
from javacheck.syntax import ascii as ascii_sets
from javacheck.syntax.tokens import Token
from javacheck.syntax.tree_decls import (
    AnnotationTypeDecl,
    EnumConstant,
    EnumDecl,
    FieldDecl,
    InterfaceDecl,
    MethodDecl,
    RecordDecl,
    TypeDecl,
)
from javacheck.syntax.tree_types import Parameter, VariableDeclarator

_BEAN_PREFIXES = ("get", "is", "set")


def methods(decl: TypeDecl) -> tuple[MethodDecl, ...]:
    """Give the methods a type declares, in order.

    Args:
        decl: A type declaration.

    Returns:
        Its direct methods. Constructors are not methods.
    """
    return tuple(
        member for member in decl.members if isinstance(member, MethodDecl)
    )


def methods_by_name(
    decl: TypeDecl, tokens: Sequence[Token]
) -> dict[str, tuple[MethodDecl, ...]]:
    """Group the methods of a type by name.

    Args:
        decl: A type declaration.
        tokens: The tokens of the file.

    Returns:
        Each name, in the order of its first method, with all methods of
        that name in order. The number of keys is the number of
        distinct method names.
    """
    found: dict[str, tuple[MethodDecl, ...]] = {}
    for method in methods(decl):
        name = tokens[method.name].text
        found[name] = (*found.get(name, ()), method)
    return found


def overload_runs(
    decl: TypeDecl, tokens: Sequence[Token]
) -> dict[str, tuple[tuple[MethodDecl, ...], ...]]:
    """Split the methods of each name into runs of neighbours.

    A run is methods of one name with no other member between them. A
    name with one run has its overloads together.

    Args:
        decl: A type declaration.
        tokens: The tokens of the file.

    Returns:
        Each name, in the order of its first method, with its runs in
        order.
    """
    runs: dict[str, list[list[MethodDecl]]] = {}
    previous: str | None = None
    for member in decl.members:
        if not isinstance(member, MethodDecl):
            previous = None
            continue
        name = tokens[member.name].text
        groups = runs.setdefault(name, [])
        if previous == name:
            groups[-1].append(member)
        else:
            groups.append([member])
        previous = name
    return {
        name: tuple(tuple(run) for run in groups)
        for name, groups in runs.items()
    }


def _with_declarators(
    member: FieldDecl,
) -> tuple[tuple[FieldDecl, VariableDeclarator], ...]:
    return tuple((member, declarator) for declarator in member.declarators)


def declared_fields(
    decl: TypeDecl,
) -> tuple[tuple[FieldDecl, VariableDeclarator], ...]:
    """Give each field a type declares, one entry per name.

    Args:
        decl: A type declaration.

    Returns:
        A pair of the declaration and the declarator for each name,
        in order. `int a, b;` gives two pairs.
    """
    pairs: tuple[tuple[FieldDecl, VariableDeclarator], ...] = ()
    for member in decl.members:
        if isinstance(member, FieldDecl):
            pairs += _with_declarators(member)
    return pairs


def instance_fields(
    decl: TypeDecl, tokens: Sequence[Token]
) -> tuple[tuple[FieldDecl, VariableDeclarator], ...]:
    """Give the instance fields of a type.

    Args:
        decl: A type declaration.
        tokens: The tokens of the file.

    Returns:
        The pairs of `declared_fields` whose declaration is not
        `static`. A field of an interface or annotation type is a
        constant, so it is never an instance field.
    """
    if isinstance(decl, (InterfaceDecl, AnnotationTypeDecl)):
        return ()
    return tuple(
        pair
        for pair in declared_fields(decl)
        if "static" not in modifier_words(pair[0].modifiers, tokens)
    )


def enum_constants(decl: TypeDecl) -> tuple[EnumConstant, ...]:
    """Give the constants of an enum.

    Args:
        decl: A type declaration.

    Returns:
        The constants of an enum, and none for any other type.
    """
    return decl.constants if isinstance(decl, EnumDecl) else ()


def record_components(decl: TypeDecl) -> tuple[Parameter, ...]:
    """Give the components of a record.

    Args:
        decl: A type declaration.

    Returns:
        The components of a record, and none for any other type.
    """
    return decl.components if isinstance(decl, RecordDecl) else ()


def accessors(
    decl: TypeDecl, tokens: Sequence[Token]
) -> tuple[MethodDecl, ...]:
    """Give the methods that are named like a field or a component.

    Args:
        decl: A type declaration.
        tokens: The tokens of the file.

    Returns:
        The methods with no parameters whose name is the name of a
        field or a record component of the type, in order. Nothing says
        that the method returns it.
    """
    held = {
        tokens[declarator.name].text for _, declarator in declared_fields(decl)
    }
    held |= {tokens[part.name].text for part in record_components(decl)}
    return tuple(
        method
        for method in methods(decl)
        if not method.parameters and tokens[method.name].text in held
    )


def is_bean_accessor(method: MethodDecl, tokens: Sequence[Token]) -> bool:
    """Say whether a method is an accessor in the sense of CLS-001.

    Args:
        method: A method.
        tokens: The tokens of the file.

    Returns:
        True when its name is `get`, `is` or `set` followed by an ASCII
        capital or digit and more, and its body is one statement. A
        method with no body is not.
    """
    name = tokens[method.name].text
    if method.body is None or len(method.body.statements) != 1:
        return False
    for prefix in _BEAN_PREFIXES:
        rest = name[len(prefix) :]
        if name.startswith(prefix) and rest:
            return rest[0] in ascii_sets.UPPER or rest[0] in ascii_sets.DIGITS
    return False
