# python-kind: library
"""The type-form rules (TYPE): typing names, aliases, bare generics."""

__all__ = [
    "BuiltinGenerics",
    "ParameterisedGenerics",
    "RULES",
    "TypeAliasSyntax",
]

import ast
import itertools

from pythoncheck import imports, names, nodes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

TYPING_MODULES = frozenset({"typing", "typing_extensions"})
# Where the generic names of TYPE-009 come from.
DOT = "."
GENERIC_MODULES = TYPING_MODULES | {
    "builtins", "collections", "collections.abc", "contextlib",
}
TYPE_FACTORY_CALLS = frozenset({"TypeVar", "ParamSpec", "TypeVarTuple"})
BUILTIN_TYPES = frozenset(
    {"int", "str", "float", "bool", "bytes", "complex", "object", "list",
     "dict", "set", "frozenset", "tuple", "type"}
)
ALIAS_BASES = standard.BARE_GENERICS | standard.TYPING_NAMES | {
    "Literal", "Annotated", "ClassVar", "Final", "Awaitable", "Coroutine",
    "AsyncIterator", "AsyncIterable", "MutableMapping", "MutableSequence",
}


def _is_reference(
    part: ast.AST, names: frozenset[str], owners: frozenset[str] | None
) -> bool:
    # Does a node refer to one of the names, from one of the owners?
    if isinstance(part, ast.Name):
        return part.id in names
    if isinstance(part, ast.Attribute) and part.attr in names:
        owner = part.value
        return owners is None or (
            isinstance(owner, ast.Name) and owner.id in owners
        )
    return False


def type_references(
    node: ast.AST, names: frozenset[str],
    owners: frozenset[str] | None = None,
) -> list[ast.AST]:
    """List the names of a set that a type expression refers to.

    A name is a plain name, or the last name of a dotted one. When
    `owners` is given, a dotted name counts only if it starts with one
    of them, so `ast.Tuple` is not `typing.Tuple`.

    Args:
        node: The syntax node.
        names: The names to look for.
        owners: The modules that a dotted name may start with, or None
            for any.

    Returns:
        The names of a set that a type expression refers to.
    """
    return [
        part for part in ast.walk(node)
        if _is_reference(part, names, owners)
    ]


def alias_values(tree: ast.Module) -> list[ast.AST]:
    """List the values of the type aliases that a module declares.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The values of the type aliases that a module declares.
    """
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.TypeAlias):
            found.append(node.value)
        elif (isinstance(node, ast.AnnAssign) and node.value is not None
              and nodes.call_name(node.annotation) == "TypeAlias"):
            found.append(node.value)
    return found


class BuiltinGenerics(base.TreeRule):
    """TYPE-004: built-in generics, and `X | None`."""

    rule_id = "PYT-TYPE-004"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each `typing.List`, `Optional` and the like.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each `typing.List`, `Optional` and the like.
        """
        roots = nodes.all_annotations(tree) + alias_values(tree)
        parts = itertools.chain.from_iterable(
            type_references(root, standard.TYPING_NAMES, TYPING_MODULES)
            for root in roots
        )
        return base.Outcome(True, tuple(
            base.at_node(source, part, "a typing name that a built-in "
                         "form replaces")
            for part in parts
        ))


def is_type_expression(value: ast.AST) -> bool:
    """Say whether a value looks like a type, such as `list[int]`.

    Args:
        value: The value.

    Returns:
        True when a value looks like a type, such as `list[int]`.
    """
    if isinstance(value, ast.Subscript):
        return nodes.call_name(value.value) in ALIAS_BASES
    if isinstance(value, ast.BinOp) and isinstance(value.op, ast.BitOr):
        return all(is_type_part(side) for side in (value.left, value.right))
    return False


def is_type_part(value: ast.AST) -> bool:
    """May a value be one side of `X | Y` in a type?.

    A name counts when it is a builtin type or a class name in Pascal
    case, so `READ | WRITE` is a value and `int | None` is a type.

    Args:
        value: The value.

    Returns:
        True when it is, and False when it is not.
    """
    if isinstance(value, ast.Constant):
        return value.value is None
    if isinstance(value, ast.Name):
        return value.id in BUILTIN_TYPES or (
            names.is_pascal(value.id) and not names.is_upper(value.id)
        )
    if isinstance(value, (ast.Attribute, ast.Subscript)):
        return True
    return is_type_expression(value)


class TypeAliasSyntax(base.TreeRule):
    """TYPE-005: an alias uses `type` or `TypeAlias`.

    A generic uses type parameters.
    """

    rule_id = "PYT-TYPE-005"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a bare assignment of a type, and a `TypeVar` call.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A bare assignment of a type, and a `TypeVar` call.
        """
        found = []
        for statement in tree.body:
            if not isinstance(statement, ast.Assign):
                continue
            if nodes.call_name(statement.value) in TYPE_FACTORY_CALLS and (
                isinstance(statement.value, ast.Call)
            ):
                found.append(base.at_node(
                    source, statement, "a type variable made by a call"))
            elif is_type_expression(statement.value):
                found.append(base.at_node(
                    source, statement, "a type alias that is a bare "
                    "assignment"))
        return base.Outcome(True, tuple(found))


def bare_generics(root: ast.AST) -> list[ast.AST]:
    """List the generic names of an annotation with no parameters.

    Args:
        root: The root folder.

    Returns:
        The generic names of an annotation with no parameters.
    """
    subscripted = {
        id(part.value) for part in ast.walk(root)
        if isinstance(part, ast.Subscript)
    }
    return [
        part for part in type_references(root, standard.BARE_GENERICS)
        if id(part) not in subscripted
        and not (isinstance(part, ast.Attribute)
                 and id(part.value) in subscripted)
    ]


def own_names(tree: ast.Module) -> frozenset[str]:
    """List the names that a module takes for classes of its own.

    A class that the module declares, or imports from anywhere but the
    modules of the generic types, may share a name with one of them.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The names that do not stand for a generic type here.
    """
    declared = {
        node.name for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
    }
    imported = {
        name for name, path in imports.aliases(tree).items()
        if DOT in path and path.rpartition(DOT)[0] not in GENERIC_MODULES
    }
    return frozenset(declared | imported)


def is_own_class(
    part: ast.AST, own: frozenset[str], known: dict[str, str]
) -> bool:
    """Say whether a reference is to a class that is not a generic.

    Args:
        part: A name, or a dotted name.
        own: The names that `own_names` lists.
        known: The names that imports bind, from `imports.aliases`.

    Returns:
        True when the name stands for another class.
    """
    if isinstance(part, ast.Name):
        return part.id in own
    head = part
    while isinstance(head, ast.Attribute):
        head = head.value
    if not isinstance(head, ast.Name) or head.id not in known:
        return False
    module = imports.dotted(part, known).rpartition(DOT)[0]
    return module not in GENERIC_MODULES


class ParameterisedGenerics(base.TreeRule):
    """TYPE-009: a generic type has its parameters."""

    rule_id = "PYT-TYPE-009"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each bare generic type in an annotation.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each bare generic type in an annotation.
        """
        parts = itertools.chain.from_iterable(
            bare_generics(root) for root in nodes.all_annotations(tree)
        )
        own = own_names(tree)
        known = imports.aliases(tree)
        return base.Outcome(True, tuple(
            base.at_node(source, part, "a generic type with no parameters")
            for part in parts if not is_own_class(part, own, known)
        ))


RULES = (
    BuiltinGenerics,
    TypeAliasSyntax,
    ParameterisedGenerics,
)
