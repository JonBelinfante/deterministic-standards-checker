# python-kind: library
"""The rules about threads and locks.

CONC-001 is reported at the first name of the `Thread` type, after `new`
or after `extends`, once for each use (Java decision Q188). A thread
that is the argument of `Runtime.getRuntime().addShutdownHook`, and a
class of the file that such a call creates with `new`, are not judged,
and nor is a creation in a method named `newThread`. CONC-002 is
reported at the name of a method that has the modifiers `public` and
`synchronized` (Java decision Q189). The details name the shape and
never print a value of the file.
"""

__all__ = ["Conc001", "Conc002", "Conc003", "Conc004", "RULES"]

from collections.abc import Sequence
import itertools
from typing import cast
from typing import override

from javacheck import jdk, nodes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)
from javacheck.syntax.tokens import Token

_SECOND_LAST = -2

_THREAD = "Thread"
_HOOK = "addShutdownHook"
_FACTORY = "newThread"
_METHODS = (
    tree_decls.MethodDecl,
    tree_decls.ConstructorDecl,
    tree_decls.CompactConstructorDecl,
    tree_decls.Initializer,
)


def _is_thread(
    declared: tree_base.Node | None, texts: Sequence[str], names: jdk.JdkNames
) -> bool:
    # Say whether a type is the JDK class `java.lang.Thread`.
    if not isinstance(declared, tree_types.ClassType):
        return False
    parts = [texts[segment.name] for segment in declared.segments]
    if parts[-1] != _THREAD:
        return False
    if len(parts) > 1:
        return jdk.is_qualified_jdk_name(parts, jdk.JAVA_LANG)
    return names.is_jdk_name(_THREAD, jdk.JAVA_LANG)


def _is_runtime_hook(
    chain: tree_exprs.MemberChain, texts: Sequence[str], names: jdk.JdkNames
) -> bool:
    # Say whether a chain is
    # `Runtime.getRuntime().addShutdownHook(...)`.
    links = chain.links
    last = links[-1]
    if len(links) < 2 or not isinstance(last, tree_exprs.CallLink):
        return False
    middle = links[_SECOND_LAST]
    if texts[last.name] != _HOOK or not isinstance(
        middle, tree_exprs.CallLink
    ):
        return False
    if texts[middle.name] != "getRuntime" or middle.arguments:
        return False
    return _is_runtime(chain.root, links[:-2], texts, names)


def _is_runtime(
    root: tree_base.Node,
    links: Sequence[tree_base.Node],
    texts: Sequence[str],
    names: jdk.JdkNames,
) -> bool:
    # Say whether a name and its dots are the JDK class `Runtime`.
    if not isinstance(root, tree_exprs.NameExpression) or not all(
        isinstance(link, tree_exprs.FieldLink) for link in links
    ):
        return False
    parts = [texts[root.name]]
    parts.extend(
        texts[cast(tree_exprs.FieldLink, link).name] for link in links
    )
    if parts[-1] != "Runtime":
        return False
    if len(parts) > 1:
        return jdk.is_qualified_jdk_name(parts, jdk.JAVA_LANG)
    return names.is_jdk_name("Runtime", jdk.JAVA_LANG)


def _is_boundary(scope: tree_base.Node, creation: tree_base.Node) -> bool:
    # Say whether a node holds a method or a class body round a
    # creation.
    if isinstance(scope, (*_METHODS, tree_decls.TypeDecl)):
        return True
    if not isinstance(scope, tree_exprs.ClassCreation) or not scope.body:
        return False
    return creation.first >= scope.body[0].first


def _in_factory(
    creation: tree_base.Node,
    parents: tuple[tree_base.Node, ...],
    texts: Sequence[str],
) -> bool:
    # Say whether the nearest method round a creation is `newThread`.
    for scope in reversed(parents):
        if _is_boundary(scope, creation):
            return (
                isinstance(scope, tree_decls.MethodDecl)
                and texts[scope.name] == _FACTORY
            )
    return False


class _Facts:
    """What a file says about its threads, made once for each file.

    Attributes:
        texts: The text of each token of the file.
        names: The JDK names the file's imports and package give.
        exempt: The first tokens of the threads that a shutdown hook
            call is given.
        hook_classes: The simple names of the classes that a shutdown
            hook call creates with no body.
    """

    def __init__(self, source: Source) -> None:
        unit = source.parsed.unit
        unit = cast(tree_decls.CompilationUnit, unit)
        self.texts = [token.text for token in source.parsed.tokens]
        self.names = jdk.JdkNames(unit, self.texts)
        self.exempt: set[int] = set()
        self.hook_classes: set[str] = set()
        for found in nodes.below(unit):
            if isinstance(found, tree_exprs.MemberChain) and _is_runtime_hook(
                found, self.texts, self.names
            ):
                self._note(cast(tree_exprs.CallLink, found.links[-1]))

    def _note(self, call: tree_exprs.CallLink) -> None:
        # Remember what a shutdown hook call passes.
        for argument in call.arguments:
            if not isinstance(argument, tree_exprs.ClassCreation):
                continue
            if _is_thread(argument.type, self.texts, self.names):
                self.exempt.add(argument.first)
            elif (
                isinstance(argument.type, tree_types.ClassType)
                and argument.body is None
            ):
                segments = argument.type.segments
                if len(segments) == 1:
                    self.hook_classes.add(self.texts[segments[0].name])


_FORMAT = "SimpleDateFormat"
_FORMAT_PACKAGE = "java.text"
_FORMAT_DETAIL = "a static field holds a SimpleDateFormat"
_WAIT = "wait"
_LOOPS = (tree_stmts.WhileStatement, tree_stmts.DoStatement)
_SCOPES = (*_METHODS, tree_decls.TypeDecl, tree_exprs.Lambda)


def _is_format(
    declared: tree_base.Node | None, texts: Sequence[str], names: jdk.JdkNames
) -> bool:
    # Say whether a type is the JDK class `java.text.SimpleDateFormat`.
    if not isinstance(declared, tree_types.ClassType):
        return False
    parts = [texts[segment.name] for segment in declared.segments]
    if parts[-1] != _FORMAT:
        return False
    if len(parts) > 1:
        return jdk.is_qualified_jdk_name(parts, _FORMAT_PACKAGE)
    return names.is_jdk_name(_FORMAT, _FORMAT_PACKAGE)


def _creates_format(
    initial: tree_base.Node | None, texts: Sequence[str], names: jdk.JdkNames
) -> bool:
    # Say whether an initialiser is a plain `new SimpleDateFormat` call.
    return (
        isinstance(initial, tree_exprs.ClassCreation)
        and initial.body is None
        and texts[initial.first - 1] != "("
        and _is_format(initial.type, texts, names)
    )


def _is_static_field(
    field: tree_decls.FieldDecl, owner: tree_base.Node, tokens: Sequence[Token]
) -> bool:
    # Say whether a field is static, by its modifier or by its
    # interface.
    if isinstance(
        owner, (tree_decls.InterfaceDecl, tree_decls.AnnotationTypeDecl)
    ):
        return True
    if field.modifiers is None:
        return False
    return any(tokens[word].text == "static" for word in field.modifiers.words)


def _wait_calls(node: tree_base.Node, texts: Sequence[str]) -> int:
    # Count the calls named `wait` with up to two arguments in a node.
    if isinstance(node, tree_exprs.UnqualifiedCall):
        calls: Sequence[tree_base.Node] = (node,)
    else:
        calls = cast(tree_exprs.MemberChain, node).links
    return sum(
        1
        for call in calls
        if isinstance(call, (tree_exprs.UnqualifiedCall, tree_exprs.CallLink))
        and texts[call.name] == _WAIT
        and len(call.arguments) <= 2
    )


def _holds(scope: tree_base.Node, node: tree_base.Node) -> bool:
    # Say whether a node is in the body of a loop or of a class
    # creation.
    if isinstance(scope, (tree_stmts.WhileStatement, tree_stmts.DoStatement)):
        return scope.body.first <= node.first <= scope.body.last
    body = cast(tree_exprs.ClassCreation, scope).body
    return bool(body) and node.first >= body[0].first


def _in_loop(
    node: tree_base.Node, parents: tuple[tree_base.Node, ...]
) -> bool:
    # Say whether a node is in a loop body inside its nearest method.
    inside = itertools.takewhile(
        lambda scope: not _stops(scope, node), reversed(parents)
    )
    return any(
        isinstance(scope, _LOOPS) and _holds(scope, node) for scope in inside
    )


def _stops(scope: tree_base.Node, node: tree_base.Node) -> bool:
    # Say whether a scope cuts a node off from the loops round it.
    if isinstance(scope, _SCOPES):
        return True
    return isinstance(scope, tree_exprs.ClassCreation) and _holds(scope, node)


def _first_name(declared: tree_base.Node) -> int:
    # Give the token of the first name of a class type.
    return cast(tree_types.ClassType, declared).segments[0].name


class Conc001(base.TreeRule):
    """JAV-CONC-001: no `new Thread(...)`, no `extends Thread`."""

    rule_id = "JAV-CONC-001"
    profiles = (base.APPLICATION, base.LIBRARY)

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        facts = _Facts(source)
        found: list[base.Finding] = []
        for node, parents in nodes.walk(unit):
            if isinstance(node, tree_exprs.ClassCreation):
                found.extend(self._creation(node, parents, facts, source))
            elif isinstance(node, tree_decls.ClassDecl):
                found.extend(self._extends(node, facts, source))
        found.sort(key=lambda item: (item.line, item.column))
        return base.report(found)

    def _creation(
        self,
        node: tree_exprs.ClassCreation,
        parents: tuple[tree_base.Node, ...],
        facts: _Facts,
        source: Source,
    ) -> list[base.Finding]:
        # Judge one creation.
        if isinstance(parents[-1], tree_exprs.NewLink):
            return []
        if not _is_thread(node.type, facts.texts, facts.names):
            return []
        if node.first in facts.exempt or _in_factory(
            node, parents, facts.texts
        ):
            return []
        token = source.parsed.tokens[_first_name(node.type)]
        return [base.at_token(source, token, "a thread is created with new")]

    def _extends(
        self, node: tree_decls.ClassDecl, facts: _Facts, source: Source
    ) -> list[base.Finding]:
        # Judge the superclass of one class.
        if not _is_thread(node.extends, facts.texts, facts.names):
            return []
        if facts.texts[node.name] in facts.hook_classes:
            return []
        token = source.parsed.tokens[
            _first_name(cast(tree_base.Node, node.extends))
        ]
        return [base.at_token(source, token, "a class extends Thread")]


class Conc002(base.NodeRule):
    """JAV-CONC-002: a public method is not declared synchronized."""

    rule_id = "JAV-CONC-002"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        method = cast(tree_decls.MethodDecl, node)
        tokens = source.parsed.tokens
        words = (
            set()
            if method.modifiers is None
            else {tokens[word].text for word in method.modifiers.words}
        )
        if "public" not in words or "synchronized" not in words:
            return base.report(())
        detail = "a public method is declared synchronized"
        return base.report(
            (base.at_token(source, tokens[method.name], detail),)
        )


class Conc003(base.NodeRule):
    """JAV-CONC-003: no static field of the type `SimpleDateFormat`."""

    rule_id = "JAV-CONC-003"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.FieldDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        field = cast(tree_decls.FieldDecl, node)
        tokens = source.parsed.tokens
        if not _is_static_field(field, parents[-1], tokens):
            return base.report(())
        unit = source.parsed.unit
        unit = cast(tree_decls.CompilationUnit, unit)
        texts = [token.text for token in tokens]
        names = jdk.JdkNames(unit, texts)
        typed = _is_format(field.type, texts, names)
        found = [
            base.at_token(source, tokens[item.name], _FORMAT_DETAIL)
            for item in field.declarators
            if typed or _creates_format(item.initializer, texts, names)
        ]
        return base.report(found)


class Conc004(base.NodeRule):
    """JAV-CONC-004: a call of `wait` is inside the body of a loop."""

    rule_id = "JAV-CONC-004"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_exprs.UnqualifiedCall, tree_exprs.MemberChain)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        texts = [token.text for token in source.parsed.tokens]
        count = _wait_calls(node, texts)
        if not count or _in_loop(node, parents):
            return base.report(())
        token = source.parsed.tokens[node.first]
        detail = "a call of wait is outside the body of a loop"
        return base.report([base.at_token(source, token, detail)] * count)


RULES: tuple[type[base.Rule], ...] = (Conc001, Conc002, Conc003, Conc004)
