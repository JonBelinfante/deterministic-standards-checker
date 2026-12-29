# python-kind: library
"""The rule of a closeable that a `finally` closes: ERR-006.

The closeable names are the pinned list of `javacheck.standard`: a JDK
name from `java.io` that ends in one of its suffixes, and `Scanner`,
`Socket` and `ServerSocket`. A name counts only when it is a JDK name
(Definitions), which `javacheck.jdk` decides. A member is read without
going into a type declared in it or into an anonymous class, but a
lambda belongs to the member that holds it (Java decision Q174). A
finding is at the name token of the variable.
"""

__all__ = ["Err006", "RULES"]

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import cast, override

from javacheck import jdk, standard
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree

_SECOND_LAST = -2

_CLOSE = "close"
_IO = "java.io"
_PACKAGE_OF_CLOSEABLE = {
    "Scanner": "java.util",
    "Socket": "java.net",
    "ServerSocket": "java.net",
}

type _Names = Callable[[str], str | None]


def _closeable_package(name: str) -> str | None:
    if name.endswith(standard.CLOSEABLE_SUFFIXES):
        return _IO
    return _PACKAGE_OF_CLOSEABLE.get(name)


def _text(source: Source, index: int) -> str:
    return source.parsed.tokens[index].text


def _children(parent: tree.Node) -> tuple[tree.Node, ...]:
    # The nodes below a node, without the body of an anonymous class.
    found = tree.child_nodes(parent)
    if isinstance(parent, tree.ClassCreation) and parent.body:
        skipped = {id(member) for member in parent.body}
        return tuple(item for item in found if id(item) not in skipped)
    return found


def _own_below(
    root: tree.Node, stop: tuple[type[tree.Node], ...] = ()
) -> Iterator[tuple[tree.Node, tuple[tree.Node, ...]]]:
    # Walk below a node, never into a type, an anonymous body or a stop.
    #
    # Yields:
    #     Each node in document order and its parents from the root.
    barrier = (tree.TypeDecl,) + stop
    path = [root]
    pending = [iter(_children(root))]
    while pending:
        for child in pending[-1]:
            yield child, tuple(path)
            path.append(child)
            below = () if isinstance(child, barrier) else _children(child)
            pending.append(iter(below))
            break
        else:
            pending.pop()
            path.pop()


def _is_named_call(call: tree.Node, name: str, source: Source) -> bool:
    # Say whether a call, or a call link, is a call of a name, no
    # arguments.
    return (
        isinstance(call, (tree.UnqualifiedCall, tree.CallLink))
        and _text(source, call.name) == name
        and not call.arguments
    )


class _LookupMixin:
    """Remember the JDK names of the file a rule judged last."""

    _seen: tuple[Source, jdk.JdkNames, list[str]] | None = None

    def _facts(self, source: Source) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not source:
            unit = source.parsed.unit
            texts = [token.text for token in source.parsed.tokens]
            unit = cast(tree.CompilationUnit, unit)
            seen = (source, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    def _named(
        self, declared: tree.Node, wanted: _Names, source: Source
    ) -> bool:
        # Say whether a type is a JDK type that `wanted` gives a
        # package.
        if not isinstance(declared, tree.ClassType):
            return False
        names, texts = self._facts(source)
        parts = [texts[segment.name] for segment in declared.segments]
        package = wanted(parts[-1])
        if package is None:
            return False
        if len(parts) > 1:
            return jdk.is_qualified_jdk_name(parts, package)
        return names.is_jdk_name(parts[0], package)


@dataclass(frozen=True)
class _Variable:
    """A name that a member declares, and where it can be used.

    Attributes:
        name: The name.
        start: The first token index where the name is in scope.
        end: The last token index where it is in scope.
        token: The token index of the name where it is declared.
        local: True for a local variable, False for a parameter, a
            `catch` or loop variable or a resource.
    """

    name: str
    start: int
    end: int
    token: int
    local: bool


def _declared(
    node: tree.Node, parents: tuple[tree.Node, ...], source: Source
) -> list[_Variable]:
    # The names a node declares, with their scope.
    owner = parents[-1] if parents else node
    if isinstance(node, tree.LocalVariableStatement):
        scope = (
            parents[_SECOND_LAST]
            if isinstance(owner, tree.SwitchCase)
            else owner
        )
        return [
            _variable(source, one.name, scope, one.first, local=True)
            for one in node.declarators
        ]
    token = _other_name(node)
    if token is None:
        return []
    # A catch or loop variable is in scope in its own statement; a
    # parameter and a resource, in what holds them.
    own = isinstance(node, (tree.CatchClause, tree.ForEachStatement))
    scope = node if own else owner
    return [_variable(source, token, scope, scope.first, local=False)]


def _other_name(node: tree.Node) -> int | None:
    # The name token of a parameter, a catch, a loop or a resource.
    if isinstance(node, (tree.Parameter, tree.CatchClause)):
        return node.name
    if isinstance(node, (tree.ForEachStatement, tree.Resource)):
        return node.name
    return None


def _variable(
    source: Source, token: int, scope: tree.Node, start: int, *, local: bool
) -> _Variable:
    return _Variable(_text(source, token), start, scope.last, token, local)


def _resolve(
    variables: list[_Variable], name: str, position: int
) -> _Variable | None:
    # The variable of a name that is in scope at a token index.
    found = [
        one
        for one in variables
        if one.name == name and one.start <= position <= one.end
    ]
    return max(found, key=lambda one: one.start, default=None)


def _in_finally(parents: tuple[tree.Node, ...]) -> bool:
    return any(
        isinstance(one, tree.TryStatement) and one.finally_block is after
        for one, after in zip(parents, parents[1:], strict=False)
    )


def _closed_name(node: tree.Node, source: Source) -> int | None:
    # The token of the name of `name.close()`, or None.
    if not isinstance(node, tree.MemberChain) or len(node.links) != 1:
        return None
    if not _is_named_call(node.links[0], _CLOSE, source):
        return None
    if isinstance(node.root, tree.NameExpression):
        return node.root.name
    return None


@dataclass
class _Scan:
    """What one member declares, assigns and closes."""

    variables: list[_Variable]
    assigned: list[tuple[int, tree.Node]]
    initialised: list[tuple[_Variable, tree.Node]]
    closed: list[int]


def _scan(member: tree.Node, source: Source) -> _Scan:
    found = _Scan([], [], [], [])
    for node, parents in _own_below(member):
        for one in _declared(node, parents, source):
            found.variables.append(one)
        if isinstance(node, tree.LocalVariableStatement):
            _note_initialisers(found, node, source)
        if isinstance(node, tree.Assignment):
            _note_assignment(found, node)
        closed = _closed_name(node, source) if _in_finally(parents) else None
        if closed is not None:
            found.closed.append(closed)
    return found


def _note_initialisers(
    found: _Scan, node: tree.LocalVariableStatement, source: Source
) -> None:
    for one in node.declarators:
        if one.initializer is not None:
            variable = _resolve(
                found.variables, _text(source, one.name), one.first
            )
            variable = cast("_Variable", variable)
            found.initialised.append((variable, one.initializer))


def _note_assignment(found: _Scan, node: tree.Assignment) -> None:
    if isinstance(node.target, tree.NameExpression):
        found.assigned.append((node.target.name, node.value))


class Err006(_LookupMixin, base.NodeRule):
    """JAV-ERR-006: a closeable closed in `finally` uses try-with."""

    rule_id = "JAV-ERR-006"
    node_types = base.MEMBER_TYPES

    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        found = _scan(node, source)
        opened = self._opened(found, source)
        closed = {
            _resolve(found.variables, _text(source, token), token)
            for token in found.closed
        }
        closed.discard(None)
        detail = "a closeable variable is closed in a finally block"
        return base.report(
            base.at_token(source, source.parsed.tokens[one.token], detail)
            for one in sorted(opened & closed, key=lambda one: one.token)
            if one is not None and one.local
        )

    def _opened(self, found: _Scan, source: Source) -> set[_Variable | None]:
        # The variables that are given a `new` of a closeable type.
        opened: set[_Variable | None] = {
            variable
            for variable, value in found.initialised
            if self._creates(value, source)
        }
        for token, value in found.assigned:
            if self._creates(value, source):
                opened.add(
                    _resolve(found.variables, _text(source, token), token)
                )
        return opened

    def _creates(self, value: tree.Node, source: Source) -> bool:
        return isinstance(value, tree.ClassCreation) and self._named(
            value.type, _closeable_package, source
        )


RULES: tuple[type[base.Rule], ...] = (Err006,)
