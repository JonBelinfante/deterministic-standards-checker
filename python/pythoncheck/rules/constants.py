# python-kind: library
"""The constant rules (NUM): numbers and strings that need a name."""

__all__ = ["NamedNumbers", "RULES", "RepeatedStrings"]

import ast
from typing import override

from pythoncheck import literals, names, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
FIELD_BASES = frozenset(
    {"Enum", "IntEnum", "StrEnum", "Flag", "IntFlag", "NamedTuple"})


def _is_number(node: ast.AST) -> bool:
    # Is a node a number, and not a boolean?
    return isinstance(node, ast.Constant) and isinstance(
        node.value, (int, float, complex)) and not isinstance(
        node.value, bool)


def _is_negative(node: ast.AST) -> bool:
    # Is a node a number with a minus sign, such as `-5`?
    return (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub)
            and _is_number(node.operand))


def _numbers(tree: ast.Module) -> list[ast.AST]:
    # List the numbers, a negative one as one node, in file order.
    signed = [node for node in ast.walk(tree) if _is_negative(node)]
    inner = {id(node.operand) for node in signed}
    found = [node for node in ast.walk(tree)
             if _is_number(node) and id(node) not in inner]
    return sorted(found + signed,
                  key=lambda node: (node.lineno, node.col_offset))


def _is_plain(node: ast.AST) -> bool:
    # Is a number one that needs no name: 0, 1, -1 or 2?
    value = -node.operand.value if _is_negative(node) else node.value
    return value in standard.ALLOWED_NUMBERS


def _is_constant_statement(statement: ast.AST) -> bool:
    # Is a statement a module-level assignment to an UPPER_CASE name?
    if isinstance(statement, ast.Assign):
        targets = statement.targets
    elif isinstance(statement, ast.AnnAssign) and statement.value:
        targets = [statement.target]
    else:
        return False
    return all(isinstance(item, ast.Name) and names.is_upper(item.id)
               for item in targets)


def _is_field_class(node: ast.AST) -> bool:
    # Is a node an `Enum` or a `NamedTuple` class?
    return isinstance(node, ast.ClassDef) and any(
        isinstance(item, (ast.Name, ast.Attribute))
        and (getattr(item, "id", None) or item.attr) in FIELD_BASES
        for item in node.bases)


def _field_values(node: ast.ClassDef) -> list[ast.AST]:
    # List the values assigned in the body of a class.
    return [item.value for item in node.body
            if isinstance(item, (ast.Assign, ast.AnnAssign)) and item.value]


def _defaults(node: ast.AST) -> list[ast.AST]:
    # List the default values of the parameters of a function.
    spare = [item for item in node.args.kw_defaults if item is not None]
    return [*node.args.defaults, *spare]


def _bounds(node: ast.Slice) -> list[ast.AST]:
    # List the bounds of a slice that are written.
    return [item for item in (node.lower, node.upper, node.step) if item]


def _roots(tree: ast.Module) -> list[ast.AST]:
    # List the expressions in which a number needs no name.
    roots = [item.value for item in tree.body if _is_constant_statement(item)]
    for node in ast.walk(tree):
        if _is_field_class(node):
            roots.extend(_field_values(node))
        elif isinstance(node, FUNCTIONS):
            roots.extend(_defaults(node))
    return roots


def _exempt(tree: ast.Module) -> set[int]:
    # Collect the identity of every node under an exempt expression.
    found: set[int] = set()
    for root in _roots(tree):
        found.update(id(part) for part in ast.walk(root))
    for node in ast.walk(tree):
        if isinstance(node, ast.Slice):
            found.update(id(item) for item in _bounds(node))
    return found


class NamedNumbers(base.TreeRule):
    """NUM-001: a number other than 0, 1, -1 and 2 has a name."""

    rule_id = "PYT-NUM-001"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        exempt = _exempt(tree)
        return base.report(
            [node for node in _numbers(tree)
             if not _is_plain(node) and id(node) not in exempt],
            source, "a number that has no name")


class RepeatedStrings(base.TreeRule):
    """NUM-002: the same string appears at most twice in a file."""

    rule_id = "PYT-NUM-002"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        limit = standard.THRESHOLDS["repeated string"]
        return base.report(
            [group[limit] for group in literals.repeated(tree)],
            source, "a string written more often than the limit")


RULES = (NamedNumbers, RepeatedStrings)
