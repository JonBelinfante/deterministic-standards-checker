# python-kind: library
"""The rules of null: no `return null;`, and the null tests that have a call.

OPT-001 and OPT-002 judge each `return null;` by the method it belongs
to: the nearest method around it, so a `return` in a lambda is not
counted and a `return` in an anonymous or local class is judged by the
method of that class (Java decision Q175). A collection name must be a
JDK name (`javacheck.jdk`). OPT-003 to OPT-005 judge expressions and
read the token text of the operands, not the values in them. A finding
is at the first token of the statement or of the expression.
"""

__all__ = [
    "Opt001",
    "Opt002",
    "Opt003",
    "Opt004",
    "Opt005",
    "RULES",
]

from collections.abc import Iterator
from typing import override

from javacheck import jdk, nodes, standard
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree

_UTIL = "java.util"
_LISTED = dict.fromkeys(standard.COLLECTION_TYPES + ("Optional",), _UTIL)
_MAP = {"Map": _UTIL}
_EXEMPT = ("Override", "Nullable")
_NOT_METHOD = (tree.Lambda, *base.MEMBER_TYPES)
_FIELD_ROOTS = (tree.NameExpression, tree.ThisExpression)
_Seen = tuple[Source, jdk.JdkNames, list[str]]


class _Lookup:
    """Remember the JDK names of the file a rule judged last."""

    _seen: _Seen | None = None

    def _names(self, source: Source) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not source:
            unit = source.parsed.unit
            texts = [token.text for token in source.parsed.tokens]
            assert unit is not None
            seen = (source, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    def _is_jdk(
        self, declared: tree.Node | None, wanted: dict[str, str], source: Source
    ) -> bool:
        """Say whether a type names a JDK type of the wanted names."""
        if not isinstance(declared, tree.ClassType):
            return False
        names, texts = self._names(source)
        parts = [texts[segment.name] for segment in declared.segments]
        package = wanted.get(parts[-1])
        if package is None:
            return False
        if len(parts) > 1:
            return jdk.is_qualified_jdk_name(parts, package)
        return names.is_jdk_name(parts[0], package)


def _enclosing_method(
    parents: tuple[tree.Node, ...],
) -> tree.MethodDecl | None:
    """The method a statement belongs to, or None inside a lambda."""
    for item in reversed(parents):
        if isinstance(item, _NOT_METHOD):
            return item if isinstance(item, tree.MethodDecl) else None
    return None


def _returns_null(node: tree.Node) -> bool:
    """Say whether a statement is `return null;`, with no brackets round it."""
    if not isinstance(node, tree.ReturnStatement):
        return False
    value = node.value
    return (
        isinstance(value, tree.Literal)
        and value.kind == "null"
        and value.first == node.first + 1
    )


def _is_exempt(method: tree.MethodDecl, texts: list[str]) -> bool:
    """Say whether an annotation of the method is `Override` or `Nullable`."""
    if method.modifiers is None:
        return False
    return any(
        texts[found.name.parts[-1]] in _EXEMPT
        for found in method.modifiers.annotations
    )


class _NullReturn(_Lookup, base.NodeRule):
    """The shared walk of OPT-001 and OPT-002."""

    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree.ReturnStatement,)
    detail = ""
    wants_listed = True

    def _judge(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        method = _enclosing_method(parents)
        if method is None or not _returns_null(node):
            return base.report(())
        _, texts = self._names(source)
        if _is_exempt(method, texts) or not self._is_judged(method, source):
            return base.report(())
        return base.report((base.at_node(source, node, self.detail),))

    def _is_judged(self, method: tree.MethodDecl, source: Source) -> bool:
        listed = not method.dimensions and self._is_jdk(
            method.return_type, _LISTED, source
        )
        if self.wants_listed:
            return listed
        if listed:
            return False
        primitive = isinstance(method.return_type, tree.PrimitiveType)
        return bool(method.dimensions) or not primitive


class Opt001(_NullReturn):
    """JAV-OPT-001: return an empty collection or Optional, not null."""

    rule_id = "JAV-OPT-001"
    detail = "a method that returns a collection or Optional returns null"

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return self._judge(node, parents, source)


class Opt002(_NullReturn):
    """JAV-OPT-002: return Optional or throw, not null."""

    rule_id = "JAV-OPT-002"
    detail = "a method that returns a reference type returns null"
    wants_listed = False

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return self._judge(node, parents, source)


def _texts(source: Source) -> list[str]:
    return [token.text for token in source.parsed.tokens]


def _spelling(node: tree.Node, texts: list[str]) -> list[str]:
    return texts[node.first : node.last + 1]


def _is_null(node: tree.Node) -> bool:
    return isinstance(node, tree.Literal) and node.kind == "null"


def _is_name_or_field(node: tree.Node) -> bool:
    if isinstance(node, tree.NameExpression):
        return True
    return (
        isinstance(node, tree.MemberChain)
        and isinstance(node.root, _FIELD_ROOTS)
        and all(isinstance(link, tree.FieldLink) for link in node.links)
    )


def _null_test(
    node: tree.Node, operator: str, texts: list[str]
) -> tree.Node | None:
    """The tested expression of `x <operator> null`, else None."""
    if not isinstance(node, tree.EqualityChain) or len(node.operands) != 2:
        return None
    left, right = node.operands
    if texts[node.operators[0]] != operator or not _is_null(right):
        return None
    return None if _is_null(left) else left


def _repeated_test(node: tree.Conditional, texts: list[str]) -> bool:
    """Say whether a conditional is `x != null ? x : d` or `x == null ? d : x`."""
    if texts[node.condition.last + 1] != "?":
        return False
    for operator, kept in (("!=", node.when_true), ("==", node.when_false)):
        found = _null_test(node.condition, operator, texts)
        if found is not None:
            return _is_name_or_field(found) and _spelling(
                found, texts
            ) == _spelling(kept, texts)
    return False


class _TokenTexts:
    """Remember the token texts of the file a rule judged last."""

    _text_seen: tuple[Source, list[str]] | None = None

    def _texts_of(self, source: Source) -> list[str]:
        """Give the token texts of a file, read once for it.

        Args:
            source: The file being judged.

        Returns:
            The text of each token, in order.
        """
        seen = self._text_seen
        if seen is None or seen[0] is not source:
            seen = (source, _texts(source))
            self._text_seen = seen
        return seen[1]


class Opt003(_TokenTexts, base.NodeRule):
    """JAV-OPT-003: use Objects.requireNonNullElse for a null default."""

    rule_id = "JAV-OPT-003"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree.Conditional,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        assert isinstance(node, tree.Conditional)
        if not _repeated_test(node, self._texts_of(source)):
            return base.report(())
        detail = "a conditional expression repeats a name and its null test"
        return base.report((base.at_node(source, node, detail),))


def _is_built_from(later: list[str], earlier: list[str]) -> bool:
    """Say whether a path starts with another path and goes on from a dot."""
    size = len(earlier)
    return len(later) > size and later[:size] == earlier and later[size] == "."


def _has_built_test(run: list[list[str]]) -> bool:
    return any(
        _is_built_from(later, earlier)
        for index, later in enumerate(run)
        for earlier in run[:index]
    )


def _is_bare(chain: tree.AndChain, index: int, texts: list[str]) -> bool:
    """Say whether an operand of a chain has no brackets of its own."""
    operand = chain.operands[index]
    before = index == 0 or texts[operand.first - 1] == "&&"
    after = index == len(chain.operands) - 1 or texts[operand.last + 1] == "&&"
    return before and after


def _runs(
    chain: tree.AndChain, texts: list[str]
) -> Iterator[tuple[tree.Node, list[list[str]]]]:
    """The `!= null` tests of a chain as one run, with its first test.

    Other operands between the tests do not cut the run (Java decision
    Q175).
    """
    tests = [
        (operand, _null_test(operand, "!=", texts))
        for index, operand in enumerate(chain.operands)
        if _is_bare(chain, index, texts)
    ]
    run = [
        (operand, _spelling(tested, texts))
        for operand, tested in tests
        if tested is not None
    ]
    if run:
        yield run[0][0], [spelling for _, spelling in run]


class Opt004(_TokenTexts, base.NodeRule):
    """JAV-OPT-004: write a chain of null tests as an Optional chain."""

    rule_id = "JAV-OPT-004"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree.AndChain,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        assert isinstance(node, tree.AndChain)
        detail = "a chain of null tests repeats the path in each test"
        return base.report(
            base.at_node(source, first, detail)
            for first, run in _runs(node, self._texts_of(source))
            if _has_built_test(run)
        )


def _declared(unit: tree.Node) -> Iterator[tuple[tree.Node | None, int]]:
    """Each declared variable as its type and the token of its name."""
    for found in nodes.below(unit):
        yield from _variables(found)


def _variables(found: tree.Node) -> Iterator[tuple[tree.Node | None, int]]:
    """The type and name token of each variable a node declares."""
    if isinstance(found, (tree.FieldDecl, tree.LocalVariableStatement)):
        for item in found.declarators:
            if not item.dimensions:
                yield found.type, item.name
    else:
        single = _single(found)
        if single is not None:
            yield single


def _single(found: tree.Node) -> tuple[tree.Node | None, int] | None:
    """The type and name token of a parameter, loop variable or resource."""
    if isinstance(found, tree.Parameter) and not found.dimensions:
        return found.type, found.name
    if isinstance(found, tree.ForEachStatement):
        return found.type, found.name
    if isinstance(found, tree.Resource) and found.name is not None:
        return found.type, found.name
    return None


def _receiver(node: tree.MemberChain, texts: list[str]) -> str | None:
    """The name of the variable a `get` is called on, or None."""
    *front, last = node.links
    if not isinstance(last, tree.CallLink) or texts[last.name] != "get":
        return None
    if isinstance(node.root, tree.NameExpression) and not front:
        return texts[node.root.name]
    if isinstance(node.root, tree.ThisExpression) and len(front) == 1:
        field = front[0]
        return texts[field.name] if isinstance(field, tree.FieldLink) else None
    return None


def _map_call(node: tree.Node, names: frozenset[str], texts: list[str]) -> bool:
    """Say whether an expression is `map.get(k)` or `this.map.get(k)`."""
    if not isinstance(node, tree.MemberChain):
        return False
    return _receiver(node, texts) in names


class Opt005(_Lookup, _TokenTexts, base.NodeRule):
    """JAV-OPT-005: use containsKey, not a get that is compared with null."""

    rule_id = "JAV-OPT-005"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree.EqualityChain,)
    _maps: tuple[Source, frozenset[str]] | None = None

    def _map_names(self, source: Source) -> frozenset[str]:
        """The names declared in the file with the type `Map` of the JDK."""
        if self._maps is None or self._maps[0] is not source:
            unit = source.parsed.unit
            assert unit is not None
            texts = _texts(source)
            names = frozenset(
                texts[name]
                for declared, name in _declared(unit)
                if self._is_jdk(declared, _MAP, source)
            )
            self._maps = (source, names)
        return self._maps[1]

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        assert isinstance(node, tree.EqualityChain)
        names, texts = self._map_names(source), self._texts_of(source)
        detail = "a get on a map is compared with null in the same expression"
        pairs = zip(node.operands, node.operands[1:], strict=False)
        return base.report(
            base.at_node(source, left, detail)
            for left, right in pairs
            if _is_null(right) and _map_call(left, names, texts)
            or _is_null(left) and _map_call(right, names, texts)
        )


RULES: tuple[type[base.Rule], ...] = (
    Opt001,
    Opt002,
    Opt003,
    Opt004,
    Opt005,
)
