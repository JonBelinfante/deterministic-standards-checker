# python-kind: library
"""Whether a simple name is a JDK name, by the standard.

A simple name refers to a JDK type when the file has a single-type
import of it, or writes it fully qualified, or the type is in
`java.lang` and the file neither declares nor imports another type with
that simple name. A name from any other package that is not imported by
name is never a JDK name. The module judges nothing: a rule says which
package it expects. It does not know which names a package holds; the
caller names the package its own pinned list belongs to.
"""

__all__ = ["JAVA_LANG", "JdkNames", "is_qualified_jdk_name"]

from collections.abc import Sequence

from javacheck import nodes
from javacheck.syntax.tree_decls import CompilationUnit, ImportDecl, TypeDecl
from javacheck.syntax.tree_types import TypeParameter

JAVA_LANG = "java.lang"


def _dotted(texts: Sequence[str], parts: Sequence[int]) -> tuple[str, ...]:
    return tuple(texts[part] for part in parts)


def is_qualified_jdk_name(parts: Sequence[str], package: str) -> bool:
    """Say whether a qualified name is a type of a JDK package.

    Args:
        parts: The identifiers of the name, in order (`java`, `util`,
            `List`).
        package: The dotted package the caller expects (`java.util`).

    Returns:
        True when the name is the package followed by one more
        identifier.
    """
    return len(parts) >= 2 and ".".join(parts[:-1]) == package


class JdkNames:
    """The imports and declared names of one file, ready to be asked.

    Args:
        unit: The compilation unit of the file.
        texts: The text of each token, by token index.
    """

    def __init__(self, unit: CompilationUnit, texts: Sequence[str]) -> None:
        self._imported = _single_type_imports(unit.imports, texts)
        self._declared = _declared_names(unit, texts)

    def is_jdk_name(self, name: str, package: str) -> bool:
        """Say whether a simple name is a JDK name of a package.

        Args:
            name: The simple name as written.
            package: The dotted JDK package the caller expects.

        Returns:
            True when the file imports `package.name` by name and does
            not declare `name`, or when `package` is `java.lang` and the
            file neither declares nor imports another type of that name.
        """
        if name in self._declared:
            return False
        imported = self._imported.get(name)
        if imported is None:
            return package == JAVA_LANG
        return imported == f"{package}.{name}"

    def is_declared(self, name: str) -> bool:
        """Say whether the file declares a type or a type parameter.

        Args:
            name: The name.

        Returns:
            The result.
        """
        return name in self._declared


def _single_type_imports(
    imports: Sequence[ImportDecl], texts: Sequence[str]
) -> dict[str, str]:
    found: dict[str, str] = {}
    for item in imports:
        if item.is_static or item.on_demand:
            continue
        parts = _dotted(texts, item.name.parts)
        found.setdefault(parts[-1], ".".join(parts))
    return found


def _declared_names(
    unit: CompilationUnit, texts: Sequence[str]
) -> frozenset[str]:
    names = set()
    for found in nodes.below(unit):
        if isinstance(found, (TypeDecl, TypeParameter)):
            names.add(texts[found.name])
    return frozenset(names)
