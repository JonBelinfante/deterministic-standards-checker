# python-kind: library
"""The rules of how types are written: declared, raw, repeated.

TYPE-001 and TYPE-002 tell a JDK collection from a same-file class of
the same name with `javacheck.jdk`, which reads the imports and the
declarations of the file. A finding is at the first token of the type
name (a qualified name at its first part), at the `new` for TYPE-003 and
at the first `[` after the name for TYPE-004 (Java decision Q132).
"""

__all__ = ["RULES", "Type001", "Type002", "Type003", "Type004"]

from typing import cast, override

from javacheck import jdk
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree

_UTIL = "java.util"
_CONCRETE = dict.fromkeys(
    (
        "ArrayList",
        "LinkedList",
        "HashMap",
        "LinkedHashMap",
        "TreeMap",
        "HashSet",
        "LinkedHashSet",
        "TreeSet",
        "ArrayDeque",
        "PriorityQueue",
    ),
    _UTIL,
)
_GENERIC_PACKAGE = {
    **dict.fromkeys(
        (
            "Collection",
            "List",
            "Set",
            "Map",
            "Queue",
            "Deque",
            "Iterator",
            "Optional",
            "Comparator",
            "ArrayList",
            "HashMap",
            "HashSet",
        ),
        _UTIL,
    ),
    **dict.fromkeys(("Iterable", "Comparable", "Class"), jdk.JAVA_LANG),
}
# A type written inside one of these is part of a bigger type.
_TYPE_PARTS = (tree.TypeSegment, tree.ClassType, tree.ArrayType, tree.Wildcard)
# A type written directly in one of these is not judged by TYPE-002.
_NOT_DECLARED = (
    tree.Cast,
    tree.InstanceOf,
    tree.TypePattern,
    tree.RecordPattern,
    tree.MethodReference,
)
type _Seen = tuple[Source, jdk.JdkNames, list[str]]


class _LookupMixin:
    """Remember the JDK names of the file a rule judged last."""

    _seen: _Seen | None = None

    def _names(self, source: Source) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not source:
            unit = source.parsed.unit
            texts = [token.text for token in source.parsed.tokens]
            unit = cast(tree.CompilationUnit, unit)
            seen = (source, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    def _is_jdk(
        self, declared: tree.ClassType, wanted: dict[str, str], source: Source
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


def _element(declared: tree.Node | None) -> tree.Node | None:
    # The element type of an array type, or the type itself.
    if isinstance(declared, tree.ArrayType):
        return declared.element
    return declared


def _declared_type(node: tree.Node) -> tree.Node | None:
    # The type of a field, a parameter or a return value.
    if isinstance(node, tree.MethodDecl):
        return node.return_type
    return getattr(node, "type", None)


class Type001(_LookupMixin, base.NodeRule):
    """JAV-TYPE-001: declare an interface, not a concrete collection."""

    rule_id = "JAV-TYPE-001"
    node_types = (tree.FieldDecl, tree.MethodDecl, tree.Parameter)

    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        declared = _element(_declared_type(node))
        if not isinstance(declared, tree.ClassType):
            return base.report(())
        if not self._is_jdk(declared, _CONCRETE, source):
            return base.report(())
        detail = "a declared type names a concrete collection"
        return base.report((base.at_node(source, declared, detail),))


def _is_judged_context(parents: tuple[tree.Node, ...]) -> bool:
    # Say whether a class type is written where TYPE-002 judges it.
    # The compilation unit is a parent of every type, and is not a part.
    outer = next(
        parent
        for parent in reversed(parents)
        if not isinstance(parent, _TYPE_PARTS)
    )
    return not isinstance(outer, _NOT_DECLARED)


class Type002(_LookupMixin, base.NodeRule):
    """JAV-TYPE-002: write no raw type."""

    rule_id = "JAV-TYPE-002"
    node_types = (tree.ClassType,)

    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        declared = cast(tree.ClassType, node)
        if declared.segments[-1].arguments is not None:
            return base.report(())
        if not _is_judged_context(parents):
            return base.report(())
        if not self._is_jdk(declared, _GENERIC_PACKAGE, source):
            return base.report(())
        detail = "a generic type is written without type arguments"
        return base.report((base.at_node(source, declared, detail),))


def _has_arguments(declared: tree.Node | None) -> bool:
    # Say whether a class type is written with type arguments.
    if not isinstance(declared, tree.ClassType):
        return False
    return any(segment.arguments for segment in declared.segments)


def _repeating(initializer: tree.Node | None) -> bool:
    # Say whether an initialiser is a new with explicit type arguments.
    return (
        isinstance(initializer, tree.ClassCreation)
        and initializer.body is None
        and _has_arguments(initializer.type)
    )


def _initializers(node: tree.Node) -> tuple[tree.Node | None, ...]:
    # The initialisers of the variables a declaration declares.
    if isinstance(node, tree.Resource):
        return (node.value,) if node.name is not None else ()
    declarators = getattr(node, "declarators", ())
    return tuple(item.initializer for item in declarators)


class Type003(base.NodeRule):
    """JAV-TYPE-003: a `new` for a declared type uses the diamond."""

    rule_id = "JAV-TYPE-003"
    node_types = (tree.FieldDecl, tree.LocalVariableStatement, tree.Resource)

    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        if not _has_arguments(getattr(node, "type", None)):
            return base.report(())
        detail = "a new repeats the type arguments of the declared type"
        return base.report(
            base.at_node(source, value, detail)
            for value in _initializers(node)
            if value is not None and _repeating(value)
        )


def _next_bracket(
    source: Source, start: int, stop: int
) -> base.Finding | None:
    # The finding at the first `[` from one token up to another, if any.
    tokens = source.parsed.tokens
    for index in range(start, min(stop, len(tokens) - 1) + 1):
        if tokens[index].text == "[":
            detail = "the brackets of an array are after the name"
            return base.at_token(source, tokens[index], detail)
    return None


def _after_parameters(node: tree.MethodDecl) -> int:
    # The index of the token that closes the parameter list.
    if node.parameters:
        return node.parameters[-1].last + 1
    return node.name + 2


def _bracket_finding(node: tree.Node, source: Source) -> base.Finding | None:
    # The finding for the brackets after the name of one declaration.
    if isinstance(node, tree.ForEachStatement):
        return _next_bracket(source, node.name + 1, node.name + 1)
    if getattr(node, "dimensions", 0) == 0:
        return None
    if isinstance(node, tree.MethodDecl):
        return _next_bracket(source, _after_parameters(node), node.last)
    return _next_bracket(source, getattr(node, "name") + 1, node.last)


class Type004(base.NodeRule):
    """JAV-TYPE-004: the brackets of an array belong to the type."""

    rule_id = "JAV-TYPE-004"
    node_types = (
        tree.VariableDeclarator,
        tree.Parameter,
        tree.MethodDecl,
        tree.ForEachStatement,
    )

    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        finding = _bracket_finding(node, source)
        return base.report(() if finding is None else (finding,))


RULES: tuple[type[base.Rule], ...] = (Type001, Type002, Type003, Type004)
