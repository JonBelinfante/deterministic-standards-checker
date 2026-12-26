# python-kind: library
"""The rules about threads and locks.

CONC-001 is reported at the first name of the `Thread` type, after `new`
or after `extends`, once for each use (Java decision Q188). A thread that
is the argument of `Runtime.getRuntime().addShutdownHook`, and a class of
the file that such a call creates with `new`, are not judged, and nor is a
creation in a method named `newThread`. CONC-002 is reported at the name
of a method that has the modifiers `public` and `synchronized` (Java
decision Q189). The details name the shape and never print a value of the
file.
"""

__all__ = [
    "Conc001",
    "Conc002",
    "RULES",
]

from collections.abc import Sequence
from typing import cast, override

from javacheck import jdk, nodes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree

_THREAD = "Thread"
_HOOK = "addShutdownHook"
_FACTORY = "newThread"
_METHODS = (
    tree.MethodDecl,
    tree.ConstructorDecl,
    tree.CompactConstructorDecl,
    tree.Initializer,
)


def _is_thread(
    declared: tree.Node | None, texts: Sequence[str], names: jdk.JdkNames
) -> bool:
    """Say whether a type is the JDK class `java.lang.Thread`."""
    if not isinstance(declared, tree.ClassType):
        return False
    parts = [texts[segment.name] for segment in declared.segments]
    if parts[-1] != _THREAD:
        return False
    if len(parts) > 1:
        return jdk.is_qualified_jdk_name(parts, jdk.JAVA_LANG)
    return names.is_jdk_name(_THREAD, jdk.JAVA_LANG)


def _is_runtime_hook(
    chain: tree.MemberChain, texts: Sequence[str], names: jdk.JdkNames
) -> bool:
    """Say whether a chain is `Runtime.getRuntime().addShutdownHook(...)`."""
    links = chain.links
    last = links[-1]
    if len(links) < 2 or not isinstance(last, tree.CallLink):
        return False
    middle = links[-2]
    if texts[last.name] != _HOOK or not isinstance(middle, tree.CallLink):
        return False
    if texts[middle.name] != "getRuntime" or middle.arguments:
        return False
    return _is_runtime(chain.root, links[:-2], texts, names)


def _is_runtime(
    root: tree.Node,
    links: Sequence[tree.Node],
    texts: Sequence[str],
    names: jdk.JdkNames,
) -> bool:
    """Say whether a name and its dots are the JDK class `Runtime`."""
    if not isinstance(root, tree.NameExpression):
        return False
    if not all(isinstance(link, tree.FieldLink) for link in links):
        return False
    parts = [texts[root.name]]
    parts.extend(texts[cast("tree.FieldLink", link).name] for link in links)
    if parts[-1] != "Runtime":
        return False
    if len(parts) > 1:
        return jdk.is_qualified_jdk_name(parts, jdk.JAVA_LANG)
    return names.is_jdk_name("Runtime", jdk.JAVA_LANG)


def _is_boundary(scope: tree.Node, creation: tree.Node) -> bool:
    """Say whether a node holds a method or a class body round a creation."""
    if isinstance(scope, (*_METHODS, tree.TypeDecl)):
        return True
    if not isinstance(scope, tree.ClassCreation) or not scope.body:
        return False
    return creation.first >= scope.body[0].first


def _in_factory(
    creation: tree.Node, parents: tuple[tree.Node, ...], texts: Sequence[str]
) -> bool:
    """Say whether the nearest method round a creation is `newThread`."""
    for scope in reversed(parents):
        if _is_boundary(scope, creation):
            return isinstance(scope, tree.MethodDecl) and texts[scope.name] == _FACTORY
    return False


class _Facts:
    """What a file says about its threads, made once for each file."""

    def __init__(self, source: Source) -> None:
        unit = source.parsed.unit
        assert unit is not None
        self.texts = [token.text for token in source.parsed.tokens]
        self.names = jdk.JdkNames(unit, self.texts)
        self.exempt: set[int] = set()
        self.hook_classes: set[str] = set()
        for found in nodes.below(unit):
            if isinstance(found, tree.MemberChain) and _is_runtime_hook(
                found, self.texts, self.names
            ):
                self._note(cast("tree.CallLink", found.links[-1]))

    def _note(self, call: tree.CallLink) -> None:
        """Remember what a shutdown hook call passes."""
        for argument in call.arguments:
            if not isinstance(argument, tree.ClassCreation):
                continue
            if _is_thread(argument.type, self.texts, self.names):
                self.exempt.add(argument.first)
            elif isinstance(argument.type, tree.ClassType) and argument.body is None:
                segments = argument.type.segments
                if len(segments) == 1:
                    self.hook_classes.add(self.texts[segments[0].name])


def _first_name(declared: tree.Node) -> int:
    """Give the token of the first name of a class type."""
    return cast("tree.ClassType", declared).segments[0].name


class Conc001(base.TreeRule):
    """JAV-CONC-001: no `new Thread(...)` and no class that extends `Thread`."""

    rule_id = "JAV-CONC-001"
    profiles = (base.APPLICATION, base.LIBRARY)

    @override
    def check_tree(
        self, unit: tree.CompilationUnit, source: Source
    ) -> base.Outcome:
        facts = _Facts(source)
        found: list[base.Finding] = []
        for node, parents in nodes.walk(unit):
            if isinstance(node, tree.ClassCreation):
                found.extend(self._creation(node, parents, facts, source))
            elif isinstance(node, tree.ClassDecl):
                found.extend(self._extends(node, facts, source))
        found.sort(key=lambda item: (item.line, item.column))
        return base.report(found)

    def _creation(
        self,
        node: tree.ClassCreation,
        parents: tuple[tree.Node, ...],
        facts: _Facts,
        source: Source,
    ) -> list[base.Finding]:
        """Judge one creation."""
        if isinstance(parents[-1], tree.NewLink):
            return []
        if not _is_thread(node.type, facts.texts, facts.names):
            return []
        if node.first in facts.exempt or _in_factory(node, parents, facts.texts):
            return []
        token = source.parsed.tokens[_first_name(node.type)]
        return [base.at_token(source, token, "a thread is created with new")]

    def _extends(
        self, node: tree.ClassDecl, facts: _Facts, source: Source
    ) -> list[base.Finding]:
        """Judge the superclass of one class."""
        if not _is_thread(node.extends, facts.texts, facts.names):
            return []
        if facts.texts[node.name] in facts.hook_classes:
            return []
        token = source.parsed.tokens[_first_name(cast("tree.Node", node.extends))]
        return [base.at_token(source, token, "a class extends Thread")]


class Conc002(base.NodeRule):
    """JAV-CONC-002: a public method is not declared synchronized."""

    rule_id = "JAV-CONC-002"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        method = cast("tree.MethodDecl", node)
        tokens = source.parsed.tokens
        words = (
            set()
            if method.modifiers is None
            else {tokens[word].text for word in method.modifiers.words}
        )
        if "public" not in words or "synchronized" not in words:
            return base.report(())
        detail = "a public method is declared synchronized"
        return base.report((base.at_token(source, tokens[method.name], detail),))


RULES: tuple[type[base.Rule], ...] = (
    Conc001,
    Conc002,
)
