# python-kind: library
"""CFG: required values and the config file (CFG-007 and CFG-008)."""
from __future__ import annotations

__all__ = ["Cfg007", "Cfg008"]

from bashcheck.blocks import functions, is_config_load
from bashcheck.commands import calls, command_name
from bashcheck.config import Thresholds
from bashcheck.environment import imports
from bashcheck.libraries import is_import
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.rules.cfg_shared import _CHECKER, _READONLY, _SIMPLE, _TEST
from bashcheck.sources import SourceFile
from bashcheck.statements import assigned_name, assignment_words, words_of


_DIE_WORDS = 3

_CONFIG_FILE = "CONFIG_FILE"


def _required(source: SourceFile) -> list[tuple[Node, str]]:
    """The imports with no default, apart from CONFIG_FILE.

    The (statement, name) of each import with no default, apart from
    CONFIG_FILE.

    Args:
        source: The file being judged.

    Returns:
        The (statement, name) pairs.
    """
    return [
        (statement, name)
        for statement, name, default in imports(source)
        if default == "" and name != _CONFIG_FILE
    ]


def _unchecked(
    required: list[tuple[Node, str]], checker: Node | None
) -> list[Finding]:
    return [
        Finding(
            node.line,
            node.col,
            f"`{name}` is required but `check_environment` does not check it",
        )
        for node, name in required
        if checker is None or not _checks(checker, name)
    ]


def _main_findings(main: Node) -> list[Finding]:
    """Check how `main` calls `check_environment`.

    `main` must call `check_environment`, and not before its argument
    loop.

    Args:
        main: The `main` function.

    Returns:
        The findings about `main`.
    """
    calls_at = [node for node in calls(main) if command_name(node) == _CHECKER]
    loop = next(
        (node for node in main.walk() if node.kind in ("while", "until")), None
    )
    if not calls_at:
        return [
            Finding(
                main.line, main.col, "`main` does not call `check_environment`"
            )
        ]
    if loop is not None and (calls_at[0].line, calls_at[0].col) < (
        loop.line,
        loop.col,
    ):
        return [
            Finding(
                calls_at[0].line,
                calls_at[0].col,
                "`check_environment` is called before the arguments are read",
            )
        ]
    return []


def _checks(checker: Node, name: str) -> bool:
    return _tested(checker, name) and _dies(checker, name)


def _tested(checker: Node, name: str) -> bool:
    return any(
        node.kind == _TEST
        and [getattr(item, "text", "") for item in node.items]
        == ["-z", f'"${{{name}}}"']
        for node in checker.walk()
    )


def _dies(checker: Node, name: str) -> bool:
    return any(
        node.kind == _SIMPLE
        and len(node.words_) == _DIE_WORDS
        and command_name(node) == "die"
        and node.words_[1].text == "2"
        and node.words_[2].static_value() == f"{name} must be set"
        for node in checker.walk()
    )


class Cfg007(TreeRule):
    """Every required environment value is checked.

    Every required environment value is checked in `check_environment`,
    which `main` calls.
    """

    rule_id = "BSH-CFG-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-007.

        Every required import (one with no default) must be checked by
        `check_environment`, and `main` must call it, after the
        arguments are read.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        fns = functions(source)
        required = _required(source)
        checker = fns.get(_CHECKER)
        if not required and checker is None:
            return Outcome()
        findings = _unchecked(required, checker)
        main = fns.get("main")
        if main is not None and (required or checker is not None):
            findings += _main_findings(main)
        return Outcome(True, findings)


def _readers(tree: Outline) -> list[Node]:
    """Every `source` or `.` that is not a correct library import.

    Every `source` or `.` that is not a correct library import (that is
    LIB-001's).

    Args:
        tree: The parsed script.

    Returns:
        The statements.
    """
    return [
        node
        for node in tree.walk()
        if node.kind == _SIMPLE
        and command_name(node) in ("source", ".")
        and not is_import(node)
    ]


def _declared_at(body) -> int | None:
    """The first top-level statement that assigns CONFIG_FILE.

    The index of the first top-level statement that assigns CONFIG_FILE,
    or None.

    Args:
        body: The top-level statements.

    Returns:
        The index, or None.
    """
    return next(
        (
            index
            for index, node in enumerate(body)
            if node.kind == _SIMPLE
            and _CONFIG_FILE
            in " ".join(
                assigned_name(word) or "" for word in assignment_words(node)
            )
        ),
        None,
    )


def _load_follows(source: SourceFile, body, declared: int) -> list[Finding]:
    following = body[declared + 1] if declared + 1 < len(body) else None
    if following is None or not is_config_load(source, following):
        where = following or body[declared]
        return [
            Finding(
                where.line,
                where.col,
                "the configuration file line does not follow CONFIG_FILE",
            )
        ]
    return []


def _after_imports(source: SourceFile, node: Node) -> list[Finding]:
    if [
        statement
        for statement, name, _ in imports(source)
        if name != _CONFIG_FILE and statement.line < node.line
    ]:
        return [
            Finding(
                node.line,
                node.col,
                "CONFIG_FILE comes after other imported values",
            )
        ]
    return []


def _stray_readers(body, declared: int | None, readers) -> list[Finding]:
    """Each `source` of the configuration file in the wrong place.

    A `source` of the configuration file anywhere but the canonical
    line.

    Args:
        body: The top-level statements.
        declared: The index of the CONFIG_FILE declaration, or None.
        readers: The statements that source a file.

    Returns:
        A finding for each one.
    """
    canonical = (
        {id(node) for node in body[declared + 1].walk()}
        if declared is not None and declared + 1 < len(body)
        else set()
    )
    return [
        Finding(
            reader.line,
            reader.col,
            "a configuration file is read outside the canonical line",
        )
        for reader in readers
        if id(reader) not in canonical
    ]


class Cfg008(TreeRule):
    """A configuration file is read by the two canonical lines.

    A configuration file is read by the two canonical lines, before the
    other imports.
    """

    rule_id = "BSH-CFG-008"
    DECLARATION = (_READONLY, 'CONFIG_FILE="${CONFIG_FILE:-}"')

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-008.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        body = tree.script.body
        readers = _readers(tree)
        declared = _declared_at(body)
        if not readers and declared is None:
            return Outcome()
        findings = []
        if declared is None:
            reader = readers[0]
            findings.append(
                Finding(
                    reader.line,
                    reader.col,
                    "a configuration file is read but CONFIG_FILE "
                    "is not declared",
                )
            )
        else:
            findings += self._declaration_findings(source, body, declared)
        findings += _stray_readers(body, declared, readers)
        return Outcome(True, findings)

    def _declaration_findings(
        self, source: SourceFile, body, declared: int
    ) -> list[Finding]:
        """What is wrong with the `CONFIG_FILE` declaration.

        What is wrong with the `CONFIG_FILE` declaration, the line after
        it, and where it sits among the imports.

        Args:
            source: The file being judged.
            body: The top-level statements.
            declared: The index of the declaration.

        Returns:
            The findings.
        """
        node = body[declared]
        return (
            self._shape(node)
            + _load_follows(source, body, declared)
            + _after_imports(source, node)
        )

    def _shape(self, node: Node) -> list[Finding]:
        if words_of(node) != list(self.DECLARATION) or node.assigns:
            return [
                Finding(
                    node.line,
                    node.col,
                    "CONFIG_FILE is not declared as `readonly "
                    'CONFIG_FILE="${CONFIG_FILE:-}"`',
                )
            ]
        return []
