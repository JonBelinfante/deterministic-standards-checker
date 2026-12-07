# python-kind: library
"""PLT: platforms (PLT-001 to PLT-005)."""
from __future__ import annotations

__all__ = [
    "NATIVE_WINDOWS_TOOLS",
    "PLATFORMS",
    "Plt001",
    "Plt002",
    "Plt003",
    "Plt004",
    "Plt005",
    "SYSTEM_PATH",
    "TOOL_PROBLEMS",
]

import re
from typing import Iterable

from bashcheck.blocks import functions
from bashcheck.commands import (
    calls,
    command_name,
    command_word,
    effective_command,
    has_short_option,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.externals import external_commands
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import CommandRule, Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import expansions, param_name
from bashcheck.tables import ABSENT_ON_MACOS

NATIVE_WINDOWS_TOOLS = (
    "docker",
    "kubectl",
    "az",
    "aws",
    "gcloud",
    "terraform",
)
PLATFORMS = ("linux", "macos", "windows", "unknown")
SYSTEM_PATH = re.compile(r"^/(proc|sys)(/|$)|^/etc/os-release$")


def _flag(args, letters=(), longs=()):
    """The first argument that is one of these options.

    An option is a short letter in a bundle, or a long option.

    Args:
        args: The arguments of the command.
        letters: The short letters.
        longs: The long options.

    Returns:
        The argument, or None.
    """
    for arg in args:
        text = literal(arg)
        if text is None:
            continue
        if any(has_short_option(arg, letter) for letter in letters) or any(
            text == option or text.startswith(option + "=") for option in longs
        ):
            return arg
    return None


def _sed_problem(node, args: list[Word]):
    problem = _flag(args, "i", ("--in-place",))
    return (
        problem
        if problem is not None
        else next(
            (arg for arg in args if (literal(arg) or "").startswith("-i")),
            None,
        )
    )


def _find_problem(node, args: list[Word]):
    return next(
        (arg for arg in args if literal(arg) in ("-printf", "-regextype")),
        None,
    )


def _command_word(node, args: list[Word]):
    return node.words_[0]


def _flag_problem(letters: str, longs: tuple[str, ...]):
    return lambda node, args: _flag(args, letters, longs)


# Tools whose options differ between GNU and BSD: name -> function(node,
# args) giving the word that differs, or None.
TOOL_PROBLEMS = {
    "sed": _sed_problem,
    "date": _flag_problem("dv", ("--date",)),
    "grep": _flag_problem("P", ("--perl-regexp",)),
    "find": _find_problem,
    "stat": _command_word,
    "base64": _flag_problem("wD", ("--wrap",)),
}


def _problem(node, name: str, args: list[Word]):
    """The word that differs between systems in a GNU or BSD tool call.

    Args:
        node: The syntax node.
        name: The command name.
        args: The arguments of the command.

    Returns:
        The word, or None.
    """
    check = TOOL_PROBLEMS.get(name)
    if check is not None:
        return check(node, args)
    return node.words_[0] if name in ABSENT_ON_MACOS else None


class Plt001(TreeRule):
    """No command or flag in the portability table (Appendix A)."""

    rule_id = "BSH-PLT-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Report each use of an option that differs between systems.

        Such as `sed -i`, `date -d`, `grep -P`, `find -printf`, `stat`
        and `base64 -w`, or a command absent from macOS.

        Args:
            tree: The parsed file.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node, name, args in external_commands(tree):
            outcome.applicable = True
            problem = _problem(node, name, args)
            if problem is not None:
                outcome.findings.append(
                    Finding(
                        problem.line,
                        problem.col,
                        f"`{name}` as used here differs between systems",
                    )
                )
        return outcome


def _detection_outside(node: Node, inside) -> list[Finding]:
    """Platform detection outside `detect_platform`.

    That is `$OSTYPE`, `$MSYSTEM` and `uname`.

    Args:
        node: The syntax node.
        inside: The identities of the nodes inside `detect_platform`.

    Returns:
        The findings.
    """
    found = []
    for word in node.words():
        found += [
            Finding(
                part.line,
                part.col,
                f"`{param_name(part)}` is read outside `detect_platform`",
            )
            for part in expansions(word)
            if param_name(part) in ("OSTYPE", "MSYSTEM")
            and id(node) not in inside
        ]
    if (
        node.kind == "simple"
        and effective_command(node)[0] == "uname"
        and id(node) not in inside
    ):
        found.append(
            Finding(
                node.line,
                node.col,
                "`uname` is used outside `detect_platform`",
            )
        )
    return found


def _branches_on_detector(node: Node) -> bool:
    return node.kind == "test" and any(
        command_name(command) == "detect_platform" for command in calls(node)
    )


def _wrong_output(detector: Node) -> list[Finding]:
    """Output of `detect_platform` that is not a platform name.

    A `printf` or `echo` must give one of the four platform names.

    Args:
        detector: The `detect_platform` function.

    Returns:
        The findings.
    """
    found = []
    for node in calls(detector):
        if effective_command(node)[0] in ("printf", "echo"):
            args = [
                word
                for word in node.words_[1:]
                if not (literal(word) or "-").startswith("-")
            ]
            value = args[-1].static_value() if args else None
            if value not in PLATFORMS:
                found.append(
                    Finding(
                        node.line,
                        node.col,
                        "`detect_platform` prints linux, macos, "
                        "windows or unknown",
                    )
                )
    return found


def _branch_wanted(node: Node) -> Finding:
    """A branch on the platform that does not use `case`.

    Args:
        node: The syntax node.

    Returns:
        The finding.
    """
    return Finding(
        node.line,
        node.col,
        "branch on the result of `detect_platform` with `case`",
    )


class Plt002(TreeRule):
    """Platform detection is only inside `detect_platform`.

    That function prints `linux`, `macos`, `windows` or `unknown`.
    """

    rule_id = "BSH-PLT-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-PLT-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        detector = functions(source).get("detect_platform")
        inside = (
            {id(member) for member in detector.walk()}
            if detector is not None
            else set()
        )
        if detector is not None:
            outcome.applicable = True
        for node in tree.walk():
            misplaced = _detection_outside(node, inside)
            if misplaced:
                outcome.applicable = True
                outcome.findings += misplaced
            if _branches_on_detector(node):
                outcome.findings.append(_branch_wanted(node))
        if detector is not None:
            outcome.findings += _wrong_output(detector)
        outcome.findings.sort(
            key=lambda finding: (finding.line, finding.column)
        )
        return outcome


def _command_path(node) -> list[Finding]:
    """A command written as a fixed path, such as `/usr/bin/tar`.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    if node.kind != "simple":
        return []
    word = command_word(node)
    text = literal(word) if word is not None else None
    if text and text.startswith("/"):
        return [
            Finding(
                word.line,
                word.col,
                f"`{text}` is a fixed path to a command; use the "
                "name and let PATH find it",
            )
        ]
    return []


def _system_paths(node) -> list[Finding]:
    """A word that is a path which exists on some systems only.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    return [
        Finding(
            word.line,
            word.col,
            f"`{word.static_value()}` exists on some systems only",
        )
        for word in node.words()
        if word.static_value() is not None
        and SYSTEM_PATH.match(word.static_value())
    ]


class Plt003(TreeRule):
    """No absolute path to a command, and no reads of system-only paths.

    Those are `/proc`, `/sys` and `/etc/os-release`.
    """

    rule_id = "BSH-PLT-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-PLT-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            found = _command_path(node) + _system_paths(node)
            if found:
                outcome.applicable = True
                outcome.findings += found
        outcome.applicable = outcome.applicable or bool(calls(tree))
        return outcome


class Plt004(CommandRule):
    """A `/` argument to a Windows tool needs `MSYS_NO_PATHCONV=1`.

    This applies to a literal argument, with the setting on that
    command.
    """

    rule_id = "BSH-PLT-004"
    commands = NATIVE_WINDOWS_TOOLS

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge the file against BSH-PLT-004.

        Args:
            node: The command.
            name: The name of the command.
            args: The arguments of the command.

        Yields:
            The findings.
        """
        protected = any(
            arg.text == "MSYS_NO_PATHCONV=1" for arg in node.assigns
        )
        for arg in args:
            value = arg.static_value()
            if value is not None and value.startswith("/") and not protected:
                yield Finding(
                    arg.line,
                    arg.col,
                    f"Git Bash rewrites `{value}` for `{name}`; "
                    "prefix the command with `MSYS_NO_PATHCONV=1`",
                )
                break


class Plt005(CommandRule):
    """No `ln -s`."""

    rule_id = "BSH-PLT-005"
    commands = ("ln",)

    def check_command(
        self, node: Node, name: str, args: list[Word]
    ) -> Iterable[Finding]:
        """Judge the file against BSH-PLT-005.

        Args:
            node: The command.
            name: The name of the command.
            args: The arguments of the command.

        Yields:
            The findings.
        """
        options = []
        for arg in args:
            if (
                literal(arg) == "--"
            ):  # after `--` every word is a file name, `-s` included
                break
            options.append(arg)
        if _flag(options, "s", ("--symbolic",)) is not None:
            yield Finding(
                node.line,
                node.col,
                "symbolic links need privileges on Windows; avoid `ln -s`",
            )
