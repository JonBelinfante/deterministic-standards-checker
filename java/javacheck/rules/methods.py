# python-kind: library
"""The rules about the size of a method: complexity, lines, parameters.

A finding is at the name token of a method, a constructor or a compact
constructor, and at the opening brace of an initialiser. The counts are
made by `javacheck.complexity`.
"""

__all__ = [
    "Func001",
    "Func002",
    "Func003",
    "RULES",
]

from typing import override

from javacheck import complexity
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree

MAX_COMPLEXITY = 8
MAX_LINES = 40
MAX_PARAMETERS = 5
_NAMED = (tree.MethodDecl, tree.ConstructorDecl, tree.CompactConstructorDecl)


class _LineOfToken:
    """The line of each token of a file, looked up when asked."""

    def __init__(self, source: Source) -> None:
        self._source = source

    def __getitem__(self, index: int) -> int:
        offset = self._source.parsed.tokens[index].start
        return self._source.parsed.decoded.lines.position(offset)[0]


def _finding(source: Source, member: tree.Node, detail: str) -> base.Outcome:
    """Report a member at its name, or at the brace of an initialiser."""
    if isinstance(member, _NAMED):
        token = source.parsed.tokens[member.name]
    else:
        token = source.parsed.tokens[member.body.first]
    return base.report((base.at_token(source, token, detail),))


def _texts(source: Source, node: tree.Node) -> tuple[str, ...]:
    """The text of each token of a node."""
    return tuple(
        token.text
        for token in source.parsed.tokens[node.first : node.last + 1]
    )


def _shape(source: Source, parameter: tree.Parameter) -> tuple:
    """What a parameter declares: its type, its name and its brackets."""
    return (
        _texts(source, parameter.type),
        parameter.is_varargs,
        source.parsed.tokens[parameter.name].text,
        parameter.dimensions,
    )


def _is_canonical(
    constructor: tree.ConstructorDecl,
    enclosing: tuple[tree.TypeDecl, ...],
    source: Source,
) -> bool:
    """Say whether a constructor repeats the components of its record."""
    if not enclosing or not isinstance(enclosing[-1], tree.RecordDecl):
        return False
    declared = [_shape(source, item) for item in constructor.parameters]
    components = [_shape(source, item) for item in enclosing[-1].components]
    return declared == components


class Func001(base.MemberRule):
    """JAV-FUNC-001: a method has a complexity of at most 8."""

    rule_id = "JAV-FUNC-001"

    @override
    def check_member(
        self,
        member: tree.Node,
        enclosing: tuple[tree.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if complexity.complexity(member) <= MAX_COMPLEXITY:
            return base.report(())
        return _finding(
            source, member, "this method is too complex: split it up"
        )


class Func002(base.MemberRule):
    """JAV-FUNC-002: a method is at most 40 lines."""

    rule_id = "JAV-FUNC-002"

    @override
    def check_member(
        self,
        member: tree.Node,
        enclosing: tuple[tree.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if isinstance(member, tree.Initializer):
            return base.Outcome()
        count = complexity.lines(member, _LineOfToken(source))
        if count <= MAX_LINES:
            return base.report(())
        return _finding(source, member, "this method is too long")


class Func003(base.MemberRule):
    """JAV-FUNC-003: a method has at most 5 parameters."""

    rule_id = "JAV-FUNC-003"

    @override
    def check_member(
        self,
        member: tree.Node,
        enclosing: tuple[tree.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if isinstance(member, tree.Initializer):
            return base.Outcome()
        if complexity.parameters(member) <= MAX_PARAMETERS:
            return base.report(())
        if isinstance(member, tree.ConstructorDecl) and _is_canonical(
            member, enclosing, source
        ):
            return base.report(())
        return _finding(source, member, "this method has too many parameters")


RULES: tuple[type[base.Rule], ...] = (
    Func001,
    Func002,
    Func003,
)
