# python-kind: library
"""The idiom rule about a `String` that grows in a loop: IDIOM-011.

A `+=` statement in the body of a loop, on a name that is a `String`
declared outside that loop, is a finding. The file is read as a whole
for the type of a name (`declared_types`), and the tree round the
statement says whether the name is declared inside the loop.
"""

__all__ = ["Idiom011", "RULES"]

from collections.abc import Sequence
from functools import partial
from typing import override

from javacheck import declared_types, jdk, nodes, shapes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

_LOOPS = (
    tree_stmts.ForStatement,
    tree_stmts.ForEachStatement,
    tree_stmts.WhileStatement,
    tree_stmts.DoStatement,
)
_BOUNDARIES = (tree_exprs.Lambda, tree_decls.TypeDecl, *base.MEMBER_TYPES)


def _text(source: Source, index: int) -> str:
    # The text of one token.
    return source.parsed.tokens[index].text


def _is_string(text: str, names: jdk.JdkNames) -> bool:
    # Say whether a written type is the JDK `String`.
    parts = text.split(".")
    if parts[-1] != "String":
        return False
    if len(parts) == 1:
        return names.is_jdk_name("String", jdk.JAVA_LANG)
    return jdk.is_qualified_jdk_name(parts, jdk.JAVA_LANG)


def _only_strings(source: Source, unit: tree_base.Node, name: str) -> bool:
    # Say whether every declaration of the name in the file is a
    # `String`.
    spelling = partial(_text, source)
    types = declared_types.declared_types(unit, spelling)
    names = jdk.JdkNames(unit, [token.text for token in source.parsed.tokens])
    texts = types.get(name, ())
    return bool(texts) and all(_is_string(text, names) for text in texts)


def _innermost_loop(parents: tuple[tree_base.Node, ...]) -> int | None:
    # Give the place of the innermost loop round a statement, or None.
    #
    # The search stops at a lambda or a class body, which is a boundary.
    for place in range(len(parents) - 1, -1, -1):
        if isinstance(parents[place], _LOOPS):
            return place
        if isinstance(parents[place], _BOUNDARIES):
            return None
    return None


def _target(source: Source, node: tree_base.Node) -> tuple[str, bool] | None:
    # Give the name and whether it is `this.name` for a `+=` statement.
    #
    # Anything else gives None, among it `+=` as a part of a bigger
    # expression, another operator and a longer name.
    found = node.expression
    if (
        not isinstance(found, tree_exprs.Assignment)
        or _text(source, found.operator) != "+="
    ):
        return None
    written = shapes.target_of(found.target, partial(_text, source))
    if written is None:
        return None
    name = written.removeprefix("this.")
    if "." in name:
        return None
    return name, name != written


def _declares(source: Source, found: tree_base.Node, name: str) -> bool:
    # Say whether a statement declares a variable of the name.
    if not isinstance(found, tree_stmts.LocalVariableStatement):
        return False
    return any(_text(source, item.name) == name for item in found.declarators)


def _in_front(
    source: Source,
    statements: Sequence[tree_base.Node],
    before: tree_base.Node,
    name: str,
) -> bool:
    # Say whether a statement before another declares the name.
    return any(
        _declares(source, item, name)
        for item in statements
        if item.first < before.first
    )


def _by_resource(
    source: Source,
    parent: tree_stmts.TryStatement,
    child: tree_base.Node,
    name: str,
) -> bool:
    # Say whether a resource of a `try` has the name, for its body only.
    return child is parent.body and any(
        item.name is not None and _text(source, item.name) == name
        for item in parent.resources
    )


def _holds(
    source: Source, parent: tree_base.Node, child: tree_base.Node, name: str
) -> bool:
    # Say whether a parent declares the name for the child inside it.
    holds: bool
    match parent:
        case tree_stmts.Block():
            holds = _in_front(source, parent.statements, child, name)
        case tree_stmts.SwitchCase():
            holds = _in_front(source, parent.body, child, name)
        case tree_stmts.ForStatement():
            holds = any(_declares(source, one, name) for one in parent.init)
        case tree_stmts.TryStatement():
            holds = _by_resource(source, parent, child, name)
        case tree_stmts.ForEachStatement() | tree_stmts.CatchClause():
            holds = _text(source, parent.name) == name
        case _:
            holds = False
    return holds


def _bound_by_pattern(
    source: Source, loop: tree_base.Node, statement: tree_base.Node, name: str
) -> bool:
    # Say whether a type pattern of the loop, before the statement, has
    # the name.
    return any(
        isinstance(item, tree_types.TypePattern)
        and item.first < statement.first
        and _text(source, item.name) == name
        for item in nodes.below(loop)
    )


def _declared_in(
    source: Source, chain: Sequence[tree_base.Node], name: str
) -> bool:
    # Say whether the name is declared in the loop that starts the
    # chain.
    #
    # The chain is the loop, the nodes between, and the statement.
    pairs = zip(chain, chain[1:], strict=False)
    return any(
        _holds(source, parent, child, name) for parent, child in pairs
    ) or _bound_by_pattern(source, chain[0], chain[-1], name)


class Idiom011(base.NodeRule):
    """JAV-IDIOM-011: a `String` is not extended with `+=` in a loop."""

    rule_id = "JAV-IDIOM-011"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_stmts.ExpressionStatement,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        target = _target(source, node)
        place = _innermost_loop(parents)
        if target is None or place is None:
            return base.report(())
        name, is_field = target
        if not _only_strings(source, parents[0], name):
            return base.report(())
        if not is_field and _declared_in(
            source, (*parents[place:], node), name
        ):
            return base.report(())
        detail = (
            "this statement extends a String declared outside the loop "
            "with +=: append to a StringBuilder"
        )
        return base.report((base.at_node(source, node, detail),))


RULES: tuple[type[base.Rule], ...] = (Idiom011,)
