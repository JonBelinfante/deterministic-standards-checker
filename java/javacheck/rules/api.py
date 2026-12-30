# python-kind: library
"""The rules of the legacy and risky APIs.

API-001 and API-002 tell a JDK type from a same-named type of the file
with `javacheck.jdk`, which reads the imports and the declarations. The
others look at calls, which the tree keeps as a primary and its links:
`System.exit(1)` is the name `System` and one call link. A finding is at
the first token of the type name or of the call (Java decision Q177).
"""

__all__ = ["Api001", "Api002", "Api003", "Api004", "Api005", "Api006", "RULES"]

from collections.abc import Callable, Collection, Iterator, Sequence
import itertools
from typing import cast, override

from javacheck import jdk, nodes, standard
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax.tree_base import Node, child_nodes
from javacheck.syntax.tree_decls import (
    CompactConstructorDecl,
    CompilationUnit,
    ConstructorDecl,
    FieldDecl,
    Initializer,
    MethodDecl,
    TypeDecl,
)
from javacheck.syntax.tree_exprs import (
    CallLink,
    Cast,
    ClassCreation,
    FieldLink,
    InstanceOf,
    MemberChain,
    MethodReference,
    NameExpression,
    ThisExpression,
    UnqualifiedCall,
)
from javacheck.syntax.tree_stmts import (
    ForEachStatement,
    LocalVariableStatement,
    Resource,
)
from javacheck.syntax.tree_types import (
    ArrayType,
    ClassType,
    Parameter,
    TypePattern,
)

_RUNTIME = "Runtime"
_FINALIZE = "finalize"
_EXEC = "exec"

_UTIL = "java.util"
_LANG = jdk.JAVA_LANG
_LEGACY_PACKAGE = {
    **dict.fromkeys(standard.LEGACY_TYPES, _UTIL),
    "StringBuffer": _LANG,
}
# A type written directly in one of these is not a use API-001 judges.
_NOT_JUDGED_BY_001 = (Cast, InstanceOf, MethodReference)
_METHODS = (MethodDecl, ConstructorDecl, CompactConstructorDecl, Initializer)
type _Seen = tuple[Source, jdk.JdkNames, list[str]]


class _LookupMixin:
    """Remember the JDK names of the file a rule judged last."""

    _seen: _Seen | None = None

    def _names(self, source: Source) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not source:
            unit = source.parsed.unit
            texts = [token.text for token in source.parsed.tokens]
            unit = cast(CompilationUnit, unit)
            seen = (source, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    def _is_jdk_type(
        self, declared: ClassType, wanted: dict[str, str], source: Source
    ) -> bool:
        # Say whether a class type names a JDK type of the wanted names.
        names, texts = self._names(source)
        parts = [texts[segment.name] for segment in declared.segments]
        package = wanted.get(parts[-1])
        if package is None:
            return False
        if len(parts) > 1:
            return jdk.is_qualified_jdk_name(parts, package)
        return names.is_jdk_name(parts[0], package)

    def _prefix(
        self,
        chain: MemberChain,
        wanted: Collection[str],
        package: str,
        source: Source,
    ) -> int | None:
        # Count the links that finish a JDK type written at a chain's
        # start.
        #
        # Returns:
        #     0 for a simple name, the number of dots for a qualified
        #     name, or None when the chain does not start with a wanted
        #     type.
        names, texts = self._names(source)
        root = chain.root
        if not isinstance(root, NameExpression):
            return None
        first = texts[root.name]
        if first in wanted and names.is_jdk_name(first, package):
            return 0
        return _qualified_prefix(chain, first, wanted, package, texts)


def _qualified_prefix(
    chain: MemberChain,
    first: str,
    wanted: Collection[str],
    package: str,
    texts: Sequence[str],
) -> int | None:
    # Count the links of `package.Name` written out at a chain's start.
    package_parts = package.split(".")
    count = len(package_parts)
    links = chain.links[:count]
    if first != package_parts[0] or len(links) < count:
        return None
    if not all(isinstance(link, FieldLink) for link in links):
        return None
    parts = [first] + [texts[cast(FieldLink, item).name] for item in links]
    if parts[:-1] == package_parts and parts[-1] in wanted:
        return count
    return None


def _is_call(
    links: Sequence[Node],
    index: int,
    wanted: Collection[str],
    texts: Sequence[str],
) -> bool:
    # Say whether a link is a call of one of the wanted names.
    if index >= len(links):
        return False
    link = links[index]
    return isinstance(link, CallLink) and texts[link.name] in wanted


def _has_override(method: MethodDecl, texts: Sequence[str]) -> bool:
    # Say whether a method is annotated with `@Override`.
    if method.modifiers is None:
        return False
    return any(
        texts[annotation.name.parts[-1]] == "Override"
        for annotation in method.modifiers.annotations
    )


def _in_override_signature(
    node: Node, parents: tuple[Node, ...], texts: Sequence[str]
) -> bool:
    # Say whether a node is in the signature of an `@Override` method.
    for found in reversed(parents):
        if isinstance(found, MethodDecl):
            outside = found.body is None or node.first < found.body.first
            return outside and _has_override(found, texts)
    return False


def _is_judged_use(parents: tuple[Node, ...]) -> bool:
    # Say whether API-001 judges a type written under these parents.
    for found in reversed(parents):
        if not isinstance(found, ArrayType):
            return not isinstance(found, _NOT_JUDGED_BY_001)
    return True


_OWNERS = (MethodDecl, ConstructorDecl, CompactConstructorDecl)


def _owned(member: Node) -> Iterator[Node]:
    # Walk the nodes a method or constructor holds itself.
    #
    # A lambda belongs to it. A local type and the body of an anonymous
    # class do not: their methods are methods of their own.
    pending = [member]
    while pending:
        item = pending.pop()
        yield item
        if isinstance(item, TypeDecl):
            continue
        below = child_nodes(item)
        if isinstance(item, ClassCreation) and item.body:
            skipped = {id(one) for one in item.body}
            below = tuple(one for one in below if id(one) not in skipped)
        pending.extend(below)


def _owner_of(node: Node, parents: tuple[Node, ...]) -> Node | None:
    # The method or constructor whose signature or body holds a node.
    index = _own_member(node, parents)
    if index is None or not isinstance(parents[index], _OWNERS):
        return None
    return parents[index]


class _ScanMixin:
    """Remember what the methods of the file judged last hold."""

    _scanned: tuple[Source, dict[tuple[int, str], bool]] | None = None

    def _holds(
        self,
        member: Node,
        source: Source,
        key: str,
        found: Callable[[Node], bool],
    ) -> bool:
        # Say whether a node of the member itself satisfies `found`.
        #
        # The answer is kept under the key, for the member, so a member
        # with many uses is read once.
        seen = self._scanned
        if seen is None or seen[0] is not source:
            seen = (source, {})
            self._scanned = seen
        place = (id(member), key)
        if place not in seen[1]:
            seen[1][place] = any(found(item) for item in _owned(member))
        return seen[1][place]


class Api001(_LookupMixin, base.NodeRule):
    """JAV-API-001: no legacy JDK type."""

    rule_id = "JAV-API-001"
    node_types = (ClassType,)

    @override
    def check_node(
        self, node: Node, parents: tuple[Node, ...], source: Source
    ) -> base.Outcome:
        declared = cast(ClassType, node)
        if not self._is_jdk_type(declared, _LEGACY_PACKAGE, source):
            return base.report(())
        if not _is_judged_use(parents):
            return base.report(())
        if _in_override_signature(node, parents, self._names(source)[1]):
            return base.report(())
        detail = "a type of the legacy JDK collections or buffers is used"
        return base.report((base.at_node(source, node, detail),))


_DATE_PACKAGE = dict.fromkeys(standard.DATE_TYPES, _UTIL)


_TO_JAVA_TIME = ("toInstant", "toZonedDateTime")
_FROM_TYPES = ("Date", "GregorianCalendar")


class Api002(_ScanMixin, _LookupMixin, base.NodeRule):
    """JAV-API-002: no `java.util` date or calendar type."""

    rule_id = "JAV-API-002"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (ClassType, NameExpression, MemberChain)

    @override
    def check_node(
        self, node: Node, parents: tuple[Node, ...], source: Source
    ) -> base.Outcome:
        if not self._is_use(node, source):
            return base.report(())
        owner = _owner_of(node, parents)
        if owner is not None and self._converts(owner, source):
            return base.report(())
        detail = "a java.util date or calendar type is used"
        return base.report((base.at_node(source, node, detail),))

    def _converts(self, owner: Node, source: Source) -> bool:
        # Say whether a method converts to or from `java.time`.
        texts = self._names(source)[1]

        def converts(item: Node) -> bool:
            if isinstance(item, UnqualifiedCall):
                return texts[item.name] in _TO_JAVA_TIME
            if not isinstance(item, MemberChain):
                return False
            return any(
                isinstance(link, CallLink) and texts[link.name] in _TO_JAVA_TIME
                for link in item.links
            ) or self._is_from(item, source, texts)

        return self._holds(owner, source, "converts", converts)

    def _is_from(
        self, chain: MemberChain, source: Source, texts: Sequence[str]
    ) -> bool:
        # Say whether a chain starts with `Date.from(` or the like.
        index = self._prefix(chain, _FROM_TYPES, _UTIL, source)
        return index is not None and _is_call(
            chain.links, index, ("from",), texts
        )

    def _is_use(self, node: Node, source: Source) -> bool:
        if isinstance(node, ClassType):
            return self._is_jdk_type(node, _DATE_PACKAGE, source)
        if isinstance(node, NameExpression):
            names, texts = self._names(source)
            name = texts[node.name]
            return name in _DATE_PACKAGE and names.is_jdk_name(name, _UTIL)
        chain = cast(MemberChain, node)
        return bool(self._prefix(chain, _DATE_PACKAGE, _UTIL, source))


def _finalize_calls(node: Node, texts: Sequence[str]) -> int:
    # Count the calls of `finalize` with no arguments a node makes.
    if isinstance(node, UnqualifiedCall):
        return int(texts[node.name] == _FINALIZE and not node.arguments)
    chain = cast(MemberChain, node)
    return sum(
        1
        for link in chain.links
        if isinstance(link, CallLink)
        and texts[link.name] == _FINALIZE
        and not link.arguments
    )


class Api003(base.NodeRule):
    """JAV-API-003: no `finalize()` declared or called."""

    rule_id = "JAV-API-003"
    node_types = (MethodDecl, UnqualifiedCall, MemberChain)

    @override
    def check_node(
        self, node: Node, parents: tuple[Node, ...], source: Source
    ) -> base.Outcome:
        texts = [token.text for token in source.parsed.tokens]
        if isinstance(node, MethodDecl):
            return base.report(self._declaration(node, texts, source))
        detail = "finalize is called"
        count = _finalize_calls(node, texts)
        return base.report([base.at_node(source, node, detail)] * count)

    def _declaration(
        self, node: MethodDecl, texts: Sequence[str], source: Source
    ) -> tuple[base.Finding, ...]:
        if texts[node.name] != _FINALIZE or node.parameters:
            return ()
        detail = "a method named finalize with no parameters is declared"
        token = source.parsed.tokens[node.name]
        return (base.at_token(source, token, detail),)


def _own_member(node: Node, parents: tuple[Node, ...]) -> int | None:
    # The index of the member whose code holds a node, if it has one.
    #
    # A lambda belongs to the member round it. The body of a type, local
    # or anonymous, belongs to that type: a field initialiser of it has
    # no
    # member.
    child = node
    for index in range(len(parents) - 1, -1, -1):
        found = parents[index]
        if isinstance(found, _METHODS):
            return index
        if isinstance(found, TypeDecl):
            return None
        if (
            isinstance(found, ClassCreation)
            and found.body
            and any(child is item for item in found.body)
        ):
            return None
        child = found
    return None


def _is_main_of_application(
    node: Node, parents: tuple[Node, ...], source: Source, texts: Sequence[str]
) -> bool:
    # Say whether a node is in the `main` of the top-level type.
    if source.profile != "application":
        return False
    index = _own_member(node, parents)
    if index != 2:
        return False
    member = parents[index]
    return isinstance(member, MethodDecl) and texts[member.name] == "main"


class Api004(_LookupMixin, base.NodeRule):
    """JAV-API-004: only an application's `main` ends the process."""

    rule_id = "JAV-API-004"
    node_types = (MemberChain,)

    @override
    def check_node(
        self, node: Node, parents: tuple[Node, ...], source: Source
    ) -> base.Outcome:
        chain = cast(MemberChain, node)
        texts = self._names(source)[1]
        if not self._ends_process(chain, source, texts):
            return base.report(())
        if _is_main_of_application(node, parents, source, texts):
            return base.report(())
        detail = (
            "the process is ended outside the main method of an application"
        )
        return base.report((base.at_node(source, node, detail),))

    def _ends_process(
        self, chain: MemberChain, source: Source, texts: Sequence[str]
    ) -> bool:
        index = self._prefix(chain, ("System",), _LANG, source)
        if index is not None:
            return _is_call(chain.links, index, ("exit",), texts)
        index = self._prefix(chain, (_RUNTIME,), _LANG, source)
        if index is None:
            return False
        return _is_call(
            chain.links, index, ("getRuntime",), texts
        ) and _is_call(chain.links, index + 1, ("exit", "halt"), texts)


def _declares_runtime(
    declared: Node | None, names: jdk.JdkNames, texts: Sequence[str]
) -> bool:
    # Say whether a written type is the JDK `Runtime`.
    if not isinstance(declared, ClassType):
        return False
    parts = [texts[segment.name] for segment in declared.segments]
    if parts[-1] != _RUNTIME:
        return False
    if len(parts) > 1:
        return jdk.is_qualified_jdk_name(parts, _LANG)
    return names.is_jdk_name(_RUNTIME, _LANG)


def _declared_variables(node: Node) -> tuple[tuple[Node | None, int], ...]:
    # The written type and the name token of each variable a node
    # declares.
    if isinstance(node, (FieldDecl, LocalVariableStatement)):
        return tuple(
            (node.type, item.name)
            for item in node.declarators
            if item.dimensions == 0
        )
    if _declares_one_variable(node):
        return ((getattr(node, "type"), getattr(node, "name")),)
    return ()


def _declares_one_variable(node: Node) -> bool:
    # Say whether a node declares one variable with no array brackets.
    if isinstance(node, Parameter):
        return node.dimensions == 0
    if isinstance(node, Resource):
        return node.name is not None
    return isinstance(node, (ForEachStatement, TypePattern))


class Api005(_LookupMixin, base.NodeRule):
    """JAV-API-005: no `exec` on the `Runtime`."""

    rule_id = "JAV-API-005"
    node_types = (MemberChain,)
    _variables: tuple[Source, frozenset[str]] | None = None

    @override
    def check_node(
        self, node: Node, parents: tuple[Node, ...], source: Source
    ) -> base.Outcome:
        chain = cast(MemberChain, node)
        if not self._is_exec(chain, source):
            return base.report(())
        detail = "exec is called on the runtime of the process"
        return base.report((base.at_node(source, node, detail),))

    def _runtime_variables(self, source: Source) -> frozenset[str]:
        # The names of the variables the file declares as `Runtime`.
        seen = self._variables
        if seen is None or seen[0] is not source:
            names, texts = self._names(source)
            unit = source.parsed.unit
            unit = cast(CompilationUnit, unit)
            declarations = itertools.chain.from_iterable(
                _declared_variables(item) for item in nodes.below(unit)
            )
            found = frozenset(
                texts[name]
                for declared, name in declarations
                if _declares_runtime(declared, names, texts)
            )
            seen = (source, found)
            self._variables = seen
        return seen[1]

    def _is_exec(self, chain: MemberChain, source: Source) -> bool:
        texts = self._names(source)[1]
        index = self._prefix(chain, (_RUNTIME,), _LANG, source)
        if index is not None:
            return _is_call(chain.links, index, ("getRuntime",), texts) and (
                _is_call(chain.links, index + 1, (_EXEC,), texts)
            )
        variables = self._runtime_variables(source)
        root = chain.root
        links = chain.links
        if isinstance(root, NameExpression):
            return texts[root.name] in variables and _is_call(
                links, 0, (_EXEC,), texts
            )
        if isinstance(root, ThisExpression):
            field = links[0]
            return (
                isinstance(field, FieldLink)
                and texts[field.name] in variables
                and _is_call(links, 1, (_EXEC,), texts)
            )
        return False


_RECORD_COMPONENTS = "getRecordComponents"


def _is_named_call(item: Node, name: str, texts: Sequence[str]) -> bool:
    # Say whether a node is a call of a name with no arguments, with or
    # without a receiver.
    if isinstance(item, UnqualifiedCall):
        return texts[item.name] == name and not item.arguments
    if not isinstance(item, MemberChain):
        return False
    return any(
        isinstance(link, CallLink)
        and texts[link.name] == name
        and not link.arguments
        for link in item.links
    )


class Api006(_ScanMixin, base.NodeRule):
    """JAV-API-006: no `setAccessible` or `trySetAccessible` call."""

    rule_id = "JAV-API-006"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (UnqualifiedCall, MemberChain)

    @override
    def check_node(
        self, node: Node, parents: tuple[Node, ...], source: Source
    ) -> base.Outcome:
        texts = [token.text for token in source.parsed.tokens]
        wanted = ("setAccessible", "trySetAccessible")
        if isinstance(node, UnqualifiedCall):
            count = int(texts[node.name] in wanted)
        else:
            chain = cast(MemberChain, node)
            count = sum(
                _is_call(chain.links, index, wanted, texts)
                for index, _ in enumerate(chain.links)
            )
        owner = _owner_of(node, parents) if count else None
        if owner is not None and self._holds(
            owner,
            source,
            _RECORD_COMPONENTS,
            lambda item: _is_named_call(item, _RECORD_COMPONENTS, texts),
        ):
            return base.report(())
        detail = "a method that skips the access checks is called"
        return base.report([base.at_node(source, node, detail)] * count)


RULES: tuple[type[base.Rule], ...] = (
    Api001,
    Api002,
    Api003,
    Api004,
    Api005,
    Api006,
)
