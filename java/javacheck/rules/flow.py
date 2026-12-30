# python-kind: library
"""The rules about the flow of control: bodies, conditions and returns.

A finding is at the first token of the thing it names, which each rule
says. The details name the shape and never print a value of the file.
"""

__all__ = [
    "Flow001",
    "Flow002",
    "Flow003",
    "Flow004",
    "Flow005",
    "Flow006",
    "Flow007",
    "RULES",
]

from typing import override

from javacheck import shapes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

MIN_BRANCHES = 4
_BOOLEANS = ("true", "false")
_TEXTS = ("string", "textblock")
_WHOLE = ("int", "char")


def _inner(node: tree_base.Node) -> tree_base.Node:
    # Look through the brackets round an expression.
    while isinstance(node, tree_exprs.Parenthesized):
        node = node.expression
    return node


def _is_literal(node: tree_base.Node | None, kinds: tuple[str, ...]) -> bool:
    # Say whether a node is a literal of one of the kinds.
    return isinstance(node, tree_exprs.Literal) and node.kind in kinds


def _at(source: Source, node: tree_base.Node, detail: str) -> base.Finding:
    # Make a finding at the first token of an expression or statement.
    #
    # The tree leaves out the brackets round the first operand of an
    # expression, so the brackets that close inside the node and open
    # before it are found by counting.
    tokens = source.parsed.tokens
    depth = 0
    outside = 0
    for token in tokens[node.first : node.last + 1]:
        if token.text == "(":
            depth += 1
        elif token.text == ")" and depth:
            depth -= 1
        elif token.text == ")":
            outside += 1
    return base.at_token(source, tokens[node.first - outside], detail)


def _single(statement: tree_base.Node) -> tree_base.Node | None:
    # Give a statement, or the one statement of a block.
    if isinstance(statement, tree_stmts.Block):
        return (
            statement.statements[0] if len(statement.statements) == 1 else None
        )
    return statement


def _bodies(node: tree_base.Node) -> tuple[tree_base.Node, ...]:
    # Give the bodies a statement owns, the `else` last.
    if isinstance(node, tree_stmts.IfChain):
        rest = () if node.otherwise is None else (node.otherwise,)
        return tuple(branch.body for branch in node.branches) + rest
    return (node.body,)


class Flow001(base.NodeRule):
    """JAV-FLOW-001: the body of a branch or a loop is a block."""

    rule_id = "JAV-FLOW-001"
    node_types = (
        tree_stmts.IfChain,
        tree_stmts.ForStatement,
        tree_stmts.ForEachStatement,
        tree_stmts.WhileStatement,
        tree_stmts.DoStatement,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return base.report(
            _at(source, body, "this body is not a block in braces")
            for body in _bodies(node)
            if not isinstance(body, tree_stmts.Block)
        )


class Flow002(base.NodeRule):
    """JAV-FLOW-002: a `?:` has no `?:` operand."""

    rule_id = "JAV-FLOW-002"
    node_types = (tree_exprs.Conditional,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        operands = (node.condition, node.when_true, node.when_false)
        if any(
            isinstance(_inner(item), tree_exprs.Conditional)
            for item in operands
        ):
            detail = "this conditional expression has a conditional operand"
            return base.report((_at(source, node, detail),))
        return base.report(())


def _boolean_return(statement: tree_base.Node | None) -> str | None:
    # Give `true` or `false` for a `return` of that literal, else None.
    if isinstance(statement, tree_stmts.ReturnStatement) and _is_literal(
        statement.value, _BOOLEANS
    ):
        return statement.value.kind
    return None


def _repeats_condition(
    chain: tree_base.Node, following: tree_base.Node | None
) -> bool:
    # Say whether an `if` and its other way only return true and false.
    if not isinstance(chain, tree_stmts.IfChain) or len(chain.branches) != 1:
        return False
    first = _boolean_return(_single(chain.branches[0].body))
    if first is None:
        return False
    if chain.otherwise is None:
        other = _boolean_return(following)
    else:
        other = _boolean_return(_single(chain.otherwise))
    return other is not None and other != first


class Flow003(base.NodeRule):
    """JAV-FLOW-003: an `if` that returns its own condition."""

    rule_id = "JAV-FLOW-003"
    node_types = (tree_stmts.Block, tree_stmts.SwitchCase)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if isinstance(node, tree_stmts.Block):
            statements = node.statements
        else:
            statements = () if node.is_arrow else node.body
        padded = statements[1:] + (None,)
        detail = "this if only returns the truth value of its condition"
        return base.report(
            base.at_node(source, statement, detail)
            for statement, following in zip(statements, padded, strict=False)
            if _repeats_condition(statement, following)
        )


class Flow004(base.NodeRule):
    """JAV-FLOW-004: a boolean is not compared to `true` or `false`."""

    rule_id = "JAV-FLOW-004"
    node_types = (tree_exprs.EqualityChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        operands = [_inner(item) for item in node.operands]
        pairs = zip(operands, operands[1:], strict=False)
        detail = "a boolean is compared with a boolean literal"
        return base.report(
            _at(source, node, detail)
            for left, right in pairs
            if _is_literal(left, _BOOLEANS) or _is_literal(right, _BOOLEANS)
        )


class Flow005(base.NodeRule):
    """JAV-FLOW-005: `==` and `!=` take no string literal operand."""

    rule_id = "JAV-FLOW-005"
    node_types = (tree_exprs.EqualityChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        detail = "a string literal is compared by identity"
        return base.report(
            base.at_node(source, operand, detail)
            for operand in map(_inner, node.operands)
            if _is_literal(operand, _TEXTS)
        )


def _returns_nothing(node: tree_base.Node, source: Source) -> bool:
    if not isinstance(node, tree_decls.MethodDecl):
        return True
    kind = node.return_type
    return (
        isinstance(kind, tree_types.PrimitiveType)
        and source.parsed.tokens[kind.name].text == "void"
    )


class Flow006(base.NodeRule):
    """JAV-FLOW-006: no `return;` last in a `void` method."""

    rule_id = "JAV-FLOW-006"
    node_types = (
        tree_decls.MethodDecl,
        tree_decls.ConstructorDecl,
        tree_decls.CompactConstructorDecl,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if node.body is None or not _returns_nothing(node, source):
            return base.report(())
        statements = node.body.statements
        last = statements[-1] if statements else None
        if isinstance(last, tree_stmts.ReturnStatement) and last.value is None:
            detail = "this method ends with a return that does nothing"
            return base.report((base.at_node(source, last, detail),))
        return base.report(())


def _name_of(node: tree_base.Node, source: Source) -> str | None:
    # Give the text of a simple name, or None for anything else.
    node = _inner(node)
    if isinstance(node, tree_exprs.NameExpression):
        return source.parsed.tokens[node.name].text
    return None


def _is_equals_call(link: tree_base.Node, source: Source) -> bool:
    # Say whether a link is a call of `equals` with one argument.
    return (
        isinstance(link, tree_exprs.CallLink)
        and len(link.arguments) == 1
        and link.type_arguments is None
        and source.parsed.tokens[link.name].text == "equals"
    )


def _equals_name(call: tree_base.Node, source: Source) -> str | None:
    # Give the name of `name.equals("text")` or `"text".equals(name)`.
    if not isinstance(call, tree_exprs.MemberChain) or len(call.links) != 1:
        return None
    if not _is_equals_call(call.links[0], source):
        return None
    pair = (_inner(call.root), _inner(call.links[0].arguments[0]))
    for text, name in (pair, (pair[1], pair[0])):
        if _is_literal(text, ("string",)):
            return _name_of(name, source)
    return None


def _is_whole(node: tree_base.Node, source: Source) -> bool:
    # Say whether a node is a `char` or integer literal, `-1` included.
    if isinstance(node, tree_exprs.PrefixExpression):
        return source.parsed.tokens[node.operator].text == "-" and _is_literal(
            node.operand, ("int",)
        )
    return _is_literal(node, _WHOLE)


def _double_equals_name(test: tree_base.Node, source: Source) -> str | None:
    # Give the name of `name == 1`, `'a' == name` and the like.
    if (
        not isinstance(test, tree_exprs.EqualityChain)
        or len(test.operators) != 1
    ):
        return None
    if source.parsed.tokens[test.operators[0]].text != "==":
        return None
    left, right = (_inner(item) for item in test.operands)
    for literal, name in ((left, right), (right, left)):
        if _is_whole(literal, source):
            return _name_of(name, source)
    return None


def _compared_name(condition: tree_base.Node, source: Source) -> str | None:
    # Give the name a branch compares with a literal, or None.
    test = _inner(condition)
    return _double_equals_name(test, source) or _equals_name(test, source)


class Flow007(base.NodeRule):
    """JAV-FLOW-007: a long `else if` chain on a name is a `switch`."""

    rule_id = "JAV-FLOW-007"
    node_types = (tree_stmts.IfChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        branches = shapes.chain_branches(node)
        names = {_compared_name(item.condition, source) for item in branches}
        if (
            len(branches) >= MIN_BRANCHES
            and len(names) == 1
            and None not in names
        ):
            detail = "this chain compares one name with literals: use a switch"
            return base.report((_at(source, node, detail),))
        return base.report(())


RULES: tuple[type[base.Rule], ...] = (
    Flow001,
    Flow002,
    Flow003,
    Flow004,
    Flow005,
    Flow006,
    Flow007,
)
