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
    "Func004",
    "Func005",
    "Func006",
    "RULES",
]

from typing import NamedTuple, override

from javacheck import complexity, nodes
from javacheck.publicity import has_annotation
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

MAX_COMPLEXITY = 8
MAX_LINES = 40
MAX_PARAMETERS = 5
MAX_NESTING = 3
MAX_RETURNS = 4
_RETURN_EXEMPT = frozenset({"equals", "compareTo"})
_TESTS = (
    tree_stmts.IfBranch,
    tree_exprs.Conditional,
    tree_stmts.WhileStatement,
    tree_stmts.DoStatement,
    tree_stmts.ForStatement,
)
_NAMED = (
    tree_decls.MethodDecl,
    tree_decls.ConstructorDecl,
    tree_decls.CompactConstructorDecl,
)


class _LineOfToken:
    """The line of each token of a file, looked up when asked."""

    def __init__(self, source: Source) -> None:
        self._source = source

    def __getitem__(self, index: int) -> int:
        offset = self._source.parsed.tokens[index].start
        return self._source.parsed.decoded.lines.position(offset)[0]


def _at_name(
    source: Source, method: tree_decls.MethodDecl, detail: str
) -> base.Outcome:
    # Report a method at its name.
    token = source.parsed.tokens[method.name]
    return base.report((base.at_token(source, token, detail),))


def _finding(
    source: Source, member: tree_base.Node, detail: str
) -> base.Outcome:
    # Report a member at its name, or at the brace of an initialiser.
    if isinstance(member, _NAMED):
        token = source.parsed.tokens[member.name]
    else:
        token = source.parsed.tokens[member.body.first]
    return base.report((base.at_token(source, token, detail),))


def _texts(source: Source, node: tree_base.Node) -> tuple[str, ...]:
    # The text of each token of a node.
    return tuple(
        token.text
        for token in source.parsed.tokens[node.first : node.last + 1]
    )


class _Shape(NamedTuple):
    """What a parameter declares: its type, its name and its brackets.

    Attributes:
        type_texts: The text of each token of the type.
        is_varargs: Whether the parameter ends in `...`.
        name: The name of the parameter.
        dimensions: The number of brackets after the name.
    """

    type_texts: tuple[str, ...]
    is_varargs: bool
    name: str
    dimensions: int


def _shape(source: Source, parameter: tree_types.Parameter) -> _Shape:
    # What a parameter declares, as a tuple that compares by position.
    return _Shape(
        _texts(source, parameter.type),
        parameter.is_varargs,
        source.parsed.tokens[parameter.name].text,
        parameter.dimensions,
    )


def _is_canonical(
    constructor: tree_decls.ConstructorDecl,
    enclosing: tuple[tree_decls.TypeDecl, ...],
    source: Source,
) -> bool:
    # Say whether a constructor repeats the components of its record.
    if not enclosing or not isinstance(enclosing[-1], tree_decls.RecordDecl):
        return False
    declared = [_shape(source, item) for item in constructor.parameters]
    components = [_shape(source, item) for item in enclosing[-1].components]
    return declared == components


def _only_this_call(
    constructor: tree_decls.ConstructorDecl,
    enclosing: tuple[tree_decls.TypeDecl, ...],
    source: Source,
) -> bool:
    # Say whether a record's constructor is one call of `this` alone.
    if not enclosing or not isinstance(enclosing[-1], tree_decls.RecordDecl):
        return False
    statements = constructor.body.statements
    if len(statements) != 1:
        return False
    call = statements[0]
    if isinstance(call, tree_stmts.ExpressionStatement):
        call = call.expression
    return (
        isinstance(call, tree_exprs.ConstructorCall)
        and source.parsed.tokens[call.keyword].text == "this"
    )


class Func001(base.MemberRule):
    """JAV-FUNC-001: a method has a complexity of at most 8."""

    rule_id = "JAV-FUNC-001"

    @override
    def check_member(
        self,
        member: tree_base.Node,
        enclosing: tuple[tree_decls.TypeDecl, ...],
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
        member: tree_base.Node,
        enclosing: tuple[tree_decls.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if isinstance(member, tree_decls.Initializer):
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
        member: tree_base.Node,
        enclosing: tuple[tree_decls.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if isinstance(member, tree_decls.Initializer):
            return base.Outcome()
        if complexity.parameters(member) <= MAX_PARAMETERS:
            return base.report(())
        if isinstance(member, tree_decls.ConstructorDecl) and (
            _is_canonical(member, enclosing, source)
            or _only_this_call(member, enclosing, source)
        ):
            return base.report(())
        return _finding(source, member, "this method has too many parameters")


class Func004(base.MemberRule):
    """JAV-FUNC-004: at most 3 control statements nested in a method."""

    rule_id = "JAV-FUNC-004"

    @override
    def check_member(
        self,
        member: tree_base.Node,
        enclosing: tuple[tree_decls.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if not isinstance(member, tree_decls.MethodDecl):
            return base.Outcome()
        if complexity.levels(member) <= MAX_NESTING:
            return base.report(())
        return _at_name(
            source, member, "control statements are nested too deeply here"
        )


class Func005(base.MemberRule):
    """JAV-FUNC-005: a method has at most 4 `return` statements."""

    rule_id = "JAV-FUNC-005"

    @override
    def check_member(
        self,
        member: tree_base.Node,
        enclosing: tuple[tree_decls.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if not isinstance(member, tree_decls.MethodDecl):
            return base.Outcome()
        name = source.parsed.tokens[member.name].text
        if name in _RETURN_EXEMPT or complexity.returns(member) <= MAX_RETURNS:
            return base.report(())
        return _at_name(source, member, "this method has too many returns")


def _is_flag(source: Source, parameter: tree_types.Parameter) -> bool:
    # Say whether a parameter is a single primitive `boolean`.
    kind = parameter.type
    return (
        isinstance(kind, tree_types.PrimitiveType)
        and source.parsed.tokens[kind.name].text == "boolean"
        and not parameter.is_varargs
        and parameter.dimensions == 0
    )


def _bare(source: Source, expression: tree_base.Node) -> str | None:
    # The name an expression is, with `!` taken off.
    #
    # The tree keeps no brackets, so they are transparent.
    tokens = source.parsed.tokens
    while (
        isinstance(expression, tree_exprs.PrefixExpression)
        and tokens[expression.operator].text == "!"
    ):
        expression = expression.operand
    if isinstance(expression, tree_exprs.NameExpression):
        return tokens[expression.name].text
    return None


def _tested_names(source: Source, body: tree_base.Node) -> set[str]:
    # The names used on their own as a condition anywhere in a body.
    names: set[str] = set()
    for found in nodes.below(body):
        condition = getattr(found, "condition", None)
        if isinstance(found, _TESTS) and condition is not None:
            name = _bare(source, condition)
            if name is not None:
                names.add(name)
    return names


def _is_overriding(member: tree_base.Node, source: Source) -> bool:
    # Say whether a method carries `@Override`.
    tokens = source.parsed.tokens
    return any(
        has_annotation(member.modifiers, tokens, name)
        for name in ("Override", "java.lang.Override")
    )


class Func006(base.MemberRule):
    """JAV-FUNC-006: no `boolean` parameter chooses a behaviour."""

    rule_id = "JAV-FUNC-006"
    profiles = (base.APPLICATION, base.LIBRARY)

    @override
    def check_member(
        self,
        member: tree_base.Node,
        enclosing: tuple[tree_decls.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if not isinstance(
            member, (tree_decls.MethodDecl, tree_decls.ConstructorDecl)
        ):
            return base.Outcome()
        if member.body is None or _is_overriding(member, source):
            return base.report(())
        tested = _tested_names(source, member.body)
        tokens = source.parsed.tokens
        return base.report(
            base.at_token(
                source,
                tokens[item.name],
                "this boolean parameter chooses what the method does",
            )
            for item in member.parameters
            if _is_flag(source, item) and tokens[item.name].text in tested
        )


RULES: tuple[type[base.Rule], ...] = (
    Func001,
    Func002,
    Func003,
    Func004,
    Func005,
    Func006,
)
