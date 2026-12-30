# python-kind: library
"""Whether a class type of a file is a JDK type of `java.util`.

A rule that names JDK types holds a pinned list of simple names. This
module asks the file's imports and declarations (`javacheck.jdk`)
whether a written type is one of them, as the standard's Definitions
say. It judges nothing.
"""

__all__ = ["JdkLookupMixin", "class_type_of"]

from javacheck import jdk
from javacheck.syntax import tree_base, tree_types
from javacheck.syntax.parse import Parsed

_UTIL = "java.util"
type _Seen = tuple[Parsed, jdk.JdkNames, list[str]]


def class_type_of(
    declared: tree_base.Node | None,
) -> tree_types.ClassType | None:
    """Give the class type of a declared type, looking through arrays.

    Args:
        declared: A type node, or None.

    Returns:
        The class type, or the element of an array of one, or None when
        the type is neither.
    """
    if isinstance(declared, tree_types.ArrayType):
        declared = declared.element
    return declared if isinstance(declared, tree_types.ClassType) else None


class JdkLookupMixin:
    """A mixin that remembers the JDK names of the file judged last."""

    _seen: _Seen | None = None

    def _names(self, parsed: Parsed) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not parsed:
            unit = parsed.unit
            texts = [token.text for token in parsed.tokens]
            seen = (parsed, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    def is_jdk_type(
        self,
        declared: tree_types.ClassType,
        wanted: frozenset[str],
        parsed: Parsed,
    ) -> bool:
        """Say whether a class type is a wanted type of `java.util`.

        Args:
            declared: The class type as written.
            wanted: The simple names that count.
            parsed: The parsed file.

        Returns:
            True when the last name is wanted and is a JDK name:
            written in full as `java.util.X`, or a simple name imported
            by a single-type import from `java.util`.
        """
        names, texts = self._names(parsed)
        parts = [texts[segment.name] for segment in declared.segments]
        if parts[-1] not in wanted:
            return False
        if len(parts) > 1:
            return jdk.is_qualified_jdk_name(parts, _UTIL)
        return names.is_jdk_name(parts[0], _UTIL)
