# python-kind: library
"""The shared parts of the rules of the legacy and risky APIs.

The JDK-name lookup, the check of a call link and the check of an
`@Override` signature, which `javacheck/rules/api.py` uses.
"""

__all__ = [
    "Judged",
    "LookupMixin",
    "has_override",
    "in_override_signature",
    "is_call",
]

from collections.abc import Collection, Sequence
from typing import Protocol, cast

from javacheck import jdk
from javacheck.syntax import parse
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import CompilationUnit, MethodDecl
from javacheck.syntax.tree_exprs import (
    CallLink,
    FieldLink,
    MemberChain,
    NameExpression,
)
from javacheck.syntax.tree_types import ClassType


class Judged(Protocol):
    """A file that has been read and parsed."""

    parsed: parse.Parsed


type _Seen = tuple[Judged, jdk.JdkNames, list[str]]


class LookupMixin:
    """Remember the JDK names of the file a rule judged last."""

    _seen: _Seen | None = None

    def _names(self, source: Judged) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not source:
            unit = source.parsed.unit
            texts = [token.text for token in source.parsed.tokens]
            unit = cast(CompilationUnit, unit)
            seen = (source, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    def _is_jdk_type(
        self, declared: ClassType, wanted: dict[str, str], source: Judged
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
        source: Judged,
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


def is_call(
    links: Sequence[Node],
    index: int,
    wanted: Collection[str],
    texts: Sequence[str],
) -> bool:
    """Say whether a link is a call of one of the wanted names.

    Args:
        links: The links of a chain.
        index: The place of the link to read.
        wanted: The names of the calls that count.
        texts: The text of each token of the file.

    Returns:
        True when the link is a call of a wanted name.
    """
    if index >= len(links):
        return False
    link = links[index]
    return isinstance(link, CallLink) and texts[link.name] in wanted


def has_override(method: MethodDecl, texts: Sequence[str]) -> bool:
    """Say whether a method is annotated with `@Override`.

    Args:
        method: The method declaration.
        texts: The text of each token of the file.

    Returns:
        True when the method has the annotation.
    """
    if method.modifiers is None:
        return False
    return any(
        texts[annotation.name.parts[-1]] == "Override"
        for annotation in method.modifiers.annotations
    )


def in_override_signature(
    node: Node, parents: tuple[Node, ...], texts: Sequence[str]
) -> bool:
    """Say whether a node is in the signature of an `@Override` method.

    Args:
        node: The node to place.
        parents: The nodes that hold it, outermost first.
        texts: The text of each token of the file.

    Returns:
        True when the node is in the signature of such a method.
    """
    for found in reversed(parents):
        if isinstance(found, MethodDecl):
            outside = found.body is None or node.first < found.body.first
            return outside and has_override(found, texts)
    return False
