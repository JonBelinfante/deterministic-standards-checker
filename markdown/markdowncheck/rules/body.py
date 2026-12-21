# python-kind: library
"""The BODY rules: code, bullets, images, bare URLs and tables."""

__all__ = [
    "Body001",
    "Body002",
    "Body003",
    "Body004",
    "Body005",
    "Body006",
    "Body007",
    "RULES",
]

from abc import abstractmethod
from collections.abc import Iterator, Sequence
from typing import override

from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.standard import BULLET_MARKER, URL_SCHEMES
from markdowncheck.syntax import ascii as chars
from markdowncheck.syntax import (
    emails,
    front_matter,
    markers,
    table_styles,
    tables,
    tree,
)

# What alternative text may hold and still be blank. A line ending is
# the `\n` between two lines of content; a lone CR is an ordinary
# character (Markdown decision 008).
_BLANK = frozenset(" \t\n")


class Body001(base.NodeRule):
    """MKD-BODY-001: every fenced code block names its language."""

    rule_id = "MKD-BODY-001"
    node_types = (tree.CodeBlock,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if node.form != tree.FENCED:
            return base.Outcome()
        # The info string has no spaces or tabs around it, so it has a
        # first word exactly when it is not empty.
        unnamed = [] if node.info else [node]
        return base.report(
            unnamed, "the fenced code block does not name its language"
        )


class Body002(base.NodeRule):
    """MKD-BODY-002: every bullet list uses `-` as its marker."""

    rule_id = "MKD-BODY-002"
    node_types = (tree.List,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not node.bullet:
            return base.Outcome()
        other = [node] if node.bullet != BULLET_MARKER else []
        return base.report(other, "the bullet list is not marked with `-`")


def _is_blank(image: tree.Image) -> bool:
    # Read in place: images nest as deep as their file, and a copy of
    # each alternative text would cost the square of that depth.
    span = slice(image.start, image.end).indices(len(image.source))
    return all(image.source[at] in _BLANK for at in range(*span))


class Body003(base.NodeRule):
    """MKD-BODY-003: every image has alternative text."""

    rule_id = "MKD-BODY-003"
    node_types = (tree.Image,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        blank = [node] if _is_blank(node) else []
        return base.report(blank, "the image has no alternative text")


def _starts(text: str, wanted: str) -> Iterator[int]:
    at = text.find(wanted)
    while at >= 0:
        yield at
        at = text.find(wanted, at + len(wanted))


def _url_findings(text: tree.Text) -> list[base.Finding]:
    folded = chars.fold(text.text)
    places: list[int] = []
    for scheme in URL_SCHEMES:
        places += _starts(folded, scheme)
    return [
        base.Finding(
            text.line,
            text.column + at,
            "a bare URL stands outside a link, an autolink and a code span",
        )
        for at in sorted(places)
    ]


def _email_findings(text: tree.Text) -> list[base.Finding]:
    return [
        base.Finding(
            text.line,
            text.column + at,
            "a bare email address stands outside a link, an autolink and "
            "a code span",
        )
        for at in emails.find(text.text)
    ]


class Body004(base.NodeRule):
    """MKD-BODY-004: no bare URL or email address in text.

    Text outside links and images is exactly the text nodes that are
    children of a paragraph or a heading: emphasis makes no node, and
    the text of a link or an image is inside that node.
    """

    rule_id = "MKD-BODY-004"
    node_types = (tree.Paragraph, tree.Heading)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        texts = [
            child for child in node.children if isinstance(child, tree.Text)
        ]
        found: list[base.Finding] = []
        for text in texts:
            found += sorted(
                _url_findings(text) + _email_findings(text),
                key=lambda finding: finding.column,
            )
        return base.Outcome(bool(texts), tuple(found))


BLANK_CHARACTERS = " \t\r>"


def _is_blank_line(line: str) -> bool:
    # A block quote marker is no content: the line of a quote that holds
    # nothing else is blank inside the quote.
    return not line.strip(BLANK_CHARACTERS)


def _starts_container(parents: tuple[tree.Node, ...], line: int) -> bool:
    # A table on the line that opens its list item or block quote has
    # nothing before it inside that container.
    container = parents[-1]
    return container.line == line and isinstance(
        container, (tree.ListItem, tree.BlockQuote)
    )


def _opens_clear(
    header: int,
    first: tree.Line,
    parents: tuple[tree.Node, ...],
    source: Source,
) -> bool:
    if header:
        return False
    starts_file = first.line == front_matter.length(source.text) + 1
    if starts_file or _starts_container(parents, first.line):
        return True
    before = source.lines[first.line - 2]
    return _is_blank_line(before) or markers.is_rules_begin(before)


def _ends_clear(last: tree.Line, source: Source) -> bool:
    if last.line >= len(source.lines):
        return True
    after = source.lines[last.line]
    return _is_blank_line(after) or markers.is_rules_end(after)


class Body005(base.NodeRule):
    """MKD-BODY-005: a blank line before and after every table.

    The markers of a generated table of rules stand directly against
    its table, and count as no text (decision 018).

    A table is read from the lines of a paragraph (decision 018). It
    ends where the paragraph ends, so a line that stands directly under
    its last row and is not a row is a block of another kind.
    """

    rule_id = "MKD-BODY-005"
    node_types = (tree.Paragraph,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        header = tables.find(node.lines)
        if header is None:
            return base.Outcome()
        found = []
        first, last = node.lines[header], node.lines[-1]
        if not _opens_clear(header, first, parents, source):
            found.append(
                base.Finding(
                    first.line,
                    first.column,
                    "the table has no blank line before it",
                )
            )
        if not _ends_clear(last, source):
            found.append(
                base.Finding(
                    last.line,
                    last.column,
                    "the table has no blank line after it",
                )
            )
        return base.Outcome(True, tuple(found))


class _TableRule(base.NodeRule):
    """What the rules about the rows of a table share."""

    node_types = (tree.Paragraph,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        header = tables.find(node.lines)
        if header is None:
            return base.Outcome()
        rows = node.lines[header:]
        return base.Outcome(True, tuple(self.check_rows(rows)))

    @abstractmethod
    def check_rows(self, rows: Sequence[tree.Line]) -> list[base.Finding]:
        """Judge the rows of one table.

        Args:
            rows: The header row, the delimiter row and the data rows.

        Returns:
            The findings, in the order of the rows.
        """


class Body006(_TableRule):
    """MKD-BODY-006: every row of a table follows one column style."""

    rule_id = "MKD-BODY-006"

    @override
    def check_rows(self, rows: Sequence[tree.Line]) -> list[base.Finding]:
        style, misfits = table_styles.closest([row.text for row in rows])
        detail = f"the table row does not follow the {style} style"
        return [
            base.Finding(rows[at].line, rows[at].column, detail)
            for at in misfits
        ]


class Body007(_TableRule):
    """MKD-BODY-007: every table row has as many cells as the header."""

    rule_id = "MKD-BODY-007"

    @override
    def check_rows(self, rows: Sequence[tree.Line]) -> list[base.Finding]:
        wanted = tables.cell_count(rows[0].text)
        return [
            base.Finding(
                row.line,
                row.column,
                f"the table row has {count} cells, and its header has "
                f"{wanted}",
            )
            for row in rows[2:]
            if (count := tables.cell_count(row.text)) != wanted
        ]


RULES: tuple[type[base.Rule], ...] = (
    Body001,
    Body002,
    Body003,
    Body004,
    Body005,
    Body006,
    Body007,
)
