# python-kind: library
"""The layout rules that judge the bytes: LAY-001, LAY-002 and LAY-006.

They read the table of lines and the text that `syntax/decode.py` made,
never the tokens. LAY-001 judges a file in every state, because a bad
byte may also be a syntax error. LAY-002 also judges a file that is not
UTF-8 (Java decisions 005 and 013, Q70 and Q117).
"""

__all__ = ["Lay001", "Lay002", "Lay006", "RULES"]

from typing import override

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax.parse import MODULE, NEWER, NOT_PARSED, NOT_UTF8, PARSED

# U+202A to U+202E and U+2066 to U+2069 (Trojan Source).
_BIDI = frozenset(range(0x202A, 0x202F)) | frozenset(range(0x2066, 0x206A))
_ALLOWED_CONTROL = frozenset((0x09, 0x0A, 0x0D))
_C0_END = 0x20
_DEL = 0x7F
_C1_END = 0xA0
_CR_ENDS = ("\r", "\r\n")


class Lay001(base.Rule):
    """JAV-LAY-001: the file is valid UTF-8 with no byte order mark."""

    rule_id = "JAV-LAY-001"
    states = (PARSED, NEWER, NOT_PARSED, NOT_UTF8, MODULE)

    @override
    def check_source(self, source: Source) -> base.Outcome:
        decoded = source.parsed.decoded
        if not decoded.valid:
            return base.report(
                [base.Finding(1, 1, "the bytes are not valid UTF-8")]
            )
        if decoded.bom:
            return base.report(
                [base.Finding(1, 1, "the file starts with a byte order mark")]
            )
        return base.report([])


class Lay002(base.Rule):
    """JAV-LAY-002: lines end in LF only."""

    rule_id = "JAV-LAY-002"
    states = (PARSED, NOT_UTF8)

    @override
    def check_source(self, source: Source) -> base.Outcome:
        lines = source.parsed.decoded.lines
        found = []
        for index, end in enumerate(lines.ends):
            if end in _CR_ENDS:
                width = (
                    lines.starts[index + 1] - lines.starts[index] - len(end)
                )
                found.append(
                    base.Finding(
                        index + 1,
                        width + 1,
                        "a line ends with a carriage return",
                    )
                )
        return base.report(found)


def _fault(code: int) -> str | None:
    # Name the fault of a character, or None when it is allowed.
    if code in _BIDI:
        return "a bidirectional-override character"
    if code in _ALLOWED_CONTROL:
        return None
    if code < _C0_END or _DEL <= code < _C1_END:
        return "a control character"
    return None


class Lay006(base.Rule):
    """JAV-LAY-006: no bidirectional override, no control character."""

    rule_id = "JAV-LAY-006"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        decoded = source.parsed.decoded
        found = []
        for offset, char in enumerate(decoded.text):
            detail = _fault(ord(char))
            if detail is not None:
                line, column = decoded.lines.position(offset)
                found.append(
                    base.Finding(line, column, f"the file contains {detail}")
                )
        return base.report(found)


RULES: tuple[type[base.Rule], ...] = (Lay001, Lay002, Lay006)
