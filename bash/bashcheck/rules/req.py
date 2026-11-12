"""REQ: the list of required commands (REQ-001 to REQ-004)."""
from __future__ import annotations

import re

from ..blocks import functions
from ..commands import calls, command_name, effective_command, literal
from ..config import Thresholds
from ..externals import external_commands
from ..header import header_of
from ..sources import SourceFile
from ..statements import after_locals, function_body
from .base import Finding, Outcome, Rule

NAME = re.compile(r"^[A-Za-z0-9._+\-]+$")


class Req001(Rule):
    """The header has a `# Requires:` line: commands, space-separated, in alphabetical order, or `none`."""

    id = "BSH-REQ-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.text:
            return Outcome()
        field = header_of(source).field("Requires")
        if field is None:
            return Outcome(True, [Finding(1, 1, "the header has no `# Requires:` line")])
        words = field.value.split()
        if not words:
            return Outcome(True, [Finding(field.line, 1, "the `# Requires:` line is empty; write `none` if nothing is needed")])
        if words == ["none"]:
            return Outcome(True)
        if "none" in words or not all(NAME.match(w) for w in words):
            return Outcome(True, [Finding(field.line, 1, "`# Requires:` is command names separated by spaces, or `none`")])
        if words != sorted(set(words)):
            return Outcome(True, [Finding(field.line, 1, "the commands in `# Requires:` are not in alphabetical order, without repeats")])
        return Outcome(True)


def used_names(tree) -> set[str]:
    """Commands the script runs, plus the names it hands to `find -exec` and `xargs` (listing those is allowed)."""
    names = {name for _, name, _ in external_commands(tree)}
    for node in calls(tree):
        name, args = effective_command(node)
        texts = [literal(a) for a in args]
        if name == "find":
            for i, t in enumerate(texts):
                if t in ("-exec", "-execdir", "-ok", "-okdir") and i + 1 < len(texts) and texts[i + 1]:
                    names.add(texts[i + 1])
        elif name == "xargs":
            rest = [t for t in texts if t is not None and not t.startswith("-")]
            if rest:
                names.add(rest[0])
    return names


class Req002(Rule):
    """Every external command the script runs is listed (definition 17)."""

    id = "BSH-REQ-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        listed = header_of(source).requires
        if tree is None or listed is None:
            return Outcome()
        outcome = Outcome(True)
        seen: set[str] = set()
        for node, name, _ in external_commands(tree):
            if name not in listed and name not in seen:
                seen.add(name)
                outcome.findings.append(Finding(node.line, node.col, f"`{name}` is run but not listed in `# Requires:`"))
        return outcome


class Req003(Rule):
    """Every listed command is used (definition 17, with `-exec` and `xargs` names counted as used)."""

    id = "BSH-REQ-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        field = header_of(source).field("Requires")
        if tree is None or field is None:
            return Outcome()
        used = used_names(tree)
        findings = [Finding(field.line, 1, f"`{name}` is listed in `# Requires:` but never run")
                    for name in (header_of(source).requires or []) if name not in used]
        return Outcome(True, findings)


class Req004(Rule):
    """`main` starts with `require_commands` and exactly the `Requires:` list."""

    id = "BSH-REQ-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        main = functions(source).get("main")
        if main is None:
            return Outcome()
        listed = header_of(source).requires
        statements = after_locals(function_body(main))
        first = statements[0] if statements else None
        if first is not None and first.kind == "simple" and command_name(first) == "require_commands":
            given = [w.static_value() for w in first.words_[1:]]
            if listed is not None and given == listed:
                return Outcome(True)
        where = first or main
        return Outcome(True, [Finding(where.line, where.col, "`main` does not start with `require_commands` and the `# Requires:` list")])
