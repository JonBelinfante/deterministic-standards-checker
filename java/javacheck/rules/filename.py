# python-kind: library
"""The rules that compare a file with its name, its folders and its length.

STRUCT-008 compares the name of the file with its first top-level type,
STRUCT-009 compares the folders of the path with the package, and
STRUCT-010 limits the lines of a file. The path is `source.path`, the
path relative to the root (Java decision 009).
"""

__all__ = [
    "RULES",
    "Struct008",
    "Struct009",
    "Struct010",
]

from typing import override

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree

PACKAGE_INFO = "package-info.java"
SUFFIX = ".java"
SEPARATOR = "/"


def _first_place(detail: str) -> base.Outcome:
    """Make the outcome of one finding at line 1, column 1."""
    return base.report([base.Finding(1, 1, detail)])


def _ends_with(folders: list[str], parts: list[str]) -> bool:
    """Say whether the folders end with the parts, name for name."""
    return len(folders) >= len(parts) and folders[-len(parts):] == parts


class Struct008(base.TreeRule):
    """The file is named after its first top-level type."""

    rule_id = "JAV-STRUCT-008"

    @override
    def check_tree(
        self, unit: tree.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Compare the file name with the first top-level type.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            Not applicable for `package-info.java` and for a file with
            no top-level type, else one finding when the names differ.
        """
        file_name = source.path.rsplit(SEPARATOR, 1)[-1]
        if file_name == PACKAGE_INFO or not unit.types:
            return base.Outcome()
        name = source.parsed.tokens[unit.types[0].name].text
        if file_name == name + SUFFIX:
            return base.report(())
        return _first_place(
            "the file name is not the name of the first top-level type"
        )


class Struct009(base.TreeRule):
    """The folders of the path end with the parts of the package."""

    rule_id = "JAV-STRUCT-009"

    @override
    def check_tree(
        self, unit: tree.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Compare the folders of the path with the package.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            Not applicable for a file with no package declaration, else
            one finding when the folders do not end with the package.
        """
        if unit.package is None:
            return base.Outcome()
        tokens = source.parsed.tokens
        parts = [tokens[index].text for index in unit.package.name.parts]
        folders = source.path.split(SEPARATOR)[:-1]
        if _ends_with(folders, parts):
            return base.report(())
        return _first_place(
            "the folders of the path do not end with the package parts"
        )


class Struct010(base.Rule):
    """A file has at most the limit of lines."""

    rule_id = "JAV-STRUCT-010"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        """Count the lines of the file.

        Args:
            source: The file being judged.

        Returns:
            One finding when the file has more lines than the limit.
        """
        if len(source.lines) <= self.limits.max_file_lines:
            return base.report(())
        return _first_place("the file has more lines than the limit")


RULES: tuple[type[base.Rule], ...] = (
    Struct008,
    Struct009,
    Struct010,
)
