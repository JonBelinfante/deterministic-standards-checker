"""HDR: the header (HDR-001 to HDR-005)."""
from __future__ import annotations

import re

from ..config import Thresholds
from ..header import FIELD_NAMES, header_of
from ..sources import SourceFile
from .base import Finding, Outcome, Rule

SHEBANG = "#!/usr/bin/env bash"
SUPPRESSION = re.compile(
    r"shellcheck\s+disable|nolint|noqa|nosec|nosemgrep|pylint:\s*disable|type:\s*ignore|fmt:\s*(off|skip)|"
    r"checkov:skip|trivy:ignore|lint:\s*disable|eslint-disable", re.I)


class Hdr001(Rule):
    """An executable's first line is exactly `#!/usr/bin/env bash`. A library has no shebang."""

    id = "BSH-HDR-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.text:
            return Outcome()
        header = header_of(source)
        if header.kind == "library":
            if header.shebang is not None:
                return Outcome(True, [Finding(1, 1, "a library has no shebang")])
            return Outcome(True)
        if header.shebang != SHEBANG:
            return Outcome(True, [Finding(1, 1, f"the first line is not exactly `{SHEBANG}`")])
        return Outcome(True)


class Hdr002(Rule):
    """The header declares `# script-kind: executable` or `# script-kind: library`."""

    id = "BSH-HDR-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.text:
            return Outcome()
        field = header_of(source).field("script-kind")
        if field is None:
            return Outcome(True, [Finding(1, 1, "the header does not declare `# script-kind:`")])
        if field.value not in ("executable", "library"):
            return Outcome(True, [Finding(field.line, 1, "script-kind is `executable` or `library`")])
        return Outcome(True)


class Hdr003(Rule):
    """The header has a `# Purpose:` line."""

    id = "BSH-HDR-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.text:
            return Outcome()
        field = header_of(source).field("Purpose")
        if field is None:
            return Outcome(True, [Finding(1, 1, "the header has no `# Purpose:` line")])
        if not field.value:
            return Outcome(True, [Finding(field.line, 1, "the `# Purpose:` line says nothing")])
        return Outcome(True)


class Hdr004(Rule):
    """Executables also have `# Usage:` and `# Exit codes:`, and the header lines are in order."""

    id = "BSH-HDR-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.text:
            return Outcome()
        header = header_of(source)
        findings = []
        if header.kind != "library":
            for name in ("Usage", "Exit codes"):
                if header.field(name) is None:
                    findings.append(Finding(1, 1, f"an executable's header has no `# {name}:` line"))
        position = -1
        for field in header.fields:
            index = FIELD_NAMES.index(field.name)
            if index < position:
                findings.append(Finding(field.line, 1, f"`# {field.name}:` is out of order; the order is {', '.join(FIELD_NAMES)}"))
            position = max(position, index)
        return Outcome(True, findings)


class Hdr005(Rule):
    """No suppression comments for any tool."""

    id = "BSH-HDR-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        if tree is None or not tree.comments:
            return Outcome()
        findings = [Finding(c.line, c.col, "a comment that switches a check off is not allowed")
                    for c in tree.comments if SUPPRESSION.search(c.text)]
        return Outcome(True, findings)
