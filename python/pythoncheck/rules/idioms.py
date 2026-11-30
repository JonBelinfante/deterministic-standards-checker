# python-kind: library
"""The idiom rules (IDIOM): forms that have a plainer way to write."""

__all__ = [
    "AvoidDictKeys",
    "AvoidEmptyConstructors",
    "AvoidFormatting",
    "AvoidLambdaMap",
    "AvoidOsPath",
    "AvoidReadlines",
    "AvoidSliceComparison",
    "AvoidTypeComparison",
    "ChainedComparison",
    "ConstantComparisons",
    "GetWithDefault",
    "IsWithLiterals",
    "NaiveTime",
    "NegatedComparisons",
    "OpenInWith",
    "RULES",
    "RangeLen",
    "StrInFormat",
]

import ast
from typing import override

from pythoncheck import nodes
from pythoncheck.rules import base
from pythoncheck.sources import Source

LOOPS = (ast.For, ast.AsyncFor)
OPENERS = frozenset({
    "open", "socket", "connect", "create_connection",
    "urlopen", "TemporaryFile", "NamedTemporaryFile"})


def _find(
    tree: ast.Module, kinds: tuple[type[ast.AST], ...]
) -> list[ast.AST]:
    # List the nodes of the given kinds, in the order of the tree.
    found = [node for node in ast.walk(tree) if isinstance(node, kinds)]
    return sorted(found, key=lambda node: (node.lineno, node.col_offset))


def _report(items: list[ast.AST], source: Source, detail: str) -> base.Outcome:
    # Make an outcome that has a finding at each node.
    return base.Outcome(True, tuple(
        base.at_node(source, node, detail) for node in items))


def _is_call_of(node: ast.AST, name: str) -> bool:
    # Is a node a call of a plain name?
    return isinstance(node, ast.Call) and nodes.is_name(node.func, name)


def _iterables(tree: ast.Module) -> list[ast.AST]:
    # List what each loop and comprehension runs over.
    found = [node.iter for node in _find(tree, LOOPS)]
    for node in ast.walk(tree):
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp,
                             ast.GeneratorExp)):
            found.extend(item.iter for item in node.generators)
    return found


class RangeLen(base.TreeRule):
    """IDIOM-001: no `for i in range(len(x))`."""

    rule_id = "PYT-IDIOM-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [item for item in _iterables(tree)
             if _is_call_of(item, "range") and len(item.args) == 1
             and _is_call_of(item.args[0], "len")],
            source, "a loop over `range(len(...))`")


def _is_formatting(node: ast.AST) -> bool:
    # Is a node `"..." % value` or `"...".format(...)`?
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        return nodes.is_text_constant(node.left)
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "format"
            and nodes.is_text_constant(node.func.value))


class AvoidFormatting(base.TreeRule):
    """IDIOM-002: no `%` and no `.format()` formatting."""

    rule_id = "PYT-IDIOM-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.BinOp, ast.Call))
             if _is_formatting(node)],
            source, "a string formatted with `%` or `.format()`")


def _imports_os_path(node: ast.AST) -> bool:
    # Is a node an import of `os.path`?
    if isinstance(node, ast.ImportFrom):
        return node.module == "os.path" or (
            node.module == "os"
            and any(item.name == "path" for item in node.names))
    return isinstance(node, ast.Import) and any(
        item.name == "os.path" for item in node.names)


def _is_os_path(node: ast.AST) -> bool:
    # Is a node `os.path`, or an import of `os.path`?
    if isinstance(node, ast.Attribute):
        return node.attr == "path" and nodes.is_name(node.value, "os")
    return _imports_os_path(node)


class AvoidOsPath(base.TreeRule):
    """IDIOM-003: no `os.path` function."""

    rule_id = "PYT-IDIOM-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in ast.walk(tree) if _is_os_path(node)],
            source, "a use of `os.path`")


def _is_singleton(node: ast.AST) -> bool:
    # Is a node `None`, `True` or `False`?
    return isinstance(node, ast.Constant) and (
        node.value is None or isinstance(node.value, bool))


def _is_boolean(node: ast.AST) -> bool:
    # Is a node `True` or `False`?
    return _is_singleton(node) and node.value is not None


def _pair_compares_constant(
    operator: ast.cmpop, left: ast.AST, right: ast.AST
) -> bool:
    # Does one comparison use `== None`, `is True` and the like?
    if isinstance(operator, (ast.Eq, ast.NotEq)):
        return _is_singleton(left) or _is_singleton(right)
    if isinstance(operator, (ast.Is, ast.IsNot)):
        return _is_boolean(left) or _is_boolean(right)
    return False


def _compares_constant(node: ast.Compare) -> bool:
    # Does a comparison use `== None`, `is True` and the like?
    sides = [node.left, *node.comparators]
    return any(
        _pair_compares_constant(operator, left, right)
        for operator, left, right in zip(
            node.ops, sides[:-1], sides[1:], strict=True))


class ConstantComparisons(base.TreeRule):
    """IDIOM-004: no `== None` and the like."""

    rule_id = "PYT-IDIOM-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Compare,))
             if _compares_constant(node)],
            source, "a comparison with `None`, `True` or `False`")


class AvoidTypeComparison(base.TreeRule):
    """IDIOM-005: no `type(x) == T`."""

    rule_id = "PYT-IDIOM-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Compare,))
             if any(isinstance(item, (ast.Eq, ast.NotEq))
                    for item in node.ops)
             and any(_is_call_of(item, "type") and len(item.args) == 1
                     for item in [node.left, *node.comparators])],
            source, "a comparison with `type(...)`")


class AvoidLambdaMap(base.TreeRule):
    """IDIOM-006: no `map` or `filter` with a lambda."""

    rule_id = "PYT-IDIOM-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Call,))
             if (nodes.is_name(node.func, "map")
                 or nodes.is_name(node.func, "filter"))
             and node.args and isinstance(node.args[0], ast.Lambda)],
            source, "a `map` or `filter` with a lambda")


def _is_keys(node: ast.AST) -> bool:
    # Is a node a call of `.keys()`?
    return (isinstance(node, ast.Call) and not node.args
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "keys")


def _tests_keys(node: ast.Compare) -> bool:
    # Is a node `x in table.keys()`?
    return any(isinstance(item, (ast.In, ast.NotIn))
               for item in node.ops) and any(
        _is_keys(item) for item in node.comparators)


class AvoidDictKeys(base.TreeRule):
    """IDIOM-007: no `.keys()` in a test of membership or a loop."""

    rule_id = "PYT-IDIOM-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = [item for item in _iterables(tree) if _is_keys(item)]
        found += [node for node in _find(tree, (ast.Compare,))
                  if _tests_keys(node)]
        found.sort(key=lambda node: (node.lineno, node.col_offset))
        return _report(found, source, "`.keys()` in a loop or a test")


def _same(first: ast.AST, second: ast.AST) -> bool:
    # Are two expressions the same, by their trees?
    return ast.dump(first) == ast.dump(second)


def _membership(test: ast.AST) -> tuple[ast.AST, ast.AST] | None:
    # Give the key and the container of a test such as `key in table`.
    one = isinstance(test, ast.Compare) and len(test.ops) == 1
    if one and isinstance(test.ops[0], ast.In):
        return test.left, test.comparators[0]
    return None


def _subscripts(node: ast.AST, key: ast.AST, table: ast.AST) -> bool:
    # Does a subtree read `table[key]`?
    return any(
        isinstance(part, ast.Subscript) and _same(part.value, table)
        and _same(part.slice, key)
        for part in ast.walk(node)
    )


def _reads_with_default(node: ast.AST) -> bool:
    # Is a node `x if key in table else default`, or an `if` that reads
    # `table[key]` and has an `else`?
    if isinstance(node, ast.IfExp):
        pair = _membership(node.test)
        return pair is not None and _subscripts(node.body, *pair)
    if isinstance(node, ast.If) and node.orelse:
        pair = _membership(node.test)
        return pair is not None and any(
            _subscripts(item, *pair) for item in node.body)
    return False


class GetWithDefault(base.TreeRule):
    """IDIOM-008: `table.get(key, default)`, not `if key in table`."""

    rule_id = "PYT-IDIOM-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.If, ast.IfExp))
             if _reads_with_default(node)],
            source, "a test of a key before reading it with a default")


def _in_with_items(tree: ast.Module) -> set[int]:
    # Collect the identity of every node inside a `with` item.
    found: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                found.update(id(part) for part in ast.walk(item.context_expr))
    return found


class OpenInWith(base.TreeRule):
    """IDIOM-009: a file, socket or connection opens in a `with`."""

    rule_id = "PYT-IDIOM-009"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        guarded = _in_with_items(tree)
        return _report(
            [node for node in _find(tree, (ast.Call,))
             if nodes.call_name(node) in OPENERS
             and id(node) not in guarded],
            source, "something opened outside a `with`")


def _is_naive_now(node: ast.Call) -> bool:
    # Is a call `datetime.utcnow()` or `datetime.now()` with no zone?
    func = node.func
    if not isinstance(func, ast.Attribute):
        return False
    owner = nodes.call_name(func.value)
    if owner != "datetime":
        return False
    if func.attr == "utcnow":
        return True
    return func.attr == "now" and not node.args and all(
        item.arg != "tz" for item in node.keywords)


class NaiveTime(base.TreeRule):
    """IDIOM-010: no `utcnow()`, no `now()` with no zone."""

    rule_id = "PYT-IDIOM-010"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Call,))
             if _is_naive_now(node)],
            source, "a time with no time zone")


def _is_ordering(node: ast.AST) -> bool:
    # Is a node one comparison with `<`, `<=`, `>` or `>=`?
    return (isinstance(node, ast.Compare) and len(node.ops) == 1
            and isinstance(node.ops[0],
                           (ast.Lt, ast.LtE, ast.Gt, ast.GtE)))


def _is_chain(node: ast.BoolOp) -> bool:
    # Is a node `a < b and b < c`?
    if not isinstance(node.op, ast.And) or len(node.values) != 2:
        return False
    first, second = node.values
    return (_is_ordering(first) and _is_ordering(second)
            and _same(first.comparators[0], second.left))


class ChainedComparison(base.TreeRule):
    """IDIOM-011: `a < b < c`, not `a < b and b < c`."""

    rule_id = "PYT-IDIOM-011"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.BoolOp,)) if _is_chain(node)],
            source, "two comparisons that make a chain")


class NegatedComparisons(base.TreeRule):
    """IDIOM-012: `is not` and `not in`, not `not x is`."""

    rule_id = "PYT-IDIOM-012"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.UnaryOp,))
             if isinstance(node.op, ast.Not)
             and isinstance(node.operand, ast.Compare)
             and len(node.operand.ops) == 1
             and isinstance(node.operand.ops[0], (ast.Is, ast.In))],
            source, "a negated `is` or `in`")


def _slice_against_text(node: ast.Compare) -> bool:
    # Is a node a slice compared with a string?
    if not (len(node.ops) == 1
            and isinstance(node.ops[0], (ast.Eq, ast.NotEq))):
        return False
    sides = [node.left, node.comparators[0]]
    return any(isinstance(item, ast.Subscript)
               and isinstance(item.slice, ast.Slice) for item in sides
               ) and any(nodes.is_text_constant(item) for item in sides)


class AvoidSliceComparison(base.TreeRule):
    """IDIOM-013: `startswith`, not a slice compared to a string."""

    rule_id = "PYT-IDIOM-013"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Compare,))
             if _slice_against_text(node)],
            source, "a slice compared with a string")


def _is_literal_value(node: ast.AST) -> bool:
    # Is a node a literal that `is` should not compare with?
    if isinstance(node, ast.UnaryOp):
        node = node.operand
    if isinstance(node, ast.Constant):
        return not isinstance(node.value, (bool, type(None), type(...)))
    return isinstance(node, (ast.Tuple, ast.List, ast.Dict, ast.Set))


def _is_with_literal(node: ast.Compare) -> bool:
    # Does a comparison use `is` with a literal on either side?
    sides = [node.left, *node.comparators]
    return any(
        isinstance(operator, (ast.Is, ast.IsNot))
        and (_is_literal_value(left) or _is_literal_value(right))
        for operator, left, right in zip(
            node.ops, sides[:-1], sides[1:], strict=True))


class IsWithLiterals(base.TreeRule):
    """IDIOM-014: no `is` with a literal (not `None`, not a boolean)."""

    rule_id = "PYT-IDIOM-014"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Compare,))
             if _is_with_literal(node)],
            source, "`is` used with a literal")


class StrInFormat(base.TreeRule):
    """IDIOM-015: no `str()` or `repr()` inside an f-string field."""

    rule_id = "PYT-IDIOM-015"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node.value for node in _find(tree, (ast.FormattedValue,))
             if _is_call_of(node.value, "str")
             or _is_call_of(node.value, "repr")],
            source, "`str()` or `repr()` in an f-string field")


class AvoidEmptyConstructors(base.TreeRule):
    """IDIOM-016: `{}`, `[]` and `()`, not `dict()` and the like."""

    rule_id = "PYT-IDIOM-016"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [node for node in _find(tree, (ast.Call,))
             if not node.args and not node.keywords
             and any(nodes.is_name(node.func, name)
                     for name in ("dict", "list", "tuple"))],
            source, "a constructor called with no argument")


class AvoidReadlines(base.TreeRule):
    """IDIOM-017: no `for line in f.readlines()`."""

    rule_id = "PYT-IDIOM-017"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return _report(
            [item for item in _iterables(tree)
             if isinstance(item, ast.Call)
             and isinstance(item.func, ast.Attribute)
             and item.func.attr == "readlines"],
            source, "a loop over `.readlines()`")


RULES = (
    RangeLen,
    AvoidFormatting,
    AvoidOsPath,
    ConstantComparisons,
    AvoidTypeComparison,
    AvoidLambdaMap,
    AvoidDictKeys,
    GetWithDefault,
    OpenInWith,
    NaiveTime,
    ChainedComparison,
    NegatedComparisons,
    AvoidSliceComparison,
    IsWithLiterals,
    StrInFormat,
    AvoidEmptyConstructors,
    AvoidReadlines,
)
