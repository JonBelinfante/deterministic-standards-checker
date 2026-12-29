# python-kind: library
"""Whether a type or a name written in an expression is a JDK type.

The imports and declarations of a file say what a simple name is (see
`javacheck.jdk`). This module applies that to the places a type is
written: a class type, and the start of a chain of calls such as
`System.out.println(x)`, which the tree keeps as a name and its links.
The module judges nothing: a rule says which names and which package it
expects.
"""

__all__ = ["JdkUse", "JdkUseCacheMixin"]

from collections.abc import Collection, Mapping, Sequence
from typing import cast

from javacheck import jdk
from javacheck.syntax import tree_decls, tree_exprs, tree_types
from javacheck.syntax.parse import Parsed


class JdkUse:
    """The JDK names of one file, ready to be asked about written types.

    Args:
        unit: The compilation unit of the file.
        texts: The text of each token, by token index.

    Attributes:
        texts: The text of each token, by token index.
    """

    def __init__(
        self, unit: tree_decls.CompilationUnit, texts: Sequence[str]
    ) -> None:
        self.texts = texts
        self._names = jdk.JdkNames(unit, texts)

    def is_jdk_type(
        self, declared: tree_types.ClassType, wanted: Mapping[str, str]
    ) -> bool:
        """Say whether a written class type is a wanted JDK type.

        Args:
            declared: The class type.
            wanted: The package of each type name that is wanted.

        Returns:
            True when the last name is wanted and, written simply, is a
            JDK name of its package, or, written in full, is that
            package and the name.
        """
        parts = [self.texts[segment.name] for segment in declared.segments]
        package = wanted.get(parts[-1])
        if package is None:
            return False
        if len(parts) > 1:
            return jdk.is_qualified_jdk_name(parts, package)
        return self._names.is_jdk_name(parts[0], package)

    def prefix(
        self,
        chain: tree_exprs.MemberChain,
        wanted: Collection[str],
        package: str,
    ) -> int | None:
        """Count the links that finish a JDK type from a chain start.

        Args:
            chain: The chain.
            wanted: The simple names of the types that are wanted.
            package: The package of them.

        Returns:
            0 for a simple name, the number of dots for a qualified
            name, or None when the chain does not start with a wanted
            type.
        """
        root = chain.root
        if not isinstance(root, tree_exprs.NameExpression):
            return None
        first = self.texts[root.name]
        if first in wanted and self._names.is_jdk_name(first, package):
            return 0
        return self._qualified(chain, first, wanted, package)

    def _qualified(
        self,
        chain: tree_exprs.MemberChain,
        first: str,
        wanted: Collection[str],
        package: str,
    ) -> int | None:
        package_parts = package.split(".")
        count = len(package_parts)
        links = chain.links[:count]
        if first != package_parts[0] or len(links) < count:
            return None
        if not all(isinstance(link, tree_exprs.FieldLink) for link in links):
            return None
        names = [
            self.texts[cast(tree_exprs.FieldLink, item).name] for item in links
        ]
        if [first, *names[:-1]] == package_parts and names[-1] in wanted:
            return count
        return None


class JdkUseCacheMixin:
    """Remember the `JdkUse` of the file a rule judged last."""

    _seen: tuple[Parsed, JdkUse] | None = None

    def _use(self, parsed: Parsed) -> JdkUse:
        seen = self._seen
        if seen is None or seen[0] is not parsed:
            unit = cast(tree_decls.CompilationUnit, parsed.unit)
            texts = [token.text for token in parsed.tokens]
            seen = (parsed, JdkUse(unit, texts))
            self._seen = seen
        return seen[1]
