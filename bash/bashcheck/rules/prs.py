# python-kind: library
"""PRS: whether the file can be read at all (PRS-001, PRS-002)."""
from __future__ import annotations

__all__ = ["Prs001", "Prs002"]

from bashcheck.config import Thresholds
from bashcheck.rules.base import Finding, Outcome, Rule, plural
from bashcheck.sources import SourceFile


class Prs001(Rule):
    """The file must parse, or it fails under this rule.

    See definition 1.
    """

    rule_id = "BSH-PRS-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-PRS-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome(applicable=True)
        error = source.parse_error
        if error is not None:
            outcome.findings.append(
                Finding(
                    error.line,
                    error.col,
                    "the file does not parse: " + error.message,
                )
            )
        return outcome


class Prs002(Rule):
    """UTF-8, no byte-order mark, LF endings and a final newline."""

    rule_id = "BSH-PRS-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-PRS-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        raw = source.raw
        outcome = Outcome(applicable=True)

        def add(offset: int, detail: str) -> None:
            line, column = source.raw_position(offset)
            outcome.findings.append(Finding(line, column, detail))

        if source.has_bom:
            add(0, "the file starts with a byte-order mark")
        invalid = _first_invalid_utf8(raw)
        if invalid >= 0:
            add(invalid, "the file is not valid UTF-8")
        carriage_returns = raw.count(b"\r")
        if carriage_returns:
            add(
                raw.index(b"\r"),
                "the file contains "
                f"{plural(carriage_returns, 'carriage return')}; "
                "line endings must be LF",
            )
        if not raw:
            add(0, "the file is empty; it must end with a newline")
        elif not raw.endswith(b"\n"):
            add(len(raw), "the file does not end with a newline")
        # Extra blank lines at the end of the file are WSP-002's
        # concern.
        return outcome


def _first_invalid_utf8(raw: bytes) -> int:
    """Find the first byte that is not part of valid UTF-8.

    Args:
        raw: The bytes of the file.

    Returns:
        Its offset, or -1.
    """
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as error:
        return error.start
    return -1
