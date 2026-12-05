# python-kind: library
"""NAM: names (NAM-001 to NAM-007)."""
from __future__ import annotations

__all__ = [
    "FILE_NAME",
    "LOOP_COUNTERS",
    "LOWER_SNAKE",
    "MUTABLE_STATE",
    "NAMESPACED",
    "Nam001",
    "Nam002",
    "Nam003",
    "Nam004",
    "Nam005",
    "Nam006",
    "Nam007",
    "UPPER_SNAKE",
]

import re
from typing import Iterator

from bashcheck.config import Thresholds
from bashcheck.names import SHORT_WORDS, VAGUE_WORDS, name_parts, name_words
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.writes import Write, writes

_MIN_WORD_LENGTH = 3

_FUNCTION = "function"
_PREFIX = "prefix"
_UNDERSCORE = "_"

LOWER_SNAKE = re.compile(r"^(?!.*__)[a-z][a-z0-9_]*(?<!_)$")
UPPER_SNAKE = re.compile(r"^(?!.*__)[A-Z][A-Z0-9_]*(?<!_)$")
NAMESPACED = re.compile(r"^[a-z][a-z0-9_]*::[a-z][a-z0-9_]*$")
MUTABLE_STATE = ("RUN_LOG", "CLEANUP_PATHS")
LOOP_COUNTERS = ("i", "j", "k")
FILE_NAME = re.compile(r"^[a-z][a-z0-9-]*\.sh$")


class Nam001(TreeRule):
    """Functions are `lower_snake_case`, or `lib_name::func`."""

    rule_id = "BSH-NAM-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-NAM-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == _FUNCTION:
                outcome.applicable = True
                if not (
                    LOWER_SNAKE.match(node.name) or NAMESPACED.match(node.name)
                ):
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"`{node.name}` is not lower_snake_case",
                        )
                    )
        return outcome


def _judged_writes(node: Node) -> list[Write]:
    """The writes of a node that a naming rule judges.

    A value given to one command (a prefix) and the locale pin the
    template allows are left out.

    Args:
        node: The syntax node.

    Returns:
        The writes.
    """
    return [
        write
        for write in writes(node)
        if not (
            write.how == _PREFIX
            or (write.how == "export" and write.name == "LC_COLLATE")
        )
    ]


def _write_finding(write):
    if write.name in MUTABLE_STATE:
        return None
    if not UPPER_SNAKE.match(write.name):
        return Finding(
            write.line,
            write.col,
            f"the top-level name `{write.name}` is not UPPER_SNAKE_CASE",
        )
    if write.how != "readonly":
        return Finding(
            write.line,
            write.col,
            "the top-level constant "
            f"`{write.name}` is not declared `readonly`",
        )
    return None


def _top_level_writes(tree: Outline) -> Iterator[Write]:
    """The writes outside functions that a naming rule judges.

    Args:
        tree: The parsed file.

    Yields:
        Each write.
    """
    for top in tree.script.body:
        if top.kind == _FUNCTION:
            continue
        for node in top.walk_outside_functions():
            if node.kind != _FUNCTION:
                yield from _judged_writes(node)


class Nam002(TreeRule):
    """Top-level constants are `UPPER_SNAKE_CASE` and `readonly`.

    The only mutable ones are RUN_LOG and CLEANUP_PATHS.
    """

    rule_id = "BSH-NAM-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the names assigned outside functions.

        Outside functions, a name is UPPER_SNAKE_CASE and a constant is
        `readonly`. Prefix assignments, the allowed mutable state and
        the `LC_COLLATE` pin are skipped.

        Args:
            tree: The parsed file.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        found = list(_top_level_writes(tree))
        findings = [
            finding
            for finding in map(_write_finding, found)
            if finding is not None
        ]
        return Outcome(bool(found), findings)


def _case_findings(write: Write) -> list[Finding]:
    """A `local` name that is not lower_snake_case.

    Args:
        write: The write.

    Returns:
        The findings.
    """
    if LOWER_SNAKE.match(write.name) or write.name == _UNDERSCORE:
        return []
    return [
        Finding(
            write.line, write.col, f"`{write.name}` is not lower_snake_case"
        )
    ]


def _judge_write(fn, write, declared: set[str]) -> list[Finding]:
    """Judge one write inside a function.

    A `local` declaration must be lower_snake_case; any other write must
    follow a `local` of the same name.

    Args:
        fn: The function node.
        write: The write.
        declared: The names declared `local` so far.

    Returns:
        The findings.
    """
    if write.how == "local":
        declared.add(write.name)
        return _case_findings(write)
    if write.name == "CLEANUP_PATHS" or (
        write.name == "RUN_LOG" and fn.name == "start_run_log"
    ):
        return []
    if write.name not in declared:
        return [
            Finding(
                write.line,
                write.col,
                f"`{write.name}` is set in `{fn.name}` without being "
                "declared `local`",
            )
        ]
    return []


def _writes_inside(fn: Node) -> Iterator[Write]:
    """The writes in a function, but not those given to one command.

    Args:
        fn: The function node.

    Yields:
        Each write.
    """
    for node in fn.walk():
        yield from (write for write in writes(node) if write.how != _PREFIX)


class Nam003(TreeRule):
    """Variables set in functions are `local`, `lower_snake_case`."""

    rule_id = "BSH-NAM-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the variables set inside functions.

        Inside a function, every variable set is declared `local` first,
        and is lower_snake_case. `CLEANUP_PATHS`, and `RUN_LOG` inside
        `start_run_log`, are the exceptions.

        Args:
            tree: The parsed file.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for fn in (node for node in tree.walk() if node.kind == _FUNCTION):
            declared = set()
            for write in _writes_inside(fn):
                outcome.applicable = True
                outcome.findings += _judge_write(fn, write, declared)
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome


def _is_single_letter(write) -> bool:
    return (
        len(write.name) == 1
        and write.name != _UNDERSCORE
        and write.name not in LOOP_COUNTERS
        and write.how != _PREFIX
    )


class Nam004(TreeRule):
    """No single-letter names except `i`, `j`, `k`."""

    rule_id = "BSH-NAM-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-NAM-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == _FUNCTION and len(node.name) == 1:
                outcome.applicable = True
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        f"`{node.name}` is a single-letter function name",
                    )
                )
            for write in writes(node):
                outcome.applicable = True
                if _is_single_letter(write):
                    outcome.findings.append(
                        Finding(
                            write.line,
                            write.col,
                            f"`{write.name}` is a single-letter name; "
                            "only i, j and k are allowed",
                        )
                    )
        return outcome


class Nam005(Rule):
    """A file name is lower case, with hyphens, and ends in `.sh`.

    It matches `^[a-z][a-z0-9-]*\\.sh$`, for an executable or a library.
    """

    rule_id = "BSH-NAM-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-NAM-005.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.text:
            return Outcome()
        name = source.path.rsplit("/", 1)[-1]
        if not FILE_NAME.match(name):
            return Outcome(
                True,
                [
                    Finding(
                        1,
                        1,
                        "a file name is lower-case words joined "
                        "by hyphens, ending `.sh`",
                    )
                ],
            )
        return Outcome(True)


def _problem(name: str):
    """Why the name does not say anything.

    Args:
        name: The command name.

    Returns:
        The reason, or None. A single letter is NAM-004's.
    """
    if len(name) == 1:
        return None
    return _underscore_problem(name) or _word_problem(name)


def _underscore_problem(name: str):
    for part in name_parts(name):
        if part.startswith(_UNDERSCORE) or part.endswith(_UNDERSCORE):
            return "a function name does not start or end with an underscore"
    return None


_DIGIT_WORD = re.compile(r"[A-Za-z]\d+|\d+")


def _word_problem(name: str):
    for word in name_words(name):
        if _DIGIT_WORD.fullmatch(word):
            return (
                f"`{word}` is a letter with digits, or only digits, not a word"
            )
        if len(word) < _MIN_WORD_LENGTH and word not in SHORT_WORDS:
            return f"`{word}` is too short to say anything"
    return None


class Nam006(TreeRule):
    """Every word of a function name is long enough, or listed.

    The least length is three letters. No `x1`, and no edge underscores.
    """

    rule_id = "BSH-NAM-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-NAM-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _FUNCTION:
                continue
            outcome.applicable = True
            problem = _problem(node.name)
            if problem:
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        f"function `{node.name}`: {problem}",
                    )
                )
        return outcome


class Nam007(TreeRule):
    """A function name has none of the vague words.

    Such words are `stuff`, `helper`, `foo` and the like.
    """

    rule_id = "BSH-NAM-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-NAM-007.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _FUNCTION:
                continue
            outcome.applicable = True
            vague = [
                word
                for word in name_words(node.name)
                if word.lower() in VAGUE_WORDS
            ]
            if vague:
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        f"`{node.name}` has the vague word `{vague[0]}`",
                    )
                )
        return outcome
