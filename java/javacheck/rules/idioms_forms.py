# python-kind: library
"""The idiom rules for a pattern, a text block and a loop.

A pattern instead of an `instanceof` and a cast (004), a text block
instead of a concatenation of lines (005) and an enhanced `for` instead
of an index that only fetches (010). Each rule judges the shape the text
gives and nothing near it: where a form is only almost the shape, the
file passes.
"""

__all__ = ["Idiom004", "Idiom005", "Idiom010", "RULES"]

from collections.abc import Iterable
from typing import override

from javacheck import nodes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_exprs, tree_stmts, tree_types

_MOST_OPERANDS = 3


def _text(source: Source, index: int) -> str:
    # The text of one token.
    return source.parsed.tokens[index].text


def _texts(source: Source, node: tree_base.Node) -> tuple[str, ...]:
    # The text of each token of a node.
    return tuple(
        token.text
        for token in source.parsed.tokens[node.first : node.last + 1]
    )


def _name_of(source: Source, node: tree_base.Node | None) -> str | None:
    # The text of a simple name, or None when the node is not one.
    if isinstance(node, tree_exprs.NameExpression):
        return _text(source, node.name)
    return None


def _descendants(roots: Iterable[tree_base.Node]) -> Iterable[tree_base.Node]:
    # Each root and every node below it.
    for root in roots:
        yield root
        yield from nodes.below(root)


def _tests(
    node: tree_base.Node,
) -> list[tuple[tree_exprs.InstanceOf, tuple[tree_base.Node, ...]]]:
    # Each plain test with the parts of its true branch.
    if isinstance(node, tree_stmts.IfBranch):
        test = node.condition
        if isinstance(test, tree_exprs.InstanceOf):
            return [(test, (node.body,))]
        return []
    return [
        (test, node.operands[position + 1 :])
        for position, test in enumerate(node.operands)
        if isinstance(test, tree_exprs.InstanceOf)
    ]


class Idiom004(base.NodeRule):
    """JAV-IDIOM-004: a test and a cast of one name to one type."""

    rule_id = "JAV-IDIOM-004"
    node_types = (tree_stmts.IfBranch, tree_exprs.AndChain)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        found = [
            base.at_node(source, test.operand, _DETAIL_004)
            for test, scopes in _tests(node)
            if _has_cast(source, test, scopes)
        ]
        return base.report(found)


_DETAIL_004 = (
    "an instanceof test with no binding is followed by a cast of the same "
    "name to the same type: bind the value in the pattern"
)


def _has_cast(
    source: Source,
    test: tree_exprs.InstanceOf,
    scopes: tuple[tree_base.Node, ...],
) -> bool:
    # Say whether a plain test is followed by the cast it makes
    # needless.
    if isinstance(
        test.test, (tree_types.TypePattern, tree_types.RecordPattern)
    ):
        return False
    name = _name_of(source, test.operand)
    if name is None:
        return False
    wanted = _texts(source, test.test)
    return any(
        _is_cast_of(source, found, name, wanted)
        for found in _descendants(scopes)
    )


def _is_cast_of(
    source: Source, found: tree_base.Node, name: str, wanted: tuple[str, ...]
) -> bool:
    # Say whether a node casts the name to the type.
    if not isinstance(found, tree_exprs.Cast) or len(found.types) != 1:
        return False
    if _texts(source, found.types[0]) != wanted:
        return False
    return _name_of(source, found.operand) == name


def _is_lines(node: tree_exprs.AdditiveChain, source: Source) -> bool:
    # Say whether a chain is literals only, with two ending a line.
    if len(node.operands) < _MOST_OPERANDS:
        return False
    if any(_text(source, index) != "+" for index in node.operators):
        return False
    if not all(
        isinstance(item, tree_exprs.Literal) and item.kind == "string"
        for item in node.operands
    ):
        return False
    ends = [_ends_line(_text(source, item.first)) for item in node.operands]
    return sum(ends) >= 2


class Idiom005(base.NodeRule):
    """JAV-IDIOM-005: three or more string literals joined by `+`."""

    rule_id = "JAV-IDIOM-005"
    node_types = (tree_exprs.AdditiveChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not _is_lines(node, source):
            return base.report(())
        detail = (
            "three or more string literals are joined by plus signs, and "
            "two of them end in a newline: write a text block"
        )
        return base.report((base.at_node(source, node.operands[0], detail),))


def _ends_line(literal: str) -> bool:
    # Say whether a string literal ends with an escaped newline.
    body = literal[:-1]
    if not body.endswith("n"):
        return False
    before = body[:-1]
    return (len(before) - len(before.rstrip("\\"))) % 2 == 1


class Idiom010(base.NodeRule):
    """JAV-IDIOM-010: an index that only fetches each element."""

    rule_id = "JAV-IDIOM-010"
    node_types = (tree_stmts.ForStatement,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        shape = _counting(source, node)
        if shape is None or not _only_fetches(
            source, node.body, shape[0], shape[1], is_list=shape[2]
        ):
            return base.report(())
        detail = (
            "the loop counts an index that only fetches each element of "
            "one array or list: use an enhanced for"
        )
        return base.report((base.at_node(source, node, detail),))


def _counting(
    source: Source, loop: tree_stmts.ForStatement
) -> tuple[str, str, bool] | None:
    # The index, the array or list and True for a list, or None.
    index = _index_of(source, loop)
    if index is None or len(loop.update) != 1:
        return None
    step = loop.update[0]
    if (
        not isinstance(step, tree_exprs.PostfixExpression)
        or _text(source, step.operator) != "++"
        or _name_of(source, step.operand) != index
    ):
        return None
    return _bound_of(source, loop.condition, index)


def _index_of(source: Source, loop: tree_stmts.ForStatement) -> str | None:
    # The name of the index when the loop starts at 0, or None.
    item = _declared_int(source, loop)
    if item is None:
        return None
    first = item.initializer
    if item.dimensions or not isinstance(first, tree_exprs.Literal):
        return None
    if first.kind != "int" or _text(source, first.first) != "0":
        return None
    return _text(source, item.name)


def _declared_int(
    source: Source, loop: tree_stmts.ForStatement
) -> tree_types.VariableDeclarator | None:
    # The one `int` declared by the init of a loop, or None.
    if len(loop.init) != 1:
        return None
    start = loop.init[0]
    if not isinstance(start, tree_stmts.LocalVariableStatement):
        return None
    if _texts(source, start.type) != ("int",) or len(start.declarators) != 1:
        return None
    return start.declarators[0]


def _bound_of(
    source: Source, condition: tree_base.Node | None, index: str
) -> tuple[str, str, bool] | None:
    # The array or list that `index < a.length` or `< l.size()` names.
    right = _limit(source, condition, index)
    if right is None or len(right.links) != 1:
        return None
    name = _name_of(source, right.root)
    kind = _limit_kind(source, right)
    if name is None or kind is None:
        return None
    return index, name, kind == "list"


def _limit(
    source: Source, condition: tree_base.Node | None, index: str
) -> tree_exprs.MemberChain | None:
    # The right side of `index < limit`, when that is the condition.
    if (
        not isinstance(condition, tree_exprs.RelationalChain)
        or len(condition.operands) != 2
        or _text(source, condition.operators[0]) != "<"
    ):
        return None
    left, right = condition.operands
    if _name_of(source, left) != index:
        return None
    return right if isinstance(right, tree_exprs.MemberChain) else None


def _limit_kind(source: Source, right: tree_exprs.MemberChain) -> str | None:
    # Say "array" for `.length` and "list" for `.size()`, else None.
    link = right.links[0]
    if isinstance(link, tree_exprs.FieldLink):
        return "array" if _text(source, link.name) == "length" else None
    if isinstance(link, tree_exprs.CallLink) and _is_plain_size(source, link):
        return "list"
    return None


def _is_plain_size(source: Source, link: tree_exprs.CallLink) -> bool:
    # Say whether a call is `.size()` with no type arguments.
    return (
        link.type_arguments is None
        and not link.arguments
        and _text(source, link.name) == "size"
    )


def _only_fetches(
    source: Source,
    body: tree_base.Node,
    index: str,
    container: str,
    *,
    is_list: bool,
) -> bool:
    # Say whether the index and the container are used only to fetch.
    below = list(nodes.below(body))
    written = _written(source, below)
    fetches = sum(
        1
        for found in below
        if _fetches(source, found, index, container, is_list=is_list)
        and id(found) not in written
    )
    used = [_name_of(source, found) for found in below]
    return (
        fetches > 0
        and used.count(index) == fetches
        and used.count(container) == fetches
    )


def _written(source: Source, found: list[tree_base.Node]) -> set[int]:
    # The identity of each expression that is assigned or stepped.
    targets: set[int] = set()
    for item in found:
        if isinstance(item, tree_exprs.Assignment):
            targets.add(id(item.target))
        elif isinstance(item, tree_exprs.PrefixExpression) and _steps(
            source, item
        ):
            targets.add(id(item.operand))
        elif isinstance(item, tree_exprs.PostfixExpression) and _steps(
            source, item
        ):
            targets.add(id(item.operand))
    return targets


def _steps(source: Source, item: tree_base.Node) -> bool:
    # Say whether an increment or decrement operator is used.
    return _text(source, item.operator) in ("++", "--")


def _fetches(
    source: Source,
    found: tree_base.Node,
    index: str,
    container: str,
    *,
    is_list: bool,
) -> bool:
    # Say whether a node is `container[index]` or
    # `container.get(index)`.
    if not isinstance(found, tree_exprs.MemberChain):
        return False
    if _name_of(source, found.root) != container:
        return False
    link = found.links[0]
    if is_list:
        return _is_get(source, link, index)
    return isinstance(link, tree_exprs.IndexLink) and (
        _name_of(source, link.index) == index
    )


def _is_get(source: Source, link: tree_base.Node, index: str) -> bool:
    # Say whether a link is `.get(index)`.
    return (
        isinstance(link, tree_exprs.CallLink)
        and link.type_arguments is None
        and _text(source, link.name) == "get"
        and len(link.arguments) == 1
        and _name_of(source, link.arguments[0]) == index
    )


RULES: tuple[type[base.Rule], ...] = (Idiom004, Idiom005, Idiom010)
