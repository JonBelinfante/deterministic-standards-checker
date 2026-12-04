# python-kind: library
"""SEC: security (SEC-001 to SEC-008)."""
from __future__ import annotations

__all__ = [
    "OCTAL_WRITABLE",
    "SYMBOLIC_CLAUSE",
    "Sec001",
    "Sec002",
    "Sec003",
    "Sec004",
    "Sec005",
    "Sec006",
    "Sec007",
    "Sec008",
]

import re
from typing import Iterable

from bashcheck.commands import (
    calls,
    command_chain,
    effective_command,
    has_short_option,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.outline import Node, Outline, Part, Word
from bashcheck.rules.base import CommandRule, Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import expansions, iter_parts, param_name
from bashcheck.tables import secret_like

_PERMISSIONS_GROUP = 3

_LITERAL = "lit"

OCTAL_WRITABLE = re.compile(r"^[0-7]{0,1}[0-7]{3}$")
SYMBOLIC_CLAUSE = re.compile(r"^([ugoa]*)([-+=])([rwxXst]*)$")


def _operands(args: list[Word]) -> list[Word]:
    """Arguments that are not options (everything after `--` counts).

    Args:
        args: The arguments of the command.

    Returns:
        The operands.
    """
    out, ended = [], False
    for arg in args:
        text = literal(arg)
        if not ended and text == "--":
            ended = True
        elif ended or text is None or not text.startswith("-"):
            out.append(arg)
    return out


def _name_built_from_guess(word: Word) -> bool:
    """Whether a word builds a file name from something guessable.

    Something guessable is `$$`, `$RANDOM` or `date`, next to a `/` or
    `.` of its own.

    Args:
        word: The word.

    Returns:
        True if it looks like a path.
    """
    if not any(_is_guess(part) for part in iter_parts(word.parts)):
        return False
    outside = "".join(
        part.text
        for part in iter_parts(word.parts)
        if part.kind in (_LITERAL, "sq")
    )
    return "/" in outside or "." in outside


def _runs_date(top: Node) -> bool:
    """Whether `date` is run anywhere in a statement.

    Args:
        top: The statement.

    Returns:
        True if it is.
    """
    return any(
        node.kind == "simple" and effective_command(node)[0] == "date"
        for node in top.walk()
    )


def _is_guess(part) -> bool:
    """Whether a part is `$$`, `$RANDOM` or a `date` substitution.

    Args:
        part: The part of a word.

    Returns:
        True if so.
    """
    if part.kind == "param":
        return part.text in ("$$", "${$}") or param_name(part) == "RANDOM"
    if part.kind in ("cmdsub", "backtick"):
        return any(_runs_date(top) for top in part.inner)
    return False


def _template(args: list[Word]) -> Word | None:
    """The template of a `mktemp` command: its last operand.

    Options and the directory after `-p` are skipped.

    Args:
        args: The arguments of the command.

    Returns:
        The word, or None.
    """
    operands = []
    skip = False
    for arg in args:
        text = literal(arg)
        if skip:
            skip = False
        elif text in ("-p", "--tmpdir"):
            skip = text == "-p"
        elif text is None or not text.startswith("-"):
            operands.append(arg)
    return operands[-1] if operands else None


def _template_tail(template: Word) -> str:
    """The literal text the template ends with.

    It looks inside a final double-quoted part.

    Args:
        template: The template word.

    Returns:
        The text.
    """
    for tail in template.parts[-1:]:
        if tail.kind == _LITERAL:
            return tail.text
        if (
            tail.kind == "dq"
            and tail.inner
            and tail.inner[-1].kind == _LITERAL
        ):
            return tail.inner[-1].text
    return ""


_TMP_PATH = re.compile(r"(?<![\w$.\-])/tmp/")


def _tmp_finding(part: Part) -> Finding | None:
    """A fixed path under /tmp in the literal text of one part.

    Args:
        part: The part of a word.

    Returns:
        The finding, or None.
    """
    if part.kind not in (_LITERAL, "sq"):
        return None
    found = _TMP_PATH.search(part.text)
    if not found:
        return None
    column = part.col + len(part.text[: found.start()].encode("utf-8"))
    return Finding(
        part.line, column, "a fixed path under /tmp is guessable; use `mktemp`"
    )


class Sec001(TreeRule):
    """Temporary files come from `mktemp` with an `XXXXXX` template.

    There is no `/tmp/...` literal.
    """

    rule_id = "BSH-SEC-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            if effective_command(node)[0] == "mktemp":
                outcome.applicable = True
                outcome.findings += self._mktemp_findings(node)
        templates = {
            id(_template(effective_command(command)[1]))
            for command in calls(tree)
            if effective_command(command)[0] == "mktemp"
        }
        guessable = list(self._guessable_names(tree, templates))
        if guessable:
            outcome.applicable = True
            outcome.findings += guessable
        return outcome

    @classmethod
    def _mktemp_findings(cls, node: Node) -> list[Finding]:
        """A `mktemp` whose template does not end in XXXXXX.

        Args:
            node: The syntax node.

        Returns:
            The findings.
        """
        template = _template(effective_command(node)[1])
        if template is None or not _template_tail(template).endswith("XXXXXX"):
            return [
                Finding(
                    node.line,
                    node.col,
                    "`mktemp` needs a template ending in XXXXXX",
                )
            ]
        return []

    def _guessable_names(self, tree: Outline, templates: set[int]):
        """A fixed path under /tmp, or a guessable name.

        Something guessable is `$$`, `$RANDOM` or `date`. The template
        of a `mktemp` is not judged for that: `mktemp` adds the random
        part, so `$$` in front of it only makes the name easier to read.

        Args:
            tree: The parsed file.
            templates: The identities of the `mktemp` templates.

        Yields:
            The findings.
        """
        for node in tree.walk():
            for word in node.words():
                found = map(_tmp_finding, iter_parts(word.parts))
                yield from (
                    finding for finding in found if finding is not None
                )
                if id(word) not in templates and _name_built_from_guess(word):
                    yield Finding(
                        word.line,
                        word.col,
                        "a file name built from `$$`, `$RANDOM` "
                        "or `date` is guessable; use `mktemp`",
                    )


def _has(args, seen: list[str], long: str, short: str) -> bool:
    """Whether a long option or its short form is among the arguments.

    The long option may be alone or as `--long=value`.

    Args:
        args: The arguments of the command.
        seen: The argument texts.
        long: The long option.
        short: The short option.

    Returns:
        True if so.
    """
    return any(
        text == long or text.startswith(long + "=") for text in seen
    ) or (short and any(has_short_option(arg, short) for arg in args))


class Sec002(CommandRule):
    """`curl` and `wget` carry a time limit and never skip certificates.

    `curl` carries `--fail` and `--max-time`; `-k` and `--insecure` are
    banned; `wget` carries `--timeout`.
    """

    rule_id = "BSH-SEC-002"
    commands = ("curl", "wget")
    external = False

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge one `curl` or `wget` command.

        `curl` has `--fail` (or `--fail-with-body`) and `--max-time` and
        is never told to skip certificate checks. `wget` has `--timeout`
        and never `--no-check-certificate`.

        Args:
            node: The syntax node.
            name: The command name.
            args: The arguments of the command.

        Yields:
            Each finding.
        """
        seen = [
            text for text in (literal(arg) for arg in args) if text is not None
        ]
        if name == "curl":
            yield from self._curl(node, args, seen)
        else:
            yield from self._wget(node, args, seen)

    def _curl(self, node, args, seen):
        if (
            not _has(args, seen, "--fail", "f")
            and "--fail-with-body" not in seen
        ):
            yield Finding(node.line, node.col, "`curl` has no `--fail`")
        if not _has(args, seen, "--max-time", "m"):
            yield Finding(node.line, node.col, "`curl` has no `--max-time`")
        for arg in args:
            if literal(arg) == "--insecure" or has_short_option(arg, "k"):
                yield Finding(
                    arg.line,
                    arg.col,
                    "`curl` must not skip certificate checks",
                )

    def _wget(self, node, args, seen):
        if not _has(args, seen, "--timeout", "T"):
            yield Finding(node.line, node.col, "`wget` has no `--timeout`")
        for arg in args:
            if literal(arg) == "--no-check-certificate":
                yield Finding(
                    arg.line,
                    arg.col,
                    "`wget` must not skip certificate checks",
                )


def _world_writable(mode: str) -> bool:
    """Whether a file mode lets everyone write.

    Args:
        mode: The mode, octal or symbolic.

    Returns:
        True for a world-writable mode.
    """
    if OCTAL_WRITABLE.match(mode):
        return int(mode[-1]) & 2 != 0
    for clause in mode.split(","):
        match = SYMBOLIC_CLAUSE.match(clause)
        if (
            match
            and match.group(2) in "+="
            and "w" in match.group(_PERMISSIONS_GROUP)
            and set(match.group(1)) & {"o", "a"}
        ):
            return True
    return False


class Sec003(TreeRule):
    """No world-writable modes in `chmod`."""

    rule_id = "BSH-SEC-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            name, args = effective_command(node)
            if name != "chmod":
                continue
            operands = _operands(args)
            if not operands:
                continue
            outcome.applicable = True
            mode = literal(operands[0])
            if mode is not None and _world_writable(mode):
                outcome.findings.append(
                    Finding(
                        operands[0].line,
                        operands[0].col,
                        f"mode `{mode}` lets every user write",
                    )
                )
        return outcome


class Sec004(TreeRule):
    """No `sudo`, `su` or `doas`."""

    rule_id = "BSH-SEC-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            outcome.applicable = True
            banned = [
                word
                for word in command_chain(node)
                if word in ("sudo", "su", "doas")
            ]
            if banned:
                outcome.findings.append(
                    Finding(
                        node.line, node.col, f"`{banned[0]}` raises privileges"
                    )
                )
        return outcome


class Sec005(CommandRule):
    """A secret-like variable is not an argument to an external command.

    See definition 18.
    """

    # every external command is in scope: `commands` is empty
    rule_id = "BSH-SEC-005"

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge the file against BSH-SEC-005.

        Args:
            node: The command.
            name: The name of the command.
            args: The arguments of the command.

        Yields:
            The findings.
        """
        for word in args:
            for part in expansions(word):
                variable = param_name(part)
                if (
                    variable
                    and secret_like(variable)
                    and not part.text.startswith("${#")
                ):  # `${#x}` is a length
                    yield Finding(
                        part.line,
                        part.col,
                        f"`{variable}` is passed to `{name}` as an "
                        "argument, where `ps` shows it",
                    )


class Sec006(TreeRule):
    """The format (first argument) of `printf` is a string literal."""

    rule_id = "BSH-SEC-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            name, args = effective_command(node)
            if name != "printf":
                continue
            rest, index = list(args), 0
            while index < len(rest) and literal(rest[index]) in ("-v", "--"):
                index += 2 if literal(rest[index]) == "-v" else 1
            if index >= len(rest):
                continue
            outcome.applicable = True
            if rest[index].static_value() is None:
                outcome.findings.append(
                    Finding(
                        rest[index].line,
                        rest[index].col,
                        "the `printf` format is not a string literal",
                    )
                )
        return outcome


class Sec007(CommandRule):
    """`ssh` and `scp` do not turn off host-key checking."""

    rule_id = "BSH-SEC-007"
    commands = ("ssh", "scp")
    external = False
    UNSAFE = ("stricthostkeychecking=no", "userknownhostsfile=/dev/null")

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge the file against BSH-SEC-007.

        Args:
            node: The command.
            name: The name of the command.
            args: The arguments of the command.

        Yields:
            The findings.
        """
        for word in args:
            text = (
                (word.static_value() or word.text)
                .lower()
                .replace('"', "")
                .replace("'", "")
            )
            if any(bad in text for bad in self.UNSAFE):
                yield Finding(
                    word.line,
                    word.col,
                    f"`{name}` is told not to check the host key",
                )


def _secrets_written(node) -> list[Finding]:
    """Each secret-like variable written to a file by a command.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    found = []
    for word in node.words_[1:]:
        for part in expansions(word):
            name = param_name(part)
            if name and secret_like(name) and not part.text.startswith("${#"):
                found.append(
                    Finding(
                        part.line,
                        part.col,
                        f"`{name}` is written to a file before `umask 077`",
                    )
                )
    return found


class Sec008(TreeRule):
    """A secret is not written to a file without `umask 077`.

    A `umask 077`, or a stricter one, must come earlier in the script.
    """

    rule_id = "BSH-SEC-008"
    MASK = re.compile(r"^0?[0-7]77$")

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SEC-008.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        restricted = self._restricted_lines(tree)
        for node in calls(tree):
            if not any(
                redirect.op in (">", ">>", ">|")
                and (redirect.fd in (None, "", "1"))
                for redirect in node.redirs
            ):
                continue
            outcome.applicable = True
            if not any(line < node.line for line in restricted):
                outcome.findings += _secrets_written(node)
        return outcome

    def _restricted_lines(self, tree: Outline) -> list[int]:
        """The lines of each `umask` that is 077 or stricter.

        Args:
            tree: The parsed file.

        Returns:
            The line numbers.
        """
        return [
            node.line
            for node in calls(tree)
            if effective_command(node)[0] == "umask"
            and any(
                self.MASK.match(literal(arg) or "")
                for arg in effective_command(node)[1]
            )
        ]
