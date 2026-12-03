# python-kind: library
"""HDR: the header (HDR-001 to HDR-005)."""
from __future__ import annotations

__all__ = [
    "Hdr001",
    "Hdr002",
    "Hdr003",
    "Hdr004",
    "Hdr005",
    "SHEBANG",
    "SUPPRESSION",
]

import re

from bashcheck.config import Thresholds
from bashcheck.header import FIELD_NAMES, header_of
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile

_LIBRARY = "library"

SHEBANG = "#!/usr/bin/env bash"
SUPPRESSION = re.compile(
    r"shellcheck\s+disable|nolint|noqa|nosec|nosemgrep|pylint:\s*disable|type:\s*ignore|fmt:\s*(off|skip)|"
    r"checkov:skip|trivy:ignore|lint:\s*disable|eslint-disable",
    re.I,
)


class Hdr001(Rule):
    """An executable's first line is exactly `#!/usr/bin/env bash`.

    A library has no shebang.
    """

    id = "BSH-HDR-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-HDR-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.text:
            return Outcome()
        header = header_of(source)
        if header.kind == _LIBRARY:
            if header.shebang is not None:
                return Outcome(
                    True, [Finding(1, 1, "a library has no shebang")]
                )
            return Outcome(True)
        if header.shebang != SHEBANG:
            return Outcome(
                True,
                [Finding(1, 1, f"the first line is not exactly `{SHEBANG}`")],
            )
        return Outcome(True)


class Hdr002(Rule):
    """The header declares the kind of the script.

    The header declares `# script-kind: executable` or `# script-kind:
    library`.
    """

    id = "BSH-HDR-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-HDR-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.text:
            return Outcome()
        field = header_of(source).field("script-kind")
        if field is None:
            return Outcome(
                True,
                [
                    Finding(
                        1, 1, "the header does not declare `# script-kind:`"
                    )
                ],
            )
        if field.value not in ("executable", _LIBRARY):
            return Outcome(
                True,
                [
                    Finding(
                        field.line,
                        1,
                        "script-kind is `executable` or `library`",
                    )
                ],
            )
        return Outcome(True)


class Hdr003(Rule):
    """The header has a `# Purpose:` line."""

    id = "BSH-HDR-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-HDR-003.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.text:
            return Outcome()
        field = header_of(source).field("Purpose")
        if field is None:
            return Outcome(
                True, [Finding(1, 1, "the header has no `# Purpose:` line")]
            )
        if not field.value:
            return Outcome(
                True,
                [Finding(field.line, 1, "the `# Purpose:` line says nothing")],
            )
        return Outcome(True)


class Hdr004(Rule):
    """Executables have `# Usage:` and `# Exit codes:`, in order.

    Executables also have `# Usage:` and `# Exit codes:`, and the header
    lines are in order.
    """

    id = "BSH-HDR-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-HDR-004.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.text:
            return Outcome()
        header = header_of(source)
        findings = []
        if header.kind != _LIBRARY:
            for name in ("Usage", "Exit codes"):
                if header.field(name) is None:
                    findings.append(
                        Finding(
                            1,
                            1,
                            f"an executable's header has no `# {name}:` line",
                        )
                    )
        position = -1
        for field in header.fields:
            index = FIELD_NAMES.index(field.name)
            if index < position:
                findings.append(
                    Finding(
                        field.line,
                        1,
                        f"`# {field.name}:` is out of order; the "
                        f"order is {', '.join(FIELD_NAMES)}",
                    )
                )
            position = max(position, index)
        return Outcome(True, findings)


class Hdr005(Rule):
    """No suppression comments for any tool."""

    id = "BSH-HDR-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-HDR-005.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.comments:
            return Outcome()
        findings = [
            Finding(
                comment.line,
                comment.col,
                "a comment that switches a check off is not allowed",
            )
            for comment in tree.comments
            if SUPPRESSION.search(comment.text)
        ]
        return Outcome(True, findings)
