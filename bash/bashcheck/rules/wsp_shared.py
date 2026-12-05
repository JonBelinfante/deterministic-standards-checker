# python-kind: library
"""WSP: what the modules of the family's rules share."""
from __future__ import annotations

__all__ = [
    "LIST_OPERATORS",
    "OWNED_ELSEWHERE",
    "SPACED_REDIRECTS",
    "TIGHT_REDIRECTS",
    "_TEXT",
    "_ARITH_OPENER",
    "_ENCODING",
    "_SPACE",
    "_BLANKS",
    "_NEWLINE",
    "_OP",
    "_CLOSE",
    "_OPEN",
    "_TEST_OPEN",
    "_ARITH",
    "_GROUP",
    "_SUBSHELL",
    "_fault_offset",
    "_Gaps",
    "_operator",
    "_arithmetic_regions",
    "_mask_expansions",
    "common_length",
    "pairs",
]

from abc import abstractmethod
from typing import Iterator, Sequence

from bashcheck.config import Thresholds
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile


_TEXT = 3

_ARITH_OPENER = "$(("

_ENCODING = "utf-8"

_SPACE = " "

_BLANKS = " \t"

_NEWLINE = "\n"

_OP = "op"

_CLOSE = ")"

_OPEN = "("

_TEST_OPEN = "[["

_ARITH = "arith"

_GROUP = "group"

_SUBSHELL = "subshell"


def pairs(
    items: Sequence[tuple[str, int, int, str]],
) -> Iterator[tuple[tuple[str, int, int, str], tuple[str, int, int, str]]]:
    """Each token with the one after it.

    Args:
        items: The tokens of one line.

    Yields:
        Each pair, in order.
    """
    for index in range(1, len(items)):
        yield items[index - 1], items[index]


def common_length(first: str, second: str) -> int:
    """How many characters two texts agree on from their start.

    Args:
        first: One text.
        second: The other.

    Returns:
        The length of the common prefix.
    """
    length = 0
    limit = min(len(first), len(second))
    while length < limit and first[length] == second[length]:
        length += 1
    return length


def _fault_offset(gap_start: int, actual: str, wanted: str) -> int | None:
    """Offset of the first difference between two gaps.

    Args:
        gap_start: The offset of the gap.
        actual: The whitespace found.
        wanted: The whitespace wanted.

    Returns:
        The offset, or None.
    """
    if actual == wanted:
        return None
    return gap_start + common_length(actual, wanted)


class _Gaps(Rule):
    """A rule about whitespace between tokens on one line.

    One finding per line, at the first fault.
    """

    @abstractmethod
    def faults(self, source: SourceFile) -> Iterator[tuple[int, str]]:
        """Give the offset and detail of each wrong gap.

        Args:
            source: The file being judged.

        Returns:
            The offsets in the text, each with its detail.
        """

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the gaps of the file, one finding for each line.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if source.outline is None:
            return Outcome()
        found: dict[int, Finding] = {}
        for offset, detail in self.faults(source):
            line, column = source.position(offset)
            if line not in found or column < found[line].column:
                found[line] = Finding(line, column, detail)
        return Outcome(
            True,
            sorted(
                found.values(),
                key=lambda finding: (finding.line, finding.column),
            ),
        )


LIST_OPERATORS = {"|", "||", "&&", "|&"}

SPACED_REDIRECTS = {">", ">>", "<", "<<<", "&>", "&>>", ">|", "<>"}

TIGHT_REDIRECTS = {">&", "<&", "<<", "<<-"}

OWNED_ELSEWHERE = {
    ";",
    ";;",
    ";&",
    ";;&",
    "&",
    _OPEN,
    _CLOSE,
}  # FMT-008, LAY-004, WSP-005 and the case patterns


def _operator(text: str) -> str:
    """A redirection operator without its file-descriptor prefix.

    Args:
        text: The text.

    Returns:
        The operator: `2>&` gives `>&`.
    """
    return text.lstrip("0123456789")


def _arithmetic_regions(source):
    """Find each one-line `(( ))` and `$(( ))` region.

    Args:
        source: The file being judged.

    Returns:
        The file offset, text and parts of each.
    """
    commands = [
        (source.offset_of(node.line, node.col) + 2, node.text, node.parts)
        for node in source.outline.walk()
        if node.kind == _ARITH and _NEWLINE not in node.text
    ]
    return commands + [
        (
            part.file_start + len(_ARITH_OPENER),
            part.text[len(_ARITH_OPENER) : -2],
            part.inner,
        )
        for part, _ in source.outline.parts()
        if part.kind == _ARITH
        and part.text.startswith(_ARITH_OPENER)
        and _NEWLINE not in part.text
    ]


def _mask_expansions(start, inner, parts):
    """Replace every expansion inside the text by `X`.

    Args:
        start: The offset where it starts.
        inner: The arithmetic text.
        parts: The parts of the arithmetic.

    Returns:
        The text, so only the arithmetic itself is searched.
    """
    masked = list(inner)
    for part in parts:
        if part.kind != "lit":
            for index in range(
                max(part.file_start - start, 0),
                min(part.file_end - start, len(masked)),
            ):
                masked[index] = "X"
    return "".join(masked)
