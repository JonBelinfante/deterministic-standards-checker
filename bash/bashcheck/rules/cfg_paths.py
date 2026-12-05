# python-kind: library
"""CFG: absolute paths and environment reads (CFG-004 and CFG-005)."""
from __future__ import annotations

__all__ = [
    "ALLOWED_PATHS",
    "Cfg004",
    "Cfg005",
    "targets_in_top_level",
    "top_level_declared",
]

from bashcheck.config import Thresholds
from bashcheck.libraries import is_runtime_path
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.rules.cfg_shared import (
    _DASH,
    _DECLARE,
    _FUNCTION,
    _READONLY,
    _SIMPLE,
    _TYPESET,
    literal_defaults,
    targets_in,
)
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    expansions,
    param_name,
    words_of,
)
from bashcheck.tables import bash_provided


ALLOWED_PATHS = (
    "/dev/null",
    "/dev/stdin",
    "/dev/stdout",
    "/dev/stderr",
    "/tmp",
)


def top_level_declared(source: SourceFile) -> set[str]:
    """Names assigned or declared outside every function.

    Names assigned or declared outside every function.

    Args:
        source: The file being judged.

    Returns:
        The names.
    """
    names: set[str] = set()

    def visit(node: Node) -> None:
        if node.kind == _FUNCTION:
            return
        for word in assignment_words(node):
            names.add(assigned_name(word))
        for child in node.children():
            visit(child)
        for statements in node.substitutions():
            for inner in statements:
                visit(inner)

    for node in source.outline.script.body:
        visit(node)
    return names | targets_in_top_level(source)


def targets_in_top_level(source: SourceFile) -> set[str]:
    """Names the top-level statements set other than by `name=value`.

    Args:
        source: The file being judged.

    Returns:
        The names.
    """
    names: set[str] = set()
    for node in source.outline.script.body:
        if node.kind != _FUNCTION:
            names |= targets_in(node)
    return names


def _constant_values(
    node: Node, words: list[str], assigned: dict[str, Word]
) -> list[Word]:
    """The words that hold a constant's value.

    The words that hold a constant's value: its own assignments, then
    for `readonly name` the earlier `name=value`.

    Args:
        node: The statement that makes the constant.
        words: Its assignment words.
        assigned: The earlier plain assignments, by name.

    Returns:
        The words that hold the value.
    """
    return list(assignment_words(node)) + [
        assigned[word.text]
        for word in node.words_[1:]
        if words[0] == _READONLY
        and not assigned_name(word)
        and word.text in assigned
    ]


def _declares_constant(words: list[str]) -> bool:
    if not words:
        return False
    if words[0] == _READONLY:
        return True
    return words[0] in (_DECLARE, _TYPESET) and any(
        word.startswith(_DASH) and not word.startswith("--") and "r" in word
        for word in words[1:]
    )


def _check_word(word: Word, outcome: Outcome) -> None:
    for text in literal_defaults(word):
        if text.startswith("/") and text not in ALLOWED_PATHS:
            outcome.findings.append(
                Finding(
                    word.line,
                    word.col,
                    f"`{assigned_name(word)}` is the fixed path `{text}`",
                )
            )
            break


class Cfg004(TreeRule):
    """No absolute path literal assigned to a constant (a risky rule).

    No absolute path literal assigned to a constant (a risky rule). A
    constant is made by `readonly`, by `declare -r` or `typeset -r`, or
    by `name=value` followed later by `readonly name`.
    """

    rule_id = "BSH-CFG-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-004.

        Check the value of every constant: a `readonly`, `declare -r` or
        `typeset -r` assignment, or a plain assignment that a later
        `readonly name` makes constant. Each value must be wholly
        literal.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        # name -> its plain assignment word so far, for `name=value`
        # then `readonly name`
        assigned = {}
        for node in tree.walk():
            if node.kind != _SIMPLE:
                continue
            words = words_of(node)
            if not _declares_constant(words):
                for word in node.assigns:
                    assigned[assigned_name(word)] = word
                continue
            for word in _constant_values(node, words, assigned):
                outcome.applicable = True
                _check_word(word, outcome)
        return outcome


def _reads_in(fn: Node, mine: set[str], top: set[str]) -> list[Finding]:
    """Report reads in a function of values nothing supplies.

    Each read, in one function, of a value it does not set, the top
    level does not declare, and Bash does not provide.

    Args:
        fn: The function statement.
        mine: The names the function sets itself.
        top: The names the top level declares.

    Returns:
        A finding for each such read.
    """

    findings = []
    for node in fn.walk():
        for word in _words_with_heredocs(node):
            findings += _reads_in_word(fn.name, word, mine | top)
    return findings


def _reads_in_word(
    function: str, word: Word, known: set[str]
) -> list[Finding]:
    """The reads in one word of a value that is not known.

    Args:
        function: The function's name.
        word: The word.
        known: The names the function or the top level supplies.

    Returns:
        The findings.
    """
    findings = []
    for part in expansions(word):
        name = param_name(part)
        if name and name not in known and not bash_provided(name):
            findings.append(
                Finding(
                    part.line,
                    part.col,
                    f"`{name}` is read from the environment inside "
                    f"`{function}`",
                )
            )
    return findings


def _words_with_heredocs(node: Node) -> list[Word]:
    """A node's words, with each here-document body as one more word.

    A node's words, and the body of each of its here-documents as one
    more word.

    Args:
        node: The statement.

    Returns:
        The words.
    """
    return list(node.words()) + [
        Word(
            redirect.heredoc["parts"],
            0,
            0,
            "",
            line=redirect.line,
            col=redirect.col,
        )
        for redirect in node.redirs
        if redirect.heredoc is not None and redirect.heredoc.get("parts")
    ]


class Cfg005(TreeRule):
    """Functions do not read environment variables directly.

    Inside functions, environment variables are not read directly
    (definition 13).
    """

    rule_id = "BSH-CFG-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-005.

        In each function, report a read of a variable that the function
        does not set, that is not declared at the top level, and that
        Bash does not provide. Duplicate findings are removed.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        top = top_level_declared(source)
        if is_runtime_path(source.path):
            top = top | {
                "SCRIPT_NAME"
            }  # the importing script declares it (decision 023)
        outcome = Outcome()
        for fn in (node for node in tree.walk() if node.kind == _FUNCTION):
            outcome.applicable = True
            outcome.findings += _reads_in(fn, _names_set_by(fn), top)
        outcome.findings = sorted(
            set(
                (finding.line, finding.column, finding.detail)
                for finding in outcome.findings
            )
        )
        outcome.findings = [Finding(*values) for values in outcome.findings]
        return outcome


def _names_set_by(fn: Node) -> set[str]:
    """Names a function sets itself.

    Names a function sets itself: declared, assigned, or loop and
    read targets.

    Args:
        fn: The function statement.

    Returns:
        The names it declares, assigns, loops over or reads.
    """
    names = set(targets_in(fn))
    for node in fn.walk():
        for word in assignment_words(node):
            names.add(assigned_name(word))
    return names
