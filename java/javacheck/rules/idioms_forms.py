# python-kind: library
"""The idiom rules about a pattern, a text block and a loop: IDIOM-004, 005 and 010.

A pattern instead of an `instanceof` and a cast (004), a text block
instead of a concatenation of lines (005) and an enhanced `for` instead
of an index that only fetches (010). Each rule judges the shape the text gives and nothing near it: where a
form is only almost the shape, the file passes.
"""

__all__ = [
    "Idiom004",
    "Idiom005",
    "Idiom010",
    "RULES",
]

from collections.abc import Iterable
from typing import override

from javacheck import nodes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree


def _text(source: Source, index: int) -> str:
    """The text of one token."""
    return source.parsed.tokens[index].text


def _texts(source: Source, node: tree.Node) -> tuple[str, ...]:
    """The text of each token of a node."""
    return tuple(
        token.text
        for token in source.parsed.tokens[node.first : node.last + 1]
    )


def _name_of(source: Source, node: tree.Node | None) -> str | None:
    """The text of a simple name, or None when the node is not one."""
    if isinstance(node, tree.NameExpression):
        return _text(source, node.name)
    return None


def _descendants(roots: Iterable[tree.Node]) -> Iterable[tree.Node]:
    """Each root and every node below it."""
    for root in roots:
        yield root
        yield from nodes.below(root)

class Idiom004(base.NodeRule):
    """JAV-IDIOM-004: a test and a cast of the same name to the same type."""

    rule_id = "JAV-IDIOM-004"
    node_types = (tree.IfBranch, tree.AndChain)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        found = [
            base.at_node(source, test.operand, _DETAIL_004)
            for test, scopes in self._tests(node)
            if _has_cast(source, test, scopes)
        ]
        return base.report(found)

    @staticmethod
    def _tests(
        node: tree.Node,
    ) -> list[tuple[tree.InstanceOf, tuple[tree.Node, ...]]]:
        """Each plain test with the parts of its true branch."""
        if isinstance(node, tree.IfBranch):
            test = node.condition
            if isinstance(test, tree.InstanceOf):
                return [(test, (node.body,))]
            return []
        return [
            (test, node.operands[position + 1 :])
            for position, test in enumerate(node.operands)
            if isinstance(test, tree.InstanceOf)
        ]


_DETAIL_004 = (
    "an instanceof test with no binding is followed by a cast of the same "
    "name to the same type: bind the value in the pattern"
)


def _has_cast(
    source: Source,
    test: tree.InstanceOf,
    scopes: tuple[tree.Node, ...],
) -> bool:
    """Say whether a plain test is followed by the cast it makes needless."""
    if isinstance(test.test, (tree.TypePattern, tree.RecordPattern)):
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
    source: Source, found: tree.Node, name: str, wanted: tuple[str, ...]
) -> bool:
    """Say whether a node casts the name to the type."""
    if not isinstance(found, tree.Cast) or len(found.types) != 1:
        return False
    if _texts(source, found.types[0]) != wanted:
        return False
    return _name_of(source, found.operand) == name


class Idiom005(base.NodeRule):
    """JAV-IDIOM-005: three or more string literals joined by plus signs."""

    rule_id = "JAV-IDIOM-005"
    node_types = (tree.AdditiveChain,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not self._is_lines(node, source):
            return base.report(())
        detail = (
            "three or more string literals are joined by plus signs, and "
            "two of them end in a newline: write a text block"
        )
        return base.report((base.at_node(source, node.operands[0], detail),))

    @staticmethod
    def _is_lines(node: tree.AdditiveChain, source: Source) -> bool:
        """Say whether a chain is literals only, with two ending a line."""
        if len(node.operands) < 3:
            return False
        if any(_text(source, index) != "+" for index in node.operators):
            return False
        if not all(
            isinstance(item, tree.Literal) and item.kind == "string"
            for item in node.operands
        ):
            return False
        ends = [_ends_line(_text(source, item.first)) for item in node.operands]
        return sum(ends) >= 2


def _ends_line(literal: str) -> bool:
    """Say whether a string literal ends with an escaped newline."""
    body = literal[:-1]
    if not body.endswith("n"):
        return False
    before = body[:-1]
    return (len(before) - len(before.rstrip("\\"))) % 2 == 1

class Idiom010(base.NodeRule):
    """JAV-IDIOM-010: an index that only fetches each element."""

    rule_id = "JAV-IDIOM-010"
    node_types = (tree.ForStatement,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        shape = _counting(source, node)
        if shape is None or not _only_fetches(source, node.body, *shape):
            return base.report(())
        detail = (
            "the loop counts an index that only fetches each element of "
            "one array or list: use an enhanced for"
        )
        return base.report((base.at_node(source, node, detail),))


def _counting(
    source: Source, loop: tree.ForStatement
) -> tuple[str, str, bool] | None:
    """The index, the array or list and True for a list, or None."""
    index = _index_of(source, loop)
    if index is None or len(loop.update) != 1:
        return None
    step = loop.update[0]
    if not isinstance(step, tree.PostfixExpression):
        return None
    if _text(source, step.operator) != "++":
        return None
    if _name_of(source, step.operand) != index:
        return None
    return _bound_of(source, loop.condition, index)


def _index_of(source: Source, loop: tree.ForStatement) -> str | None:
    """The name of the index when the loop starts at 0, or None."""
    item = _declared_int(source, loop)
    if item is None:
        return None
    first = item.initializer
    if item.dimensions or not isinstance(first, tree.Literal):
        return None
    if first.kind != "int" or _text(source, first.first) != "0":
        return None
    return _text(source, item.name)


def _declared_int(
    source: Source, loop: tree.ForStatement
) -> tree.VariableDeclarator | None:
    """The one `int` declared by the init of a loop, or None."""
    if len(loop.init) != 1:
        return None
    start = loop.init[0]
    if not isinstance(start, tree.LocalVariableStatement):
        return None
    if _texts(source, start.type) != ("int",) or len(start.declarators) != 1:
        return None
    return start.declarators[0]


def _bound_of(
    source: Source, condition: tree.Node | None, index: str
) -> tuple[str, str, bool] | None:
    """The array or list that `index < a.length` or `< l.size()` names."""
    right = _limit(source, condition, index)
    if right is None or len(right.links) != 1:
        return None
    name = _name_of(source, right.root)
    kind = _limit_kind(source, right)
    if name is None or kind is None:
        return None
    return index, name, kind == "list"


def _limit(
    source: Source, condition: tree.Node | None, index: str
) -> tree.MemberChain | None:
    """The right side of `index < limit`, when that is the condition."""
    if not isinstance(condition, tree.RelationalChain):
        return None
    if len(condition.operands) != 2:
        return None
    if _text(source, condition.operators[0]) != "<":
        return None
    left, right = condition.operands
    if _name_of(source, left) != index:
        return None
    return right if isinstance(right, tree.MemberChain) else None


def _limit_kind(source: Source, right: tree.MemberChain) -> str | None:
    """Say "array" for `.length` and "list" for `.size()`, else None."""
    link = right.links[0]
    if isinstance(link, tree.FieldLink):
        return "array" if _text(source, link.name) == "length" else None
    if isinstance(link, tree.CallLink) and _is_plain_size(source, link):
        return "list"
    return None


def _is_plain_size(source: Source, link: tree.CallLink) -> bool:
    """Say whether a call is `.size()` with no type arguments."""
    return (
        link.type_arguments is None
        and not link.arguments
        and _text(source, link.name) == "size"
    )


def _only_fetches(
    source: Source,
    body: tree.Node,
    index: str,
    container: str,
    is_list: bool,
) -> bool:
    """Say whether the index and the container are used only to fetch."""
    below = list(nodes.below(body))
    written = _written(source, below)
    fetches = sum(
        1
        for found in below
        if _fetches(source, found, index, container, is_list)
        and id(found) not in written
    )
    used = [_name_of(source, found) for found in below]
    return (
        fetches > 0
        and used.count(index) == fetches
        and used.count(container) == fetches
    )


def _written(source: Source, found: list[tree.Node]) -> set[int]:
    """The identity of each expression that is assigned or stepped."""
    targets: set[int] = set()
    for item in found:
        if isinstance(item, tree.Assignment):
            targets.add(id(item.target))
        elif isinstance(item, tree.PrefixExpression) and _steps(source, item):
            targets.add(id(item.operand))
        elif isinstance(item, tree.PostfixExpression) and _steps(source, item):
            targets.add(id(item.operand))
    return targets


def _steps(source: Source, item: tree.Node) -> bool:
    """Say whether an increment or decrement operator is used."""
    return _text(source, item.operator) in ("++", "--")


def _fetches(
    source: Source,
    found: tree.Node,
    index: str,
    container: str,
    is_list: bool,
) -> bool:
    """Say whether a node is `container[index]` or `container.get(index)`."""
    if not isinstance(found, tree.MemberChain):
        return False
    if _name_of(source, found.root) != container:
        return False
    link = found.links[0]
    if is_list:
        return _is_get(source, link, index)
    return isinstance(link, tree.IndexLink) and (
        _name_of(source, link.index) == index
    )


def _is_get(source: Source, link: tree.Node, index: str) -> bool:
    """Say whether a link is `.get(index)`."""
    return (
        isinstance(link, tree.CallLink)
        and link.type_arguments is None
        and _text(source, link.name) == "get"
        and len(link.arguments) == 1
        and _name_of(source, link.arguments[0]) == index
    )


RULES: tuple[type[base.Rule], ...] = (
    Idiom004,
    Idiom005,
    Idiom010,
)
