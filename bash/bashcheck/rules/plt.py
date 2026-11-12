"""PLT: platforms (PLT-001 to PLT-005)."""
from __future__ import annotations

import re

from ..blocks import functions
from ..commands import calls, command_name, command_word, effective_command, has_short_option, literal
from ..config import Thresholds
from ..externals import external_commands
from ..outline import Node, Outline
from ..sources import SourceFile
from ..statements import expansions, param_name
from ..tables import ABSENT_ON_MACOS
from .base import CommandRule, Finding, Outcome, Rule, TreeRule

NATIVE_WINDOWS_TOOLS = ("docker", "kubectl", "az", "aws", "gcloud", "terraform")
PLATFORMS = ("linux", "macos", "windows", "unknown")
SYSTEM_PATH = re.compile(r"^/(proc|sys)(/|$)|^/etc/os-release$")


def _flag(args, letters=(), longs=()):
    """The first argument that is one of these options (a short letter in a bundle, or a long option)."""
    for a in args:
        text = literal(a)
        if text is None:
            continue
        if any(has_short_option(a, letter) for letter in letters) or any(text == l or text.startswith(l + "=") for l in longs):
            return a
    return None


class Plt001(TreeRule):
    """No command or flag in the portability table (Appendix A)."""

    id = "BSH-PLT-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Report each use of an option that differs between GNU and BSD tools, such as `sed -i`, `date -d`,
        `grep -P`, `find -printf`, `stat` and `base64 -w`, or of a command absent from macOS."""
        outcome = Outcome()
        for node, name, args in external_commands(tree):
            outcome.applicable = True
            problem = None
            if name == "sed":
                problem = _flag(args, "i", ("--in-place",))
                if problem is None:
                    problem = next((a for a in args if (literal(a) or "").startswith("-i")), None)
            elif name == "date":
                problem = _flag(args, "dv", ("--date",))
            elif name == "grep":
                problem = _flag(args, "P", ("--perl-regexp",))
            elif name == "find":
                problem = next((a for a in args if literal(a) in ("-printf", "-regextype")), None)
            elif name == "stat":
                problem = node.words_[0]
            elif name == "base64":
                problem = _flag(args, "wD", ("--wrap",))
            elif name in ABSENT_ON_MACOS:
                problem = node.words_[0]
            if problem is not None:
                outcome.findings.append(Finding(problem.line, problem.col, f"`{name}` as used here differs between systems"))
        return outcome


class Plt002(TreeRule):
    """Platform detection is only inside `detect_platform`, which prints `linux`, `macos`, `windows` or `unknown`."""

    id = "BSH-PLT-002"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        detector = functions(source).get("detect_platform")
        inside = {id(n) for n in detector.walk()} if detector is not None else set()
        if detector is not None:
            outcome.applicable = True
        for node in tree.walk():
            misplaced = self._detection_outside(node, inside)
            if misplaced:
                outcome.applicable = True
                outcome.findings += misplaced
            if node.kind == "test" and any(command_name(c) == "detect_platform" for c in calls(node)):
                outcome.findings.append(Finding(node.line, node.col, "branch on the result of `detect_platform` with `case`"))
        if detector is not None:
            outcome.findings += self._wrong_output(detector)
        outcome.findings.sort(key=lambda f: (f.line, f.column))
        return outcome

    @staticmethod
    def _detection_outside(node: Node, inside) -> list[Finding]:
        """`$OSTYPE`, `$MSYSTEM` and `uname` in a statement that is not inside `detect_platform`."""
        found = []
        for word in node.words():
            for part in expansions(word):
                if param_name(part) in ("OSTYPE", "MSYSTEM") and id(node) not in inside:
                    found.append(Finding(part.line, part.col, f"`{param_name(part)}` is read outside `detect_platform`"))
        if node.kind == "simple" and effective_command(node)[0] == "uname" and id(node) not in inside:
            found.append(Finding(node.line, node.col, "`uname` is used outside `detect_platform`"))
        return found

    @staticmethod
    def _wrong_output(detector: Node) -> list[Finding]:
        """A `printf` or `echo` in `detect_platform` whose value is not one of the four platform names."""
        found = []
        for node in calls(detector):
            if effective_command(node)[0] in ("printf", "echo"):
                args = [w for w in node.words_[1:] if not (literal(w) or "-").startswith("-")]
                value = args[-1].static_value() if args else None
                if value is None or value not in PLATFORMS:
                    found.append(Finding(node.line, node.col, "`detect_platform` prints linux, macos, windows or unknown"))
        return found


class Plt003(TreeRule):
    """No absolute path to a command, and no reads of `/proc`, `/sys` or `/etc/os-release`."""

    id = "BSH-PLT-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "simple":
                word = command_word(node)
                text = literal(word) if word is not None else None
                if text and text.startswith("/"):
                    outcome.applicable = True
                    outcome.findings.append(Finding(word.line, word.col, f"`{text}` is a fixed path to a command; use the name and let PATH find it"))
            for word in node.words():
                value = word.static_value()
                if value is not None and SYSTEM_PATH.match(value):
                    outcome.applicable = True
                    outcome.findings.append(Finding(word.line, word.col, f"`{value}` exists on some systems only"))
        outcome.applicable = outcome.applicable or bool(calls(tree))
        return outcome


class Plt004(CommandRule):
    """A literal argument starting with `/` passed to a native Windows tool needs `MSYS_NO_PATHCONV=1` on that command."""

    id = "BSH-PLT-004"
    commands = NATIVE_WINDOWS_TOOLS

    def check_command(self, node, name, args):
        protected = any(a.text == "MSYS_NO_PATHCONV=1" for a in node.assigns)
        for a in args:
            value = a.static_value()
            if value is not None and value.startswith("/") and not protected:
                yield Finding(a.line, a.col, f"Git Bash rewrites `{value}` for `{name}`; prefix the command with `MSYS_NO_PATHCONV=1`")
                break


class Plt005(CommandRule):
    """No `ln -s`."""

    id = "BSH-PLT-005"
    commands = ("ln",)

    def check_command(self, node, name, args):
        options = []
        for arg in args:
            if literal(arg) == "--":  # after `--` every word is a file name, `-s` included
                break
            options.append(arg)
        if _flag(options, "s", ("--symbolic",)) is not None:
            yield Finding(node.line, node.col, "symbolic links need privileges on Windows; avoid `ln -s`")
