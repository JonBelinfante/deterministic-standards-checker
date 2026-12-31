# python-kind: library
"""The rules of how exceptions are caught and declared.

ERR-001 to ERR-004. A name such as `Exception` counts only when it is a
JDK name (Definitions), which `javacheck.jdk` decides from the imports
and declarations of the file. The body of a `catch` is read without
going into a lambda or into the body of a class inside it: the throws
and calls of those belong to the lambda or the method (Java decision
Q174). ERR-005 to ERR-007 are in `errors_flow.py` and
`errors_resources.py`.

A finding is at the `catch` keyword for ERR-001 and ERR-002, at the
first token of the call for ERR-003 and at the name token of the method
for ERR-004.
"""

__all__ = ["Err001", "Err002", "Err003", "Err004", "RULES"]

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

_MOST_PARENTS = 3

_GENERAL = ("Exception", "Throwable")
_PRINT = "printStackTrace"
_CLOSE = "close"
_APPLICATION_AND_LIBRARY = (base.APPLICATION, base.LIBRARY)
# Nothing below one of these belongs to the code around it.
_BOUNDARY = (tree_decls.TypeDecl, tree_exprs.Lambda) + base.MEMBER_TYPES

type _Names = Callable[[str], str | None]


def _lang_general(name: str) -> str | None:
    return jdk.JAVA_LANG if name in _GENERAL else None


def _text(source: Source, index: int) -> str:
    return source.parsed.tokens[index].text


def _children(parent: tree_base.Node) -> tuple[tree_base.Node, ...]:
    # The nodes below a node, without the body of an anonymous class.
    found = tree_base.child_nodes(parent)
    if isinstance(parent, tree_exprs.ClassCreation) and parent.body:
        skipped = {id(member) for member in parent.body}
        return tuple(item for item in found if id(item) not in skipped)
    return found


def _own_below(
    root: tree_base.Node, stop: tuple[type[tree_base.Node], ...] = ()
) -> Iterator[tuple[tree_base.Node, tuple[tree_base.Node, ...]]]:
    # Walk below a node, never into a type, an anonymous body or a stop.
    #
    # Yields:
    #     Each node in document order and its parents from the root.
    barrier = (tree_decls.TypeDecl,) + stop
    path = [root]
    pending = [iter(_children(root))]
    while pending:
        child = next(pending[-1], None)
        if child is None:
            pending.pop()
            path.pop()
            continue
        yield child, tuple(path)
        path.append(child)
        below = () if isinstance(child, barrier) else _children(child)
        pending.append(iter(below))


def _only(
    nodes: Iterator[tuple[tree_base.Node, tuple[tree_base.Node, ...]]],
) -> Iterator[tree_base.Node]:
    return (found for found, _ in nodes)


def _is_named_call(call: tree_base.Node, name: str, source: Source) -> bool:
    # Say whether a call, or a call link, is a call of a name, no
    # arguments.
    return (
        isinstance(call, (tree_exprs.UnqualifiedCall, tree_exprs.CallLink))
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
        texts = self._facts(source)[1]
        parts = [texts[segment.name] for segment in declared.segments]
        package = wanted(parts[-1])
        return package is not None and self._jdk_parts(parts, package, source)

    def _jdk_parts(
        self, parts: list[str], package: str, source: Source
    ) -> bool:
        # Say whether written parts are a JDK name of a package.
        if len(parts) > 1:
            return jdk.is_qualified_jdk_name(parts, package)
        return self._facts(source)[0].is_jdk_name(parts[0], package)


class Err001(base.NodeRule):
    """JAV-ERR-001: no `catch` clause has an empty body."""

    rule_id = "JAV-ERR-001"
    node_types = (tree_stmts.CatchClause,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        node = cast(tree_stmts.CatchClause, node)
        statements = node.body.statements
        empty = all(
            isinstance(one, tree_stmts.EmptyStatement) for one in statements
        )
        if not empty or _only_closes(parents[-1], source):
            return base.report(())
        detail = "a catch clause has an empty body"
        return base.report((base.at_node(source, node, detail),))


def _only_closes(attempt: tree_base.Node, source: Source) -> bool:
    # Say whether the body of a `try` is one call of `close()` alone.
    attempt = cast(tree_stmts.TryStatement, attempt)
    statements = attempt.body.statements
    if len(statements) != 1:
        return False
    call = getattr(statements[0], "expression", None)
    if isinstance(call, tree_exprs.MemberChain):
        call = call.links[-1]
    return _is_named_call(call, _CLOSE, source)


def _throws(body: tree_stmts.Block) -> bool:
    # Say whether a body has a `throw` of its own.
    return any(
        isinstance(found, tree_stmts.ThrowStatement)
        for found in _only(_own_below(body, (tree_exprs.Lambda,)))
    )


def _passes(body: tree_stmts.Block, variable: str, source: Source) -> bool:
    # Say whether a body of its own passes a variable to a method.
    return any(
        isinstance(found, (tree_exprs.UnqualifiedCall, tree_exprs.CallLink))
        and _has_argument(found.arguments, variable, source)
        for found in _only(_own_below(body, (tree_exprs.Lambda,)))
    )


def _has_argument(
    arguments: tuple[tree_base.Node, ...], variable: str, source: Source
) -> bool:
    return any(
        isinstance(one, tree_exprs.NameExpression)
        and _text(source, one.name) == variable
        for one in arguments
    )


def _is_main(parents: tuple[tree_base.Node, ...], source: Source) -> bool:
    # Say whether a node is in the body of `main` of the top-level type.
    if len(parents) < _MOST_PARENTS:
        return False
    method = parents[2]
    if not isinstance(parents[1], tree_decls.TypeDecl) or not isinstance(
        method, tree_decls.MethodDecl
    ):
        return False
    if any(isinstance(one, _BOUNDARY) for one in parents[3:]):
        return False
    return _is_main_method(method, source)


def _is_main_method(method: tree_decls.MethodDecl, source: Source) -> bool:
    if _text(source, method.name) != "main" or len(method.parameters) != 1:
        return False
    if method.modifiers is None:
        return False
    words = {_text(source, index) for index in method.modifiers.words}
    void = _text(source, method.return_type.first) == "void"
    wanted = {"public", "static"} <= words
    return void and wanted and _is_string_array(method.parameters[0], source)


def _is_string_array(parameter: tree_types.Parameter, source: Source) -> bool:
    declared = parameter.type
    dimensions = parameter.dimensions + int(parameter.is_varargs)
    if isinstance(declared, tree_types.ArrayType):
        dimensions += declared.dimensions
        declared = declared.element
    if dimensions != 1:
        return False
    if not isinstance(declared, tree_types.ClassType):
        return False
    return _text(source, declared.segments[-1].name) == "String"


class Err002(_LookupMixin, base.NodeRule):
    """JAV-ERR-002: no `catch` of `Exception` that hides it."""

    rule_id = "JAV-ERR-002"
    profiles = _APPLICATION_AND_LIBRARY
    node_types = (tree_stmts.CatchClause,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        node = cast(tree_stmts.CatchClause, node)
        general = any(
            self._named(one, _lang_general, source) for one in node.types
        )
        variable = _text(source, node.name)
        dropped = (
            general
            and not _throws(node.body)
            and not _passes(node.body, variable, source)
            and not _only_closes(parents[-1], source)
            and not (
                source.profile == "application" and _is_main(parents, source)
            )
        )
        if not dropped:
            return base.report(())
        detail = "a catch clause names Throwable or Exception and drops it"
        return base.report((base.at_node(source, node, detail),))


class Err003(base.NodeRule):
    """JAV-ERR-003: no call of `printStackTrace()` with no arguments."""

    rule_id = "JAV-ERR-003"
    node_types = (tree_exprs.UnqualifiedCall, tree_exprs.MemberChain)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        calls = [node] if isinstance(node, tree_exprs.UnqualifiedCall) else []
        start = node.first
        if isinstance(node, tree_exprs.MemberChain):
            calls = list(node.links)
            start = _bracket_start(node, source)
        detail = "a call of printStackTrace has no arguments"
        return base.report(
            base.at_token(source, source.parsed.tokens[start], detail)
            for call in calls
            if _is_named_call(call, _PRINT, source)
        )


def _bracket_start(chain: tree_exprs.MemberChain, source: Source) -> int:
    # The first token of a chain, counting the brackets round its root.
    #
    # The tree keeps no node for the brackets of `(x).m()`, so the root
    # starts after them: they are the `(` before the root that are
    # closed
    # by the `)` right after it.
    tokens = source.parsed.tokens
    start = chain.root.first
    end = chain.root.last + 1
    while start > 0 and end < len(tokens):
        if tokens[start - 1].text != "(" or tokens[end].text != ")":
            break
        start -= 1
        end += 1
    return start


def _overrides(method: tree_base.Node, source: Source) -> bool:
    # Say whether a method is annotated with `@Override`.
    if (
        not isinstance(method, tree_decls.MethodDecl)
        or method.modifiers is None
    ):
        return False
    for note in method.modifiers.annotations:
        parts = [_text(source, index) for index in note.name.parts]
        if parts in (["Override"], ["java", "lang", "Override"]):
            return True
    return False


_ACCESS = ("public", "protected")
_NOT_ABSTRACT = ("default", "static", "private")
_FUNCTIONAL = "FunctionalInterface"


def _words(declaration: tree_base.Node, source: Source) -> set[str]:
    # The modifier words of a method, constructor or type.
    modifiers = getattr(declaration, "modifiers", None)
    if modifiers is None:
        return set()
    return {_text(source, index) for index in modifiers.words}


class Err004(_LookupMixin, base.NodeRule):
    """JAV-ERR-004: no method throws `Exception` or `Throwable`."""

    rule_id = "JAV-ERR-004"
    profiles = _APPLICATION_AND_LIBRARY
    node_types = (tree_decls.MethodDecl, tree_decls.ConstructorDecl)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        node = cast(tree_decls.MethodDecl | tree_decls.ConstructorDecl, node)
        named = {
            _text(source, one.segments[-1].name)
            for one in node.throws
            if isinstance(one, tree_types.ClassType)
            and self._named(one, _lang_general, source)
        }
        if not named or _overrides(node, source):
            return base.report(())
        if "Exception" not in named and self._hidden(node, parents, source):
            return base.report(())
        detail = "a method declares that it throws Exception or Throwable"
        return base.report(
            (base.at_token(source, source.parsed.tokens[node.name], detail),)
        )

    def _hidden(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> bool:
        # Say whether a method that throws only `Throwable` is not
        # judged.
        if not isinstance(node, tree_decls.MethodDecl):
            return False
        words = _words(node, source)
        outside = "private" in words or (
            not words.intersection(_ACCESS)
            and not isinstance(parents[-1], tree_decls.InterfaceDecl)
        )
        return outside or self._functional_abstract(node, parents, source)

    def _functional_abstract(
        self,
        node: tree_decls.MethodDecl,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> bool:
        # Say whether a method is an abstract one of a functional
        # interface.
        owner = parents[-1]
        if not isinstance(owner, tree_decls.InterfaceDecl):
            return False
        if _words(node, source).intersection(_NOT_ABSTRACT):
            return False
        return self._is_functional(owner, source)

    def _is_functional(
        self, owner: tree_decls.InterfaceDecl, source: Source
    ) -> bool:
        # Say whether an interface carries the JDK
        # `@FunctionalInterface`.
        if owner.modifiers is None:
            return False
        for note in owner.modifiers.annotations:
            parts = [_text(source, index) for index in note.name.parts]
            if parts[-1] == _FUNCTIONAL and self._jdk_parts(
                parts, jdk.JAVA_LANG, source
            ):
                return True
        return False


RULES: tuple[type[base.Rule], ...] = (Err001, Err002, Err003, Err004)
