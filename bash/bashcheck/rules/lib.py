# python-kind: library
"""LIB: library imports (LIB-001 to LIB-003)."""
from __future__ import annotations

__all__ = ["FORM", "Lib001", "Lib002", "Lib003"]

from bashcheck.config import Thresholds
from bashcheck.header import executable_tree, header_of
from bashcheck.libraries import (
    SCRIPT_DIR_DECLARATION,
    STEM,
    declares_script_dir,
    foreign_stem_calls,
    import_attempts,
    import_directory_variable,
    imported_directory_variables,
    is_import,
    is_library_tree,
    uses_script_dir,
)
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.lib_shared import _at
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of


FORM = (
    'a library is imported with `source "PATH"`: one argument, no '
    'redirect, and PATH is `"./dir/name.sh"` (or `"../..."`), '
    '`"${SCRIPT_DIR}dir/name.sh"` or `"${NAME_DIR}/dir/name.sh"`, made '
    "of `.`, `..` and lower-case folder names, then a `name.sh` file"
)


def _finding(node: Node, top: set[int], imported: set[str]):
    """What is wrong with one import attempt.

    It may not be at the top level, not one of the forms, or its
    variable not imported.

    Args:
        node: The syntax node.
        top: The identities of the top-level statements.
        imported: The imported variable names.

    Returns:
        The finding, or None.
    """
    variable = import_directory_variable(node)
    if id(node) not in top:
        return Finding(
            node.line,
            node.col,
            "a library is imported only by a top-level line, not "
            "inside a function or a block",
        )
    if not is_import(node):
        return Finding(node.line, node.col, FORM)
    if variable is not None and variable not in imported:
        return Finding(
            node.line,
            node.col,
            f"`{variable}` is not imported as `readonly "
            f'{variable}="${{{variable}:-}}"` in the environment '
            "block",
        )
    return None


class Lib001(Rule):
    """A library is imported only in one of the three permitted forms.

    The import is a top-level `source "PATH"` line.
    """

    rule_id = "BSH-LIB-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LIB-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        attempts = import_attempts(tree)
        if not attempts:
            return Outcome()
        top = {id(member) for member in tree.script.body}
        imported = imported_directory_variables(tree)
        findings = [_finding(node, top, imported) for node in attempts]
        return Outcome(
            True, [finding for finding in findings if finding is not None]
        )


def _users(tree: Outline) -> list[Node]:
    return [node for node in import_attempts(tree) if uses_script_dir(node)]


def _declarations(tree: Outline) -> list[Node]:
    return [node for node in tree.script.body if declares_script_dir(node)]


def _before_script_name(tree, declaration) -> bool:
    names = [
        node
        for node in tree.script.body
        if node.kind == "simple"
        and words_of(node)[:1] == ["readonly"]
        and any(word.startswith("SCRIPT_NAME=") for word in words_of(node)[1:])
    ]
    return bool(names) and declaration.line < names[0].line


class Lib002(Rule):
    """`SCRIPT_DIR` is declared once, as the standard writes it.

    It follows `SCRIPT_NAME`, in a script that uses it to import.
    """

    rule_id = "BSH-LIB-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LIB-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        users = _users(tree)
        declarations = _declarations(tree)
        if not users and not declarations:
            return Outcome()
        findings = []
        if users and not declarations:
            findings.append(
                Finding(
                    users[0].line,
                    users[0].col,
                    "a library is imported from SCRIPT_DIR but "
                    "SCRIPT_DIR is not declared",
                )
            )
        for position, node in enumerate(declarations):
            findings += self._declaration_findings(tree, position, node)
        return Outcome(True, findings)

    def _declaration_findings(
        self, tree, position: int, node
    ) -> list[Finding]:
        """What is wrong with one `SCRIPT_DIR` declaration.

        Its form, that it is the only one, and that it follows
        `SCRIPT_NAME`.

        Args:
            tree: The parsed file.
            position: The place of the statement in the file.
            node: The syntax node.

        Returns:
            The findings.
        """
        found = []
        if words_of(node) != SCRIPT_DIR_DECLARATION or node.assigns:
            found.append(
                _at(
                    node,
                    "SCRIPT_DIR is not declared as `readonly "
                    'SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"`',
                )
            )
        elif position > 0:
            found.append(_at(node, "SCRIPT_DIR is declared more than once"))
        if _before_script_name(tree, node):
            found.append(
                _at(node, "SCRIPT_DIR is declared before SCRIPT_NAME")
            )
        return found


def _call_findings(
    calls: list[tuple[Node, str]], listed: list[str]
) -> tuple[list[Finding], list[str]]:
    """Compare the stems a library calls with the stems it lists.

    Args:
        calls: The foreign calls.
        listed: The stems listed.

    Returns:
        A finding for each stem called but not listed, and the stems
        called, each once.
    """
    found, called = [], []
    for node, stem in calls:
        if stem not in called:
            called.append(stem)
            if stem not in listed:
                found.append(
                    Finding(
                        node.line,
                        node.col,
                        f"`{stem}::` is called but `{stem}` is not "
                        "listed in `# Depends:`",
                    )
                )
    return found, called


def _own_stems(path: str) -> tuple[str, str]:
    name = path.rsplit("/", 1)[-1]
    stem = (
        name[: -len(".sh")] if name.endswith(".sh") else name.rsplit(".", 1)[0]
    )
    return (stem, stem.replace("-", "_"))


def _form_findings(
    listed: list[str], own: tuple[str, str], line: int
) -> list[Finding]:
    findings = []
    if not listed:
        findings.append(Finding(line, 1, "`# Depends:` lists no library"))
    for stem in listed:
        if not STEM.match(stem):
            findings.append(
                Finding(
                    line,
                    1,
                    f"`{stem}` is not a library stem: lower-case "
                    "letters, digits and `_`",
                )
            )
        elif stem in own:
            findings.append(
                Finding(line, 1, f"`{stem}` is the library's own stem")
            )
    if listed != sorted(set(listed)):
        findings.append(
            Finding(
                line,
                1,
                "`# Depends:` is not in alphabetical order without repeats",
            )
        )
    return findings


def _executable_outcome(field) -> Outcome:
    """Judge an executable, which has no `# Depends:` line.

    Args:
        field: The `# Depends:` field, or None.

    Returns:
        What the rule found.
    """
    if field is None:
        return Outcome()
    return Outcome(
        True,
        [
            Finding(
                field.line,
                1,
                "`# Depends:` is for libraries; an "
                "executable imports with `source`",
            )
        ],
    )


class Lib003(Rule):
    """A library declares the libraries it calls in `# Depends:`.

    An executable has no such line.
    """

    rule_id = "BSH-LIB-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the `# Depends:` line against the libraries called.

        The line lists well-formed stems, alphabetically, each once and
        not the library's own; every foreign stem the library calls is
        listed and every stem listed is called. A library that calls no
        other library has no line.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        field = header_of(source).field("Depends")
        if tree is None:
            return Outcome()
        if not is_library_tree(tree):
            return _executable_outcome(field)
        own = _own_stems(source.path)
        calls = foreign_stem_calls(tree, own)
        if field is None and not calls:
            return Outcome()
        return Outcome(True, self._library_findings(source, field, calls, own))

    def _library_findings(
        self,
        source: SourceFile,
        field,
        calls: list[tuple[Node, str]],
        own: tuple[str, str],
    ) -> list[Finding]:
        listed = header_of(source).depends or []
        line = field.line if field is not None else 1
        findings = (
            _form_findings(listed, own, line) if field is not None else []
        )
        more, called = _call_findings(calls, listed)
        findings += more
        findings += [
            Finding(
                line, 1, f"`{stem}` is listed in `# Depends:` but never called"
            )
            for stem in listed
            if stem not in called
        ]
        return findings
