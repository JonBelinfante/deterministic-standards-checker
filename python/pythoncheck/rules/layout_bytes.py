# python-kind: library
"""The layout rules (LAY) about bytes, line endings and white space.

They judge the encoding, the line endings, the indentation and the white
space at the ends of lines. The first two read the bytes, and the others
read the text.
"""

__all__ = [
    "Indentation",
    "LineEndings",
    "NoByteOrderMark",
    "RULES",
    "TrailingSpace",
]

from pythoncheck.rules import base
from pythoncheck.sources import Source

BOM_BYTES = 3
INDENT_STEP = 4


class NoByteOrderMark(base.Rule):
    """LAY-001: the file is UTF-8 with no byte order mark."""

    rule_id = "PYT-LAY-001"

    def check_source(self, source: Source) -> base.Outcome:
        """Report a byte order mark.

        And the first byte that is not UTF-8.

        Args:
            source: The file being judged.

        Returns:
            A byte order mark, and the first byte that is not UTF-8.
        """
        decoded = source.parsed.decoded
        found = []
        if decoded.bom:
            found.append(base.Finding(1, 1, "the file has a byte order mark"))
        if decoded.fault is not None:
            line, column = decoded.fault
            found.append(base.Finding(
                line, column + 1, "the bytes are not valid UTF-8"))
        return base.Outcome(True, tuple(found))


class LineEndings(base.Rule):
    """LAY-002: lines end in LF only."""

    rule_id = "PYT-LAY-002"

    def check_source(self, source: Source) -> base.Outcome:
        """Report the first carriage return.

        Args:
            source: The file being judged.

        Returns:
            The first carriage return.
        """
        decoded = source.parsed.decoded
        if not decoded.cr:
            return base.Outcome(True)
        data = source.data[BOM_BYTES:] if decoded.bom else source.data
        raw_lines = enumerate(data.splitlines(keepends=True), 1)
        number, raw = next(
            (line_number, raw_line)
            for line_number, raw_line in raw_lines
            if raw_line.endswith((b"\r\n", b"\r"))
        )
        body = raw.rstrip(b"\r\n").decode("utf-8", "ignore")
        found = base.Finding(
            number, len(body) + 1,
            "a line ends with a carriage return, and lines must end in LF "
            "only",
        )
        return base.Outcome(True, (found,))


def string_lines(source: Source) -> set[object]:
    """Give the numbers of the lines.

    That are inside a multi-line string.

    The first line of a string is code, and the lines after it are text.
    Without tokens, no line is known to be inside one.

    Args:
        source: The file being judged.

    Returns:
        The numbers of the lines that are inside a multi-line string.
    """
    split = source.parsed.tokens
    found: set[object] = set()
    for token in split.tokens if split is not None else ():
        if token.kind in ("STRING", "FSTRING_MIDDLE"):
            found.update(range(token.start[0] + 1, token.end[0] + 1))
    return found


def leading(line: str) -> str:
    """Give the white space at the start of a line.

    Args:
        line: The line.

    Returns:
        The white space at the start of a line.
    """
    return line[:len(line) - len(line.lstrip(" \t"))]


class Indentation(base.Rule):
    """LAY-003: indentation is spaces only, in steps of four."""

    rule_id = "PYT-LAY-003"

    def check_source(self, source: Source) -> base.Outcome:
        """Report the first line indented with a tab.

        And each block that is not four spaces deeper than the block
        around it.

        Args:
            source: The file being judged.

        Returns:
            The first line indented with a tab, and each block that is
            not four spaces deeper than the block around it.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        found = self.tab_findings(source) + self.step_findings(source)
        return base.Outcome(True, tuple(found))

    def tab_findings(self, source: Source) -> list[base.Finding]:
        """Report the first line that has a tab before its text.

        Args:
            source: The file being judged.

        Returns:
            The first line that has a tab before its text.
        """
        inside = string_lines(source)
        for number, line in enumerate(source.lines, 1):
            if number not in inside and "\t" in leading(line):
                column = leading(line).index("\t") + 1
                return [base.Finding(
                    number, column, "a line is indented with a tab")]
        return []

    def step_findings(self, source: Source) -> list[base.Finding]:
        """Report each block whose indent is not four more than its parent.

        Args:
            source: The file being judged.

        Returns:
            Each block whose indent is not four more than its parent.
        """
        split = source.parsed.tokens
        if split is None:
            return []
        found = []
        levels = [0]
        for token in split.tokens:
            if token.kind == "INDENT":
                width = len(token.text)
                spaces = "\t" not in token.text
                if spaces and width - levels[-1] != INDENT_STEP:
                    found.append(base.Finding(
                        token.start[0], 1,
                        "a block is not indented four spaces more than the "
                        "block around it"))
                levels.append(width)
            elif token.kind == "DEDENT":
                levels.pop()
        return found


class TrailingSpace(base.Rule):
    """LAY-004: no trailing white space, and one newline at the end."""

    rule_id = "PYT-LAY-004"

    def check_source(self, source: Source) -> base.Outcome:
        """Report white space at the end of a line.

        A missing newline at the end of the file, and a blank line after
        the last newline.

        Args:
            source: The file being judged.

        Returns:
            The result.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        found = []
        for number, line in enumerate(source.lines, 1):
            kept = line.rstrip(" \t")
            if len(kept) != len(line):
                found.append(base.Finding(
                    number, len(kept) + 1, "a line ends with white space"))
        return base.Outcome(True, tuple(found + self.end_findings(source)))

    def end_findings(self, source: Source) -> list[base.Finding]:
        """Judge the end of the file.

        Args:
            source: The file being judged.

        Returns:
            The end of the file.
        """
        text = source.text
        if not text:
            return []
        if not text.endswith("\n"):
            last = source.lines[-1]
            return [base.Finding(
                len(source.lines), len(last) + 1,
                "the file does not end with a newline")]
        if text.endswith("\n\n"):
            kept = text.rstrip("\n")
            first_blank = kept.count("\n") + 2 if kept else 1
            return [base.Finding(
                first_blank, 1, "the file ends with more than one newline")]
        return []


RULES = (NoByteOrderMark, LineEndings, Indentation, TrailingSpace)
