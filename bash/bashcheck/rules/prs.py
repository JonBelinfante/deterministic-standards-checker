"""PRS: can the file be read at all? (PRS-001, PRS-002)"""
from __future__ import annotations

from ..config import Thresholds
from ..sources import SourceFile
from .base import Finding, Outcome, Rule, plural


class Prs001(Rule):
    """The file must parse. Unparseable input fails under this rule (definition 1)."""

    id = "BSH-PRS-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome(applicable=True)
        error = source.parse_error
        if error is not None:
            outcome.findings.append(Finding(error.line, error.col, "the file does not parse: " + error.message))
        return outcome


class Prs002(Rule):
    """UTF-8, no byte-order mark, LF line endings, and the file ends with a newline."""

    id = "BSH-PRS-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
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
            add(raw.index(b"\r"), f"the file contains {plural(carriage_returns, 'carriage return')}; line endings must be LF")
        if not raw:
            add(0, "the file is empty; it must end with a newline")
        elif not raw.endswith(b"\n"):
            add(len(raw), "the file does not end with a newline")
        # Extra blank lines at the end of the file are WSP-002's concern.
        return outcome


def _first_invalid_utf8(raw: bytes) -> int:
    """Offset of the first byte that is not part of valid UTF-8, or -1."""
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as error:
        return error.start
    return -1
