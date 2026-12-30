# python-kind: library
"""The layout rules that judge lines: LAY-003, LAY-004 and LAY-005.

Lines end at CR, LF and CR LF and are split by `syntax/decode.py`; a
column counts code points (Java decision 013).
"""

__all__ = ["Lay003", "Lay004", "Lay005", "RULES"]

from typing import override

from javacheck import literals
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax.ascii import DIGITS, LETTERS, fold

_SECOND_LAST = -2

_BLANKS = " \t\f"
_LONGEST = 100
_SCHEME = LETTERS | DIGITS | frozenset("+-.")
_WEB = ("http", "https")
_EXEMPT_WORDS = ("package", "import")
_DOUBLED_AT = 3  # the last line, the empty line before it and one more


class Lay003(base.Rule):
    """JAV-LAY-003: the file contains no tab character."""

    rule_id = "JAV-LAY-003"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        found = []
        for number, line in enumerate(source.lines, 1):
            column = line.find("\t")
            if column >= 0:
                found.append(
                    base.Finding(number, column + 1, "the line contains a tab")
                )
        return base.report(found)


def _ending_faults(source: Source) -> list[base.Finding]:
    # The missing or doubled final newline, if any.
    decoded = source.parsed.decoded
    table = decoded.lines
    last = len(table.starts)
    start = table.starts[-1]
    if start < len(decoded.text):
        width = len(decoded.text) - start
        return [
            base.Finding(
                last, width + 1, "the file does not end with a newline"
            )
        ]
    if (
        last >= _DOUBLED_AT
        and table.starts[_SECOND_LAST] + len(table.ends[_SECOND_LAST]) == start
    ):
        return [
            base.Finding(
                last - 1, 1, "the file ends with more than one newline"
            )
        ]
    return []


class Lay004(base.Rule):
    """JAV-LAY-004: no trailing white space; one final newline."""

    rule_id = "JAV-LAY-004"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        found = []
        for number, line in enumerate(source.lines, 1):
            kept = len(line.rstrip(_BLANKS))
            if kept < len(line):
                found.append(
                    base.Finding(
                        number, kept + 1, "the line ends with white space"
                    )
                )
        return base.report(found + _ending_faults(source))


def _is_web_url_line(line: str) -> bool:
    # Say whether a line is a marker and one http or https URL.
    if not literals.is_only_url(line):
        return False
    head = line.partition("://")[0]
    start = len(head)
    while start > 0 and head[start - 1] in _SCHEME:
        start -= 1
    return fold(head[start:]) in _WEB


def _exempt_lines(source: Source) -> set[int]:
    # The lines of `package` and `import` and inside text blocks.
    parsed = source.parsed
    where = parsed.decoded.lines.position
    exempt: set[int] = set()
    seen: set[int] = set()
    for token in parsed.tokens:
        first, _ = where(token.start)
        if token.kind == "textblock":
            last, _ = where(token.end - 1)
            exempt.update(range(first + 1, last))
        elif (
            first not in seen
            and token.kind == "keyword"
            and token.text in _EXEMPT_WORDS
        ):
            exempt.add(first)
        seen.add(first)
    return exempt


class Lay005(base.Rule):
    """JAV-LAY-005: no line is longer than 100 characters."""

    rule_id = "JAV-LAY-005"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        exempt = _exempt_lines(source)
        found = []
        for number, line in enumerate(source.lines, 1):
            if len(line) <= _LONGEST or number in exempt:
                continue
            if not _is_web_url_line(line):
                found.append(
                    base.Finding(number, _LONGEST + 1, "the line is too long")
                )
        return base.report(found)


RULES: tuple[type[base.Rule], ...] = (Lay003, Lay004, Lay005)
