# python-kind: library
"""The rules of what a `throw` and a `finally` do: ERR-005 and ERR-007.

A `RuntimeException` must be a JDK name (Definitions), which
`javacheck.jdk` decides from the imports and declarations of the file.
A jump in a lambda or in a method of a class belongs to that lambda or
method and not to the `finally` or the `catch` around it (Java decision
Q174). A finding is at the `throw` keyword for ERR-005 and at the
keyword of the statement for ERR-007.
"""

__all__ = ["Err005", "Err007", "RULES"]

from collections.abc import Callable, Iterator
from typing import cast, override

from javacheck import jdk
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

_RUNTIME = "RuntimeException"
_BOUNDARY = (tree_decls.TypeDecl, tree_exprs.Lambda) + base.MEMBER_TYPES
_LOOPS = (
    tree_stmts.WhileStatement,
    tree_stmts.DoStatement,
    tree_stmts.ForStatement,
    tree_stmts.ForEachStatement,
)

type _Names = Callable[[str], str | None]


def _lang_runtime(name: str) -> str | None:
    return jdk.JAVA_LANG if name == _RUNTIME else None


def _text(source: Source, index: int) -> str:
    return source.parsed.tokens[index].text


class _LookupMixin:
    """Remember the JDK names of the file a rule judged last."""

    _seen: tuple[Source, jdk.JdkNames, list[str]] | None = None

    def _facts(self, source: Source) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not source:
            unit = source.parsed.unit
            texts = [token.text for token in source.parsed.tokens]
            unit = cast(tree_decls.CompilationUnit, unit)
            seen = (source, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    def _named(
        self, declared: tree_base.Node, wanted: _Names, source: Source
    ) -> bool:
        # Say whether a type is a JDK type that `wanted` gives a
        # package.
        if not isinstance(declared, tree_types.ClassType):
            return False
        names, texts = self._facts(source)
        parts = [texts[segment.name] for segment in declared.segments]
        package = wanted(parts[-1])
        if package is None:
            return False
        if len(parts) > 1:
            return jdk.is_qualified_jdk_name(parts, package)
        return names.is_jdk_name(parts[0], package)


def _has_argument(
    arguments: tuple[tree_base.Node, ...], variable: str, source: Source
) -> bool:
    return any(
        isinstance(one, tree_exprs.NameExpression)
        and _text(source, one.name) == variable
        for one in arguments
    )


def _nearest_catch(
    parents: tuple[tree_base.Node, ...],
) -> tree_stmts.CatchClause | None:
    # The `catch` around a node, unless a lambda or a method is between.
    for one in reversed(parents):
        if isinstance(one, tree_stmts.CatchClause):
            return one
        if isinstance(one, _BOUNDARY):
            return None
    return None


class Err005(_LookupMixin, base.NodeRule):
    """JAV-ERR-005: a `RuntimeException` in a `catch` has the cause."""

    rule_id = "JAV-ERR-005"
    node_types = (tree_stmts.ThrowStatement,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        node = cast(tree_stmts.ThrowStatement, node)
        clause = _nearest_catch(parents)
        thrown = node.value
        if (
            clause is None
            or not isinstance(thrown, tree_exprs.ClassCreation)
            or thrown.body is not None
            or not self._named(thrown.type, _lang_runtime, source)
        ):
            return base.report(())
        variable = _text(source, clause.name)
        if _has_argument(thrown.arguments, variable, source):
            return base.report(())
        detail = "a RuntimeException is thrown without the caught exception"
        return base.report((base.at_node(source, node, detail),))


class Err007(base.NodeRule):
    """JAV-ERR-007: no jump out of a `finally` block."""

    rule_id = "JAV-ERR-007"
    node_types = (
        tree_stmts.ReturnStatement,
        tree_stmts.BreakStatement,
        tree_stmts.ContinueStatement,
        tree_stmts.ThrowStatement,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        leaves = any(
            _leaves(node, between, source)
            for between in _inside_finally(parents)
        )
        if not leaves:
            return base.report(())
        detail = (
            "a finally block is left by a return, break, continue or throw"
        )
        return base.report((base.at_node(source, node, detail),))


def _inside_finally(
    parents: tuple[tree_base.Node, ...],
) -> Iterator[tuple[tree_base.Node, ...]]:
    # Give, for each `finally` around a jump, the nodes inside it.
    #
    # The search stops at a lambda, a method or a type, which a jump
    # cannot leave.
    for position in range(len(parents) - 1, -1, -1):
        one = parents[position]
        if isinstance(one, _BOUNDARY):
            return
        after = parents[position + 1] if position + 1 < len(parents) else None
        if (
            isinstance(one, tree_stmts.TryStatement)
            and one.finally_block is after
        ):
            yield parents[position + 2 :]


def _leaves(
    node: tree_base.Node, between: tuple[tree_base.Node, ...], source: Source
) -> bool:
    # Say whether a jump leaves the `finally` that holds `between`.
    if isinstance(node, tree_stmts.ReturnStatement):
        return True
    if isinstance(node, tree_stmts.ThrowStatement):
        return not _caught(node, between)
    if node.label is not None:
        return not any(
            isinstance(one, tree_stmts.LabeledStatement)
            and _text(source, one.label) == _text(source, node.label)
            for one in between
        )
    kinds = _LOOPS
    if isinstance(node, tree_stmts.BreakStatement):
        kinds = _LOOPS + (tree_stmts.SwitchStatement,)
    return not any(isinstance(one, kinds) for one in between)


def _caught(node: tree_base.Node, between: tuple[tree_base.Node, ...]) -> bool:
    # Say whether the try block of a `try` with a `catch` holds a throw.
    path = between + (node,)
    return any(
        isinstance(one, tree_stmts.TryStatement)
        and one.catches
        and one.body is after
        for one, after in zip(path, path[1:], strict=False)
    )


RULES: tuple[type[base.Rule], ...] = (Err005, Err007)
