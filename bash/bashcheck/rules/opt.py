"""OPT: shell options (OPT-001 to OPT-004)."""
from __future__ import annotations

from ..blocks import is_version_guard
from ..commands import calls, effective_command, literal
from ..config import Thresholds
from ..header import header_of
from ..outline import Outline
from ..sources import SourceFile
from ..statements import words_of
from .base import CommandRule, Finding, Outcome, Rule, TreeRule

STRICT_MODE = ["set", "-Eeuo", "pipefail"]
ALLOWED_SHOPT = ("inherit_errexit", "nullglob")


def _guard_index(source: SourceFile, body):
    for i, node in enumerate(body):
        if is_version_guard(node):
            return i
    return None


class Opt001(TreeRule):
    """`set` appears once, as `set -Eeuo pipefail`."""

    id = "BSH-OPT-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        seen_strict = False
        for node in calls(tree):
            if effective_command(node)[0] != "set":
                continue
            outcome.applicable = True
            if words_of(node) == STRICT_MODE:
                if seen_strict:
                    outcome.findings.append(Finding(node.line, node.col, "`set -Eeuo pipefail` appears more than once"))
                seen_strict = True
            else:
                outcome.findings.append(Finding(node.line, node.col, "the only `set` is `set -Eeuo pipefail`"))
        return outcome


class Opt002(CommandRule):
    """`shopt` is used only as `shopt -s inherit_errexit` and `shopt -s nullglob`."""

    id = "BSH-OPT-002"
    commands = ("shopt",)
    external = False  # `shopt` is a builtin

    def check_command(self, node, name, args):
        texts = [literal(a) for a in args]
        names = [t for t in texts[1:] if t is not None]
        if texts[:1] != ["-s"] or not names or any(t not in ALLOWED_SHOPT for t in texts[1:]):
            yield Finding(node.line, node.col, "`shopt` is only for `-s inherit_errexit` and `-s nullglob`")


class Opt003(Rule):
    """Executables run `shopt -s inherit_errexit` straight after the version guard."""

    id = "BSH-OPT-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """An executable has `shopt -s inherit_errexit` straight after the version guard, or anywhere in the file
        when it has no guard."""
        tree = source.outline
        if tree is None or header_of(source).kind == "library" or not tree.script.body:
            return Outcome()
        body = tree.script.body
        guard = _guard_index(source, body)
        if guard is None:
            return Outcome(True, self._without_guard(tree))
        return Outcome(True, self._after_guard(body, guard))

    @staticmethod
    def _without_guard(tree) -> list[Finding]:
        has_it = any(words_of(n)[:3] == ["shopt", "-s", "inherit_errexit"] for n in calls(tree))
        return [] if has_it else [Finding(1, 1, "`shopt -s inherit_errexit` is missing")]

    @staticmethod
    def _after_guard(body: list, guard: int) -> list[Finding]:
        following = body[guard + 1] if guard + 1 < len(body) else None
        if following is not None and words_of(following) == ["shopt", "-s", "inherit_errexit"]:
            return []
        where = following or body[guard]
        return [Finding(where.line, where.col, "`shopt -s inherit_errexit` does not follow the version guard")]


class Opt004(TreeRule):
    """No `alias`."""

    id = "BSH-OPT-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in calls(tree):
            outcome.applicable = True
            if effective_command(node)[0] == "alias":
                outcome.findings.append(Finding(node.line, node.col, "`alias` is not allowed; write a function"))
        return outcome
