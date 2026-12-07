# python-kind: library
"""QUO: quoting (QUO-001 to QUO-005)."""
from __future__ import annotations

__all__ = [
    "ALL_ARGUMENTS",
    "ARITHMETIC_COMMANDS",
    "CONSTANT_EXPANSION",
    "DECLARATION_COMMANDS",
    "DOUBLE_QUOTE_ESCAPE",
    "HAS_INDEX",
    "LENGTH_FORM",
    "ONE_WORD",
    "PLAIN_NAME",
    "Quo001",
    "Quo002",
    "Quo003",
    "Quo004",
    "Quo005",
    "SUBSCRIPTED_NAME",
]

import re
from typing import Iterator

from bashcheck.commands import first_word
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Part, Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile

_PARAM = "param"

DECLARATION_COMMANDS = {"declare", "typeset", "local", "readonly", "export"}
ARITHMETIC_COMMANDS = {"let"}  # the arguments are arithmetic, which is exempt
ONE_WORD = {"$#", "$?", "$$", "$!", "${#}", "${?}", "${$}", "${!}"}
LENGTH_FORM = re.compile(r"^\$\{#[^}#]")


def _always_one_word(part: Part) -> bool:
    return part.text in ONE_WORD or bool(LENGTH_FORM.match(part.text))


def _array_elements(word: Word) -> Iterator[Word]:
    for part in word.parts:
        if part.kind == "array":
            yield from part.inner


def _unquoted_finding(part: Part) -> Finding | None:
    """Judge one part of a word outside double quotes.

    Args:
        part: The part of the word.

    Returns:
        The finding, or None.
    """
    detail = None
    if part.kind == _PARAM and not _always_one_word(part):
        detail = (
            "this expansion is not in double quotes, so the shell splits it "
            "on spaces and expands patterns in it"
        )
    elif part.kind in ("cmdsub", "backtick"):
        detail = (
            "this command substitution is not in double quotes, so the shell "
            "splits its output on spaces"
        )
    return None if detail is None else Finding(part.line, part.col, detail)


class Quo001(Rule):
    """Expansions and substitutions in command words are double-quoted.

    Words checked: the command word and arguments of a simple command,
    `for` and `select` list items, the elements of an array assignment,
    and redirect targets (here-document bodies excluded). Only the top
    level of a word is looked at: an expansion inside double quotes is
    quoted, and one inside another expansion is reported once, at the
    outer one.

    Not checked: the arguments of `let` (arithmetic), the value of a
    plain assignment (`y=$x`, `local y=$x`, `export Y=$x`), `[[ ]]`, `((
    ))`, `$(( ))`, a `case` subject and patterns, and array subscripts.
    Left alone because they always give one word: `${#name}`, `$#`,
    `$?`, `$$`, `$!`.
    """

    rule_id = "BSH-QUO-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-QUO-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if source.outline is None:
            return Outcome()
        outcome = Outcome()
        for node in source.outline.walk():
            for word in self._checked_words(node):
                outcome.applicable = True
                found = map(_unquoted_finding, word.parts)
                outcome.findings += [
                    finding for finding in found if finding is not None
                ]
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome

    def _checked_words(self, node: Node) -> Iterator[Word]:
        """The words of a statement where an unquoted expansion matters.

        These are a command's words (not those of `let` and `((`), the
        elements of an array literal, a `for` list, and redirection
        targets.

        Args:
            node: The syntax node.

        Yields:
            The words.
        """
        if node.kind == "simple":
            yield from self._simple_words(node)
        elif node.kind in ("for", "select") and node.items:
            yield from node.items
        for redirect in node.redirs:
            if redirect.heredoc is None and redirect.target is not None:
                yield redirect.target

    def _simple_words(self, node: Node) -> Iterator[Word]:
        for (
            assign
        ) in (
            node.assigns
        ):  # a plain value is exempt; the elements of an array are not
            yield from _array_elements(assign)
        words = node.words_
        if words and words[0].static_value() in DECLARATION_COMMANDS:
            for arg in words[1:]:
                yield from _array_elements(arg)
        elif not (words and words[0].static_value() in ARITHMETIC_COMMANDS):
            yield from words


# -- QUO-002 to QUO-005: the expansions and quotes anywhere in the file
# -------------------------------

HAS_INDEX = re.compile(r"^\$\{[!#]?[A-Za-z_]\w*\[")
ALL_ARGUMENTS = re.compile(r"^\$(?:\{[#!]?([@*])|([@*]))")
PLAIN_NAME = re.compile(r"^\$([A-Za-z_][A-Za-z0-9_]*)$")
SUBSCRIPTED_NAME = re.compile(r"(?<![\w$])[A-Za-z_]\w*\[")
DOUBLE_QUOTE_ESCAPE = re.compile(r"\\[$`\"\\]")


def _literal_text(parts: list[Part]) -> str:
    """The literal text among some parts.

    Args:
        parts: The parts.

    Returns:
        The text, joined by spaces.
    """
    return " ".join(part.text for part in parts if part.kind == "lit")


def _arithmetic_subscripts(tree: Outline) -> bool:
    """Whether some arithmetic holds a subscripted name.

    Such as `BASH_VERSINFO[0]` in `(( BASH_VERSINFO[0] < 4 ))`. The
    parser counts that as an expansion, so a file with one has something
    for QUO-003 to look at. A bare name such as `count` is not an
    expansion to it.

    Args:
        tree: The parsed file.

    Returns:
        True if so.
    """

    for node in tree.walk():
        if node.kind == "arith" and SUBSCRIPTED_NAME.search(
            _literal_text(node.parts)
        ):
            return True
    return any(
        part.kind == "arith"
        and SUBSCRIPTED_NAME.search(_literal_text(part.inner))
        for part, _ in tree.parts()
    )


def _joined_finding(
    part: Part, match: re.Match, *, quoted: bool
) -> Finding | None:
    """What is wrong with one use of all the arguments.

    Args:
        part: The expansion.
        match: The match of the expansion.
        quoted: Whether it is in double quotes.

    Returns:
        The finding, or None.
    """
    detail = None
    if (match.group(1) or match.group(2)) == "*":
        detail = '`$*` joins the arguments; use `"$@"`'
    elif not quoted:
        detail = '`$@` must be in double quotes: `"$@"`'
    return None if detail is None else Finding(part.line, part.col, detail)


class Quo002(TreeRule):
    """Use `"$@"`, never `$*` and never an unquoted `$@`."""

    rule_id = "BSH-QUO-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-QUO-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for part, quoted in tree.parts():
            if part.kind != _PARAM or HAS_INDEX.match(part.text):
                continue
            outcome.applicable = True
            match = ALL_ARGUMENTS.match(part.text)
            if not match:
                continue
            finding = _joined_finding(part, match, quoted=quoted)
            if finding is not None:
                outcome.findings.append(finding)
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome


class Quo003(TreeRule):
    """Variables use braces, except positional and special parameters.

    Write `"${name}"`; `$1`, `$@`, `$?` and `$#` are the exceptions.
    """

    rule_id = "BSH-QUO-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-QUO-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for part, _ in tree.parts():
            if part.kind != _PARAM:
                continue
            outcome.applicable = True
            match = PLAIN_NAME.match(part.text)
            if match and match.group(1) != "_":  # `$_` is a special parameter
                outcome.findings.append(
                    Finding(
                        part.line,
                        part.col,
                        f"write `${{{match.group(1)}}}` instead of "
                        f"`${match.group(1)}`",
                    )
                )
        outcome.applicable = outcome.applicable or _arithmetic_subscripts(tree)
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome


def _no_expansion(part):
    """Report a double-quoted string that needs no double quotes.

    That is a string with no expansion, no `'` and no escape.

    Args:
        part: The part of a word.

    Returns:
        The finding or None.
    """
    if not all(piece.kind == "lit" for piece in part.inner):
        return None
    text = "".join(piece.text for piece in part.inner)
    if "'" not in text and not DOUBLE_QUOTE_ESCAPE.search(text):
        return Finding(
            part.line,
            part.col,
            "this string has no expansion; use single quotes",
        )
    return None


class Quo004(TreeRule):
    """Single quotes for fixed strings; double quotes to expand.

    A double-quoted string is left alone if it holds a single quote or
    an escape that only double quotes understand.
    """

    rule_id = "BSH-QUO-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-QUO-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for part, _ in tree.parts():
            if part.kind in ("sq", "ansic"):
                outcome.applicable = True
            elif part.kind == "dq":
                outcome.applicable = True
                finding = _no_expansion(part)
                if finding is not None:
                    outcome.findings.append(finding)
        outcome.findings.sort(key=lambda entry: (entry.line, entry.column))
        return outcome


CONSTANT_EXPANSION = re.compile(r"^\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?$")


def _readonly_constants(tree: Outline) -> set[str]:
    constants = set()
    for statement in tree.script.body:
        if first_word(statement) == "readonly":
            constants.add(
                next(
                    (
                        word.text.split("=")[0]
                        for word in statement.words_[1:]
                        if not word.text.startswith("-")
                    ),
                    "",
                )
            )
    return constants


def _is_constant(word: Word, constants) -> bool:
    if len(word.parts) != 1 or word.parts[0].kind != _PARAM:
        return False
    match = CONSTANT_EXPANSION.match(word.parts[0].text)
    return (
        bool(match)
        and match.group(1) in constants
        and ("{" in word.parts[0].text) == word.parts[0].text.endswith("}")
    )


def _match_operators(tree: Outline) -> Iterator[tuple[Node, int, Word]]:
    """Each `=~` of each test.

    Args:
        tree: The parsed file.

    Yields:
        The test, the place of the word and the word.
    """
    for node in tree.walk():
        if node.kind != "test":
            continue
        for index, item in enumerate(node.items):
            if (
                isinstance(item, Word)
                and item.is_plain()
                and item.text == "=~"
            ):
                yield node, index, item


class Quo005(TreeRule):
    """The right-hand side of `=~` is an unquoted `readonly` constant.

    Write `[[ "${v}" =~ ${INTEGER_PATTERN} ]]`, never an inline literal.
    """

    rule_id = "BSH-QUO-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the pattern after each `=~`.

        The pattern is an unquoted expansion of a `readonly` constant,
        such as `${INTEGER_PATTERN}`, so that the expression is visible
        and named.

        Args:
            tree: The parsed file.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        constants = _readonly_constants(tree)
        outcome = Outcome()
        for node, index, item in _match_operators(tree):
            outcome.applicable = True
            finding = self._pattern_finding(node, index, item, constants)
            if finding is not None:
                outcome.findings.append(finding)
        outcome.findings.sort(key=lambda entry: (entry.line, entry.column))
        return outcome

    def _pattern_finding(self, node, index: int, item, constants: set[str]):
        """Judge the pattern after one `=~`.

        It must be an unquoted expansion of a readonly constant.

        Args:
            node: The syntax node.
            index: The place of the operator.
            item: The test being read.
            constants: The names of the readonly constants.

        Returns:
            The finding, or None.
        """
        target = node.items[index + 1] if index + 1 < len(node.items) else None
        if isinstance(target, Word) and _is_constant(target, constants):
            return None
        where = target if isinstance(target, Word) else item
        return Finding(
            where.line,
            where.col,
            "the pattern after `=~` must be an unquoted expansion "
            "of a `readonly` constant, such as "
            "`${INTEGER_PATTERN}`",
        )
