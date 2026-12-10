# python-kind: library
"""SEC: security (SEC-001 and SEC-002)."""
from __future__ import annotations

__all__ = ["Sec001", "Sec002"]

import re
from typing import Iterable

from bashcheck.commands import (
    calls,
    effective_command,
    has_short_option,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Part, Word
from bashcheck.rules.base import CommandRule, Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import iter_parts, param_name


_LITERAL = "lit"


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


def _dry_run(text: str | None) -> bool:
    """Say whether an argument of `mktemp` asks for a name only.

    Args:
        text: The literal text of the argument, or None.

    Returns:
        True for `--dry-run`, or a group of short options with `u`.
    """
    if text is None:
        return False
    if text == "--dry-run":
        return True
    return text.startswith("-") and not text.startswith("--") and "u" in text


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
        args = effective_command(node)[1]
        found = []
        if any(_dry_run(literal(arg)) for arg in args):
            found.append(
                Finding(
                    node.line,
                    node.col,
                    "`mktemp -u` only makes up a name, so the file is never "
                    "made or cleaned up",
                )
            )
        template = _template(args)
        if template is None or not _template_tail(template).endswith("XXXXXX"):
            found.append(
                Finding(
                    node.line,
                    node.col,
                    "`mktemp` needs a template ending in XXXXXX",
                )
            )
        return found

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
