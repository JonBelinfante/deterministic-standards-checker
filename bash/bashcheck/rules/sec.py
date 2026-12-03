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
from typing import Optional

from bashcheck.commands import (
    calls,
    command_chain,
    effective_command,
    has_short_option,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.outline import Node, Outline, Word
from bashcheck.sources import SourceFile
from bashcheck.statements import expansions, iter_parts, param_name
from bashcheck.tables import secret_like
from bashcheck.rules.base import CommandRule, Finding, Outcome, Rule, TreeRule

OCTAL_WRITABLE = re.compile(r"^[0-7]{0,1}[0-7]{3}$")
SYMBOLIC_CLAUSE = re.compile(r"^([ugoa]*)([-+=])([rwxXst]*)$")


def _operands(args: list[Word]) -> list[Word]:
    """Arguments that are not options (everything after `--` counts)."""
    out, ended = [], False
    for a in args:
        text = literal(a)
        if not ended and text == "--":
            ended = True
        elif ended or text is None or not text.startswith("-"):
            out.append(a)
    return out


def _name_built_from_guess(word: Word) -> bool:
    """Whether a word builds a file name from something guessable
    (`$$`, `$RANDOM` or `date`) next to a `/` or `.` of its own, so
    that it looks like a path."""
    if not any(_is_guess(p) for p in iter_parts(word.parts)):
        return False
    outside = "".join(
        p.text for p in iter_parts(word.parts) if p.kind in ("lit", "sq")
    )
    return "/" in outside or "." in outside


def _is_guess(p) -> bool:
    """`$$`, `$RANDOM`, or a command substitution that runs `date`."""
    if p.kind == "param":
        return p.text in ("$$", "${$}") or param_name(p) == "RANDOM"
    if p.kind in ("cmdsub", "backtick"):
        return any(
            effective_command(node)[0] == "date"
            for lst in [p.inner]
            for top in lst
            for node in top.walk()
            if node.kind == "simple"
        )
    return False


class Sec001(TreeRule):
    """Temporary files come from `mktemp` with a template ending in `XXXXXX`; no `/tmp/...` literal."""

    id = "BSH-SEC-001"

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
            id(self._template(effective_command(n)[1]))
            for n in calls(tree)
            if effective_command(n)[0] == "mktemp"
        }
        guessable = list(self._guessable_names(tree, templates))
        if guessable:
            outcome.applicable = True
            outcome.findings += guessable
        return outcome

    @classmethod
    def _mktemp_findings(cls, node: Node) -> list[Finding]:
        """A `mktemp` whose template does not end in XXXXXX."""
        template = cls._template(effective_command(node)[1])
        if template is None or not cls._template_tail(template).endswith(
            "XXXXXX"
        ):
            return [
                Finding(
                    node.line,
                    node.col,
                    "`mktemp` needs a template ending in XXXXXX",
                )
            ]
        return []

    @staticmethod
    def _template(args: list[Word]) -> Optional[Word]:
        """The template of a `mktemp` command: its last operand, once options and the directory after `-p` are skipped."""
        operands = []
        skip = False
        for a in args:
            text = literal(a)
            if skip:
                skip = False
            elif text in ("-p", "--tmpdir"):
                skip = text == "-p"
            elif text is None or not text.startswith("-"):
                operands.append(a)
        return operands[-1] if operands else None

    @staticmethod
    def _template_tail(template: Word) -> str:
        """The literal text the template ends with, looking inside a final double-quoted part."""
        for tail in template.parts[-1:]:
            if tail.kind == "lit":
                return tail.text
            if (
                tail.kind == "dq"
                and tail.inner
                and tail.inner[-1].kind == "lit"
            ):
                return tail.inner[-1].text
        return ""

    def _guessable_names(self, tree: Outline, templates: set):
        """A fixed path under /tmp, or a name built from `$$`, `$RANDOM` or
        `date`. The template of a `mktemp` is not judged for the second:
        `mktemp` adds the random part, so `$$` in front of it only makes
        the name easier to read.
        """
        for node in tree.walk():
            for word in node.words():
                for part in iter_parts(word.parts):
                    m = (
                        re.search(r"(?<![\w$.\-])/tmp/", part.text)
                        if part.kind in ("lit", "sq")
                        else None
                    )
                    if m:
                        column = part.col + len(
                            part.text[: m.start()].encode("utf-8")
                        )
                        yield Finding(
                            part.line,
                            column,
                            "a fixed path under /tmp is "
                            "guessable; use `mktemp`",
                        )
                if id(word) not in templates and _name_built_from_guess(word):
                    yield Finding(
                        word.line,
                        word.col,
                        "a file name built from `$$`, `$RANDOM` "
                        "or `date` is guessable; use `mktemp`",
                    )


def _has(args, seen: list, long: str, short: str) -> bool:
    """The long option (alone or as `--long=value`) or its short form is among the arguments."""
    return any(o == long or o.startswith(long + "=") for o in seen) or (
        short and any(has_short_option(a, short) for a in args)
    )


class Sec002(CommandRule):
    """`curl` carries `--fail` and `--max-time`; `-k` and `--insecure` are banned; `wget` carries `--timeout`."""

    id = "BSH-SEC-002"
    commands = ("curl", "wget")
    external = False

    def check_command(self, node, name, args):
        """`curl` has `--fail` (or `--fail-with-body`) and `--max-time` and
        is never told to skip certificate checks. `wget` has `--timeout`
        and never `--no-check-certificate`."""
        seen = [o for o in (literal(a) for a in args) if o is not None]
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
        for a in args:
            if literal(a) == "--insecure" or has_short_option(a, "k"):
                yield Finding(
                    a.line, a.col, "`curl` must not skip certificate checks"
                )

    def _wget(self, node, args, seen):
        if not _has(args, seen, "--timeout", "T"):
            yield Finding(node.line, node.col, "`wget` has no `--timeout`")
        for a in args:
            if literal(a) == "--no-check-certificate":
                yield Finding(
                    a.line, a.col, "`wget` must not skip certificate checks"
                )


class Sec003(TreeRule):
    """No world-writable modes in `chmod`."""

    id = "BSH-SEC-003"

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
            if mode is not None and self.world_writable(mode):
                outcome.findings.append(
                    Finding(
                        operands[0].line,
                        operands[0].col,
                        f"mode `{mode}` lets every user write",
                    )
                )
        return outcome

    @staticmethod
    def world_writable(mode: str) -> bool:
        if OCTAL_WRITABLE.match(mode):
            return int(mode[-1]) & 2 != 0
        for clause in mode.split(","):
            m = SYMBOLIC_CLAUSE.match(clause)
            if (
                m
                and m.group(2) in "+="
                and "w" in m.group(3)
                and set(m.group(1)) & {"o", "a"}
            ):
                return True
        return False


class Sec004(TreeRule):
    """No `sudo`, `su` or `doas`."""

    id = "BSH-SEC-004"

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
                w for w in command_chain(node) if w in ("sudo", "su", "doas")
            ]
            if banned:
                outcome.findings.append(
                    Finding(
                        node.line, node.col, f"`{banned[0]}` raises privileges"
                    )
                )
        return outcome


class Sec005(CommandRule):
    """A secret-like variable is not expanded as an argument to an external command (definition 18)."""

    id = "BSH-SEC-005"  # every external command is in scope: `commands` is empty

    def check_command(self, node, name, args):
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

    id = "BSH-SEC-006"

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
            rest, i = list(args), 0
            while i < len(rest) and literal(rest[i]) in ("-v", "--"):
                i += 2 if literal(rest[i]) == "-v" else 1
            if i >= len(rest):
                continue
            outcome.applicable = True
            if rest[i].static_value() is None:
                outcome.findings.append(
                    Finding(
                        rest[i].line,
                        rest[i].col,
                        "the `printf` format is not a string literal",
                    )
                )
        return outcome


class Sec007(CommandRule):
    """`ssh` and `scp` do not turn off host-key checking."""

    id = "BSH-SEC-007"
    commands = ("ssh", "scp")
    external = False
    UNSAFE = ("stricthostkeychecking=no", "userknownhostsfile=/dev/null")

    def check_command(self, node, name, args):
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
    """Each secret-like variable among the arguments of a command that writes to a file."""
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
    """A secret-like variable is not written to a file unless `umask 077` (or stricter) comes earlier in the script."""

    id = "BSH-SEC-008"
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
        """The lines of each `umask` that is 077 or stricter."""
        return [
            node.line
            for node in calls(tree)
            if effective_command(node)[0] == "umask"
            and any(
                self.MASK.match(literal(a) or "")
                for a in effective_command(node)[1]
            )
        ]
