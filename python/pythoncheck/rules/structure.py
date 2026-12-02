# python-kind: library
"""The structure rules (STRUCT) about the file as a whole.

They judge whether the file parses, how long it is and how it opens.
"""

__all__ = [
    "DeclaresItsProfile",
    "FileLength",
    "ModuleOrder",
    "NoNewerSyntax",
    "Parses",
    "RULES",
]

import ast

from pythoncheck import nodes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source
from pythoncheck.syntax import errors

DOCSTRING_STAGE = 0
FUTURE_STAGE = 1
DUNDER_STAGE = 2
IMPORT_STAGE = 3
CODE_STAGE = 4


class Parses(base.Rule):
    """STRUCT-001: the file parses as Python 3.12.

    It is not applicable to bytes that are not text, which LAY-001
    judges, or to a file with a newer form, which STRUCT-002 judges.
    """

    rule_id = "PYT-STRUCT-001"
    judges_unparsed = True

    def check_source(self, source: Source) -> base.Outcome:
        """Report the one fault that stopped the file from being read.

        Args:
            source: The file being judged.

        Returns:
            The one fault that stopped the file from being read.
        """
        parsed = source.parsed
        if not parsed.decoded.valid or parsed.newer:
            return base.Outcome()
        if parsed.error is None:
            return base.Outcome(True)
        error = parsed.error
        found = base.Finding(error.line, error.column + 1,
                             errors.describe(error))
        return base.Outcome(True, (found,))


class NoNewerSyntax(base.Rule):
    """STRUCT-002: no syntax newer than Python 3.12.

    The three forms are found from the tokens, so the answer is the same
    on every interpreter (Python decision 005).
    """

    rule_id = "PYT-STRUCT-002"

    def check_source(self, source: Source) -> base.Outcome:
        """Report each type-parameter default.

        Template string and `except A, B:` that the file uses.

        Args:
            source: The file being judged.

        Returns:
            Each type-parameter default, template string and `except A,
            B:` that the file uses.
        """
        parsed = source.parsed
        if not parsed.decoded.valid:
            return base.Outcome()
        found = tuple(
            base.Finding(
                form.line, form.column + 1, f"{form.form} is newer than 3.12"
            )
            for form in parsed.newer
        )
        return base.Outcome(True, found)


class FileLength(base.Rule):
    """STRUCT-005: the file is at most 500 lines."""

    rule_id = "PYT-STRUCT-005"

    def check_source(self, source: Source) -> base.Outcome:
        """Report the first line over the limit.

        Args:
            source: The file being judged.

        Returns:
            The first line over the limit.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        limit = standard.THRESHOLDS["file lines"]
        if len(source.lines) <= limit:
            return base.Outcome(True)
        found = base.Finding(
            limit + 1, 1, f"the file is longer than {limit} lines"
        )
        return base.Outcome(True, (found,))


def stage_of(statement: ast.AST, *, first: bool) -> int:
    """Say where a statement belongs in the order of a module.

    Args:
        statement: A statement of the module body.
        first: Whether it is the first statement.

    Returns:
        0 for the docstring, 1 for a `__future__` import, 2 for an
        assignment to a dunder name, 3 for another import, and 4 for
        anything else, which the order does not judge.
    """
    if first and nodes.is_docstring(statement):
        return DOCSTRING_STAGE
    future = isinstance(statement, ast.ImportFrom)
    if future and statement.module == "__future__":
        return FUTURE_STAGE
    if isinstance(statement, nodes.IMPORTS):
        return IMPORT_STAGE
    return DUNDER_STAGE if nodes.dunder_assignment(statement) else CODE_STAGE


class ModuleOrder(base.TreeRule):
    """STRUCT-007: docstring, `__future__` imports."""

    rule_id = "PYT-STRUCT-007"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each statement that comes after one.

        That should follow it.

        Code is not judged here. An import after code is IMP-003's.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each statement that comes after one that should follow it.
        """
        found = []
        highest = 0
        for index, statement in enumerate(tree.body):
            stage = stage_of(statement, first=index == 0)
            if stage == CODE_STAGE:
                continue
            if stage < highest:
                found.append(base.Finding(
                    statement.lineno, statement.col_offset + 1,
                    "the module is not in the order: docstring, "
                    "`__future__` imports, dunder assignments, imports",
                ))
            highest = max(highest, stage)
        return base.Outcome(True, tuple(found))


class DeclaresItsProfile(base.Rule):
    """STRUCT-009: the first line, or the second after a shebang."""

    rule_id = "PYT-STRUCT-009"

    def check_source(self, source: Source) -> base.Outcome:
        """Report a file that has no valid `# python-kind:` line.

        Args:
            source: The file being judged.

        Returns:
            A file that has no valid `# python-kind:` line.
        """
        if source.profile is not None:
            return base.Outcome(True)
        found = base.Finding(
            1, 1,
            "no `# python-kind:` line of script, library or test on the "
            "first line, or on the second after a shebang",
        )
        return base.Outcome(True, (found,))


RULES = (
    Parses,
    NoNewerSyntax,
    FileLength,
    ModuleOrder,
    DeclaresItsProfile,
)
