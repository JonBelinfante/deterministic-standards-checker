# python-kind: library
"""WSP: whitespace (WSP-001 to WSP-007)."""
from __future__ import annotations

__all__ = [
    "LIST_OPERATORS",
    "OWNED_ELSEWHERE",
    "SPACED_REDIRECTS",
    "TIGHT_REDIRECTS",
    "Wsp001",
    "Wsp002",
    "Wsp003",
    "Wsp004",
    "Wsp005",
    "Wsp006",
    "Wsp007",
]

import re
from typing import Callable, Iterator

from bashcheck.config import Thresholds
from bashcheck.cstylefor import header_faults
from bashcheck.outline import Node, Outline
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile

_TEXT = 3
_ARITH_OPENER = "$(("
# Places counted back from the backslash that ends a line.
_BEFORE = -2
_SECOND_BEFORE = -3
_BRACE_GROUP = 4

_ENCODING = "utf-8"
_AFTER_OPEN = re.compile(r"\(([ \t]+)\S")
_BEFORE_CLOSE = re.compile(r"\S([ \t]+)\)")
_ASSIGNED_NAME = re.compile(r"^[A-Za-z_]\w*\+?=$")
_FUNCTION_HEAD = re.compile(r"^([ \t]*)\(([ \t]*)\)([ \t]*)(\{?)")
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


class Wsp001(Rule):
    """No trailing whitespace; blank lines are empty.

    Whitespace inside a quoted string or a here-document body is data
    and is never flagged. This rule works on raw text, so it still runs
    when the file does not parse; there is then no outline to say what
    is data, so every line is checked.
    """

    id = "BSH-WSP-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-WSP-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.real_lines:
            return Outcome()
        outcome = Outcome(applicable=True)
        tree = source.outline
        for number, line in source.real_lines:
            trimmed = line.rstrip(_BLANKS)
            if len(trimmed) == len(line):
                continue
            newline_offset = source.line_starts[number - 1] + len(line)
            if tree is not None and tree.in_data(newline_offset):
                continue  # a line inside a multi-line string ends in data
            kept = len(trimmed.encode(_ENCODING))
            if kept == 0:
                detail = (
                    "the line has only whitespace; blank lines must be empty"
                )
            else:
                extra = len(line) - len(trimmed)
                detail = f"the line ends with {extra} whitespace character" + (
                    "" if extra == 1 else "s"
                )
            outcome.findings.append(Finding(number, kept + 1, detail))
        return outcome


def _detail(
    number: int,
    total: int,
    blank: Callable[[int], bool],
    openers: set[int],
    closers: set[int],
) -> str | None:
    """What is wrong with one blank line.

    Args:
        number: The line number of the blank line.
        total: The number of lines.
        blank: Says whether a line is blank.
        openers: The lines that open a block.
        closers: The lines that close a block.

    Returns:
        The reason, or None for an ordinary blank line between two lines
        of code.
    """
    detail = None
    if number == 1:
        detail = "the file starts with a blank line"
    elif number == total:
        detail = "the file ends with a blank line"
    elif blank(number - 1):
        detail = "two blank lines in a row"
    elif number - 1 in openers:
        detail = "a blank line directly after an opener"
    elif number < total and number + 1 in closers:
        detail = "a blank line directly before a closer"
    return detail


def _bounds(node: Node, openers: set[int], closers: set[int]) -> None:
    """Add the lines of the openers and closers of a compound command.

    Args:
        node: The syntax node.
        openers: The set of opener lines to add to.
        closers: The set of closer lines to add to.
    """
    k = node.kind
    if k in (_GROUP, _SUBSHELL):
        openers.add(node.line)
    elif k == "if":
        openers.update(branch.then_pos[0] for branch in node.branches)
        if node.else_pos is not None:
            openers.add(node.else_pos[0])
    elif k in ("while", "until", "for", "select"):
        openers.add(node.do_pos[0])
    if (
        k
        in (_GROUP, _SUBSHELL, "if", "while", "until", "for", "select", "case")
        and node.close is not None
    ):
        closers.add(node.close[0])


class Wsp002(Rule):
    """No blank line just inside a block, and none consecutive.

    No blank line directly after an opener (`{`, `then`, `do`, `else`,
    `(`) or directly before a closer (`}`, `fi`, `done`, `esac`, `)`).
    No blank lines at the start or end of the file.
    """

    id = "BSH-WSP-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the blank lines of the file.

        None at the start or end of the file, no two in a row, none
        right after an opener or right before a closer. Blank lines
        inside here-document bodies are data.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        lines = source.real_lines
        if not lines:
            return Outcome()
        tree = source.outline
        openers, closers = set(), set()
        for node in tree.walk() if tree is not None else []:
            _bounds(node, openers, closers)

        def blank(number: int) -> bool:
            text = lines[number - 1][1]
            return not text.strip() and not (
                tree is not None
                and tree.in_data(source.line_starts[number - 1])
            )

        outcome = Outcome(applicable=True)
        for number in range(1, len(lines) + 1):
            detail = (
                _detail(number, len(lines), blank, openers, closers)
                if blank(number)
                else None
            )
            if detail is not None:
                outcome.findings.append(Finding(number, 1, detail))
        return outcome


def _gap_before(c, source: SourceFile, index: int) -> list[Finding]:
    """An inline comment has exactly one space before the `#`.

    Args:
        c: The comment.
        source: The file being judged.
        index: The character place of the `#` in its line.

    Returns:
        The findings.
    """
    before = source.lines[c.line - 1][:index]
    gap = before[len(before.rstrip(_BLANKS)) :]
    if gap == _SPACE:
        return []
    column = (
        c.col
        if not gap
        else _fault_column(source, c.line, index - len(gap), gap, _SPACE)
    )
    return [
        Finding(
            c.line,
            column,
            "an inline comment has exactly one space before `#`",
        )
    ]


def _comment_faults(c, source: SourceFile) -> list[Finding]:
    """The spaces before and after an inline comment's `#`.

    Args:
        c: The comment.
        source: The file being judged.

    Returns:
        The findings.
    """
    line_text = source.lines[c.line - 1]
    index = len(
        line_text.encode(_ENCODING)[: c.col - 1].decode(
            _ENCODING, errors="ignore"
        )
    )
    faults = [] if c.own_line else _gap_before(c, source, index)
    after = c.text[1:]
    if after and not (
        len(after) >= 2 and after[0] == _SPACE and after[1] not in _BLANKS
    ):
        faults.append(
            Finding(
                c.line,
                c.col + 1,
                "a comment's `#` must be followed by exactly one space",
            )
        )
    return faults


def _add(found: dict[int, Finding], finding: Finding) -> None:
    if (
        finding.line not in found
        or finding.column < found[finding.line].column
    ):
        found[finding.line] = finding


class Wsp004(TreeRule):
    """An inline comment has one space before `#` and one after it.

    Every `#` is followed by exactly one space (except `#!` on the first
    line).
    """

    id = "BSH-WSP-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the spaces around the `#` of each comment.

        A comment's `#` is followed by exactly one space, and an inline
        comment has exactly one space before its `#`. The shebang is not
        a comment. One finding per line.

        Args:
            tree: The parsed file.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        found: dict[int, Finding] = {}
        for c in tree.comments:
            if c.line == 1 and c.col == 1 and c.text.startswith("#!"):
                continue  # the shebang
            outcome.applicable = True
            for finding in _comment_faults(c, source):
                _add(found, finding)
        outcome.findings = sorted(
            found.values(), key=lambda f: (f.line, f.column)
        )
        return outcome


def _continues(line: str) -> bool:
    """Whether the line ends in an unescaped backslash.

    Args:
        line: The line number.

    Returns:
        True if it continues. A blank line or a comment continues
        nothing.
    """
    stripped = line.lstrip(_BLANKS)
    if not stripped or stripped[0] == "#":
        return False
    trimmed = line.rstrip(_BLANKS)
    return (len(trimmed) - len(trimmed.rstrip("\\"))) % 2 == 1


def _spacing_fault(line: str) -> str | None:
    if len(line.rstrip(_BLANKS)) != len(line):
        return (
            "the backslash is followed by whitespace, which stops it "
            "continuing the line"
        )
    if (
        len(line) < 2
        or line[_BEFORE] != _SPACE
        or (len(line) >= -_SECOND_BEFORE and line[_SECOND_BEFORE] == _SPACE)
    ):
        return "a continuation backslash needs exactly one space before it"
    return None


class Wsp007(Rule):
    """A continuation backslash has one space before, none after."""

    id = "BSH-WSP-007"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge each continuation backslash.

        It has exactly one space before it and nothing after it. A
        backslash in a comment or here-document body continues nothing
        and is skipped.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        outcome = Outcome()
        for number, line in source.real_lines:
            if tree is not None and tree.in_data(
                source.line_starts[number - 1]
            ):
                continue
            if not _continues(line):
                continue
            outcome.applicable = True
            detail = _spacing_fault(line)
            if detail is not None:
                outcome.findings.append(
                    Finding(
                        number,
                        len(line.rstrip(_BLANKS).encode(_ENCODING)),
                        detail,
                    )
                )
        return outcome


# -- WSP-003, WSP-005 and WSP-006 look at the gaps between tokens
# ---------------------------------------


def _fault_column(
    source: SourceFile, line: int, start: int, actual: str, wanted: str
) -> int:
    """Find the byte column of the first difference in a gap.

    The difference is between the whitespace found and the whitespace
    wanted.

    Args:
        source: The file being judged.
        line: The line number.
        start: The character index in the line where the gap begins.
        actual: The whitespace found.
        wanted: The whitespace wanted.

    Returns:
        The column. If the gap is too short, it is the column of the
        character after it.
    """
    k = next(
        (index for index, (a, w) in enumerate(zip(actual, wanted)) if a != w),
        min(len(actual), len(wanted)),
    )
    return len(source.lines[line - 1][: start + k].encode(_ENCODING)) + 1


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
    k = next(
        (index for index, (a, w) in enumerate(zip(actual, wanted)) if a != w),
        min(len(actual), len(wanted)),
    )
    return gap_start + k


class _Gaps(Rule):
    """A rule about whitespace between tokens on one line.

    One finding per line, at the first fault.
    """

    def faults(self, source: SourceFile) -> Iterator[tuple[int, str]]:
        """Give the offset and detail of each wrong gap.

        Args:
            source: The file being judged.

        Returns:
            The offsets in the text, each with its detail.
        """
        raise NotImplementedError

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
            True, sorted(found.values(), key=lambda f: (f.line, f.column))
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


def _neighbours(
    source: SourceFile,
) -> Iterator[
    tuple[tuple[str, int, int, str], tuple[str, int, int, str], str]
]:
    """Each pair of tokens next to each other on one line.

    Args:
        source: The file being judged.

    Yields:
        Each pair, with the whitespace between them.
    """
    text = source.text
    for tokens in source.outline.token_rows():
        for a, b in zip(tokens, tokens[1:]):
            gap = text[a[2] : b[1]]
            # the first token ended at a line continuation: the gap is
            # indentation
            continued = a[2] > 0 and text[a[2] - 1] == _NEWLINE
            if _NEWLINE not in gap and a[2] <= b[1] and not continued:
                yield a, b, gap


def _belongs_elsewhere(
    a: tuple[str, int, int, str], b: tuple[str, int, int, str]
) -> bool:
    """Whether a gap is judged by another rule.

    Args:
        a: The first token.
        b: The second token.

    Returns:
        True for a gap next to an operator, a bracket or a comment.
    """
    return (
        a[_TEXT] in OWNED_ELSEWHERE
        or b[_TEXT] in OWNED_ELSEWHERE
        or a[_TEXT] in (_TEST_OPEN, "{")
        or b[_TEXT] in ("]]", "}")
        or _is_operator(a)
        or _is_operator(b)
        or a[_TEXT].endswith("=")
    )


def _spaces_in_tests(source):
    """Spaces just inside a parenthesis within a `[[ ]]` test.

    Args:
        source: The file being judged.

    Yields:
        The offsets, read from the tokens.
    """
    text = source.text
    for tokens in source.outline.token_rows():
        inside = False
        for a, b in zip(tokens, tokens[1:]):
            inside = _inside_test(a, inside=inside)
            if inside and _space_by_parenthesis(text, a, b):
                yield a[2]


def _inside_test(a: tuple[str, int, int, str], *, inside: bool) -> bool:
    """Whether the tokens after this one are inside a `[[ ]]` test.

    Args:
        a: The first token.
        inside: Whether the tokens before it were inside.

    Returns:
        True if they are.
    """
    if a[0] == "word" and a[_TEXT] == _TEST_OPEN:
        return True
    if a[0] == "word" and a[_TEXT] == "]]":
        return False
    return inside


def _space_by_parenthesis(
    text: str, a: tuple[str, int, int, str], b: tuple[str, int, int, str]
) -> bool:
    """Whether a gap sits just inside a `(` or just before a `)`.

    Args:
        text: The text.
        a: The first token.
        b: The second token.

    Returns:
        True for such a gap on one line.
    """
    gap = text[a[2] : b[1]]
    if _NEWLINE in gap:
        return False
    return bool(gap) and (
        (a[0] == _OP and a[_TEXT] == _OPEN)
        or (b[0] == _OP and b[_TEXT] == _CLOSE and b[1] > a[2])
    )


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


def _is_operator(token: tuple[str, int, int, str]) -> bool:
    return token[0] == _OP and (
        token[_TEXT] in LIST_OPERATORS
        or _operator(token[_TEXT]) in SPACED_REDIRECTS | TIGHT_REDIRECTS
    )


class Wsp003(_Gaps):
    """No run of two or more spaces between tokens, bar indentation.

    No column alignment. Whitespace next to an operator, a bracket or a
    comment belongs to the rule for that (WSP-004 to WSP-006).
    """

    id = "BSH-WSP-003"

    def faults(self, source: SourceFile) -> Iterator[tuple[int, str]]:
        """Report padding and spaces inside grouping parentheses.

        Padding between words (more than one space) comes first, then
        spaces just inside the grouping parentheses of a test or
        arithmetic, then the C-style `for` header faults that belong to
        this rule.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each fault.
        """
        yield from self._padding(source)
        yield from self._grouping_parentheses(source)
        yield from (
            (o, d) for r, o, d in header_faults(source) if r == "WSP-003"
        )

    def _padding(self, source):
        for a, b, gap in _neighbours(source):
            if gap not in ("", _SPACE) and not _belongs_elsewhere(a, b):
                yield _fault_offset(
                    a[2], gap, _SPACE
                ), "use a single space between words; do not pad or align"

    GROUPING_DETAIL = "no space just inside a grouping parenthesis"

    def _grouping_parentheses(self, source):
        """Spaces inside parentheses that group a test or sum.

        As in `[[ ( a == b ) ]]` or `(( ( a + b ) * c ))`. They are
        reported as WSP-003.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each.
        """
        yield from (
            (offset, self.GROUPING_DETAIL)
            for offset in _spaces_in_tests(source)
        )
        for start, inner, parts in _arithmetic_regions(source):
            masked = _mask_expansions(start, inner, parts)
            for m in _AFTER_OPEN.finditer(masked):
                yield start + m.start(1), self.GROUPING_DETAIL
            for m in _BEFORE_CLOSE.finditer(masked):
                yield start + m.start(1), self.GROUPING_DETAIL


def _wanted(token, pipes_in_patterns):
    """The space wanted around an operator.

    Args:
        token: The operator token.
        pipes_in_patterns: The offsets of the case pattern bars.

    Returns:
        The space wanted before and after, or None when this rule does
        not judge it.
    """
    operator = _operator(token[_TEXT])
    if operator in LIST_OPERATORS:
        return None if token[1] in pipes_in_patterns else (_SPACE, _SPACE)
    if operator in SPACED_REDIRECTS:
        return _SPACE, _SPACE
    if operator in TIGHT_REDIRECTS:
        return _SPACE, ""
    return None


def _case_pattern_bars(source: SourceFile) -> set[int]:
    """Offsets of the `|` that separate case patterns.

    Args:
        source: The file being judged.

    Returns:
        The offsets. FMT-008 owns their spacing.
    """
    bars = set()
    for node in source.outline.walk():
        if node.kind == "case":
            for branch in node.branches:
                low = source.offset_of(branch.line, branch.col)
                high = source.offset_of(*branch.paren_pos)
                bars.update(
                    t[1]
                    for t in source.outline.tokens
                    if t[0] == _OP and t[_TEXT] == "|" and low <= t[1] < high
                )
    return bars


class Wsp006(_Gaps):
    """One space either side of pipes, lists and redirections.

    That is `|`, `||`, `&&`, `>`, `>>`, `<` and `<<<`. None inside
    file-descriptor forms (`2>&1`, `>&2`) or before a here-document
    delimiter (`<<'EOF'`).
    """

    id = "BSH-WSP-006"

    def faults(self, source: SourceFile) -> Iterator[tuple[int, str]]:
        """Report each wrong space around an operator.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each fault.
        """
        pipes_in_patterns = _case_pattern_bars(source)
        for tokens in source.outline.token_rows():
            yield from self._row(source, tokens, pipes_in_patterns)
        yield from self._arithmetic(source)
        yield from (
            (o, d) for r, o, d in header_faults(source) if r == "WSP-006"
        )

    ARITHMETIC_OPERATOR = re.compile(r"<<=|>>=|<=|>=|<<|>>|&&|\|\||<|>|&|\|")

    def _arithmetic(self, source):
        """The one-space rule for operators inside `(( ))` and `$(( ))`.

        Such as `<`, `>`, `&&` and `||`.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each fault.
        """
        for start, inner, parts in _arithmetic_regions(source):
            masked = _mask_expansions(
                start, inner, parts
            )  # an expansion inside is opaque
            for m in self.ARITHMETIC_OPERATOR.finditer(masked):
                yield from self._operator_gaps(start, masked, m)

    def _operator_gaps(self, start, masked, m):
        """The gaps either side of one operator inside arithmetic.

        Args:
            start: The offset where it starts.
            masked: The masked arithmetic text.
            m: The match of the operator.

        Yields:
            The offset and detail of each fault, none if the operator
            has nothing on one side.
        """
        before, after = masked[: m.start()], masked[m.end() :]
        if before.strip() == "" or after.strip() == "":
            return
        gap_before = before[len(before.rstrip(_BLANKS)) :]
        gap_after = after[: len(after) - len(after.lstrip(_BLANKS))]
        for gap_start, gap in (
            (start + m.start() - len(gap_before), gap_before),
            (start + m.end(), gap_after),
        ):
            offset = _fault_offset(gap_start, gap, _SPACE)
            if offset is not None:
                yield offset, "use one space either side of this operator"

    def _assignment_fault(self, source, tokens, index):
        """Find padding after the `=` of an assignment (`name= value`).

        Args:
            source: The file being judged.
            tokens: The tokens of one row.
            index: The place of the token in the row.

        Returns:
            The offset, or None.
        """
        token = tokens[index]
        if index + 1 >= len(tokens) or not token[_TEXT].endswith("="):
            return None
        gap = source.text[token[2] : tokens[index + 1][1]]
        if gap.strip(_SPACE) != "" or gap in ("", _SPACE) or _NEWLINE in gap:
            return None
        offset = _fault_offset(token[2], gap, _SPACE)
        if offset is not None and _ASSIGNED_NAME.match(token[_TEXT]):
            return offset
        return None

    def _row(self, source, tokens, pipes_in_patterns):
        """Judge the spacing around operators on one row of tokens.

        A space either side of `|`, `||`, `&&` and plain redirections, a
        space before and none after the tight ones (`>&`, `<<`), and
        none around the `=` of an assignment.

        Args:
            source: The file being judged.
            tokens: The tokens of one row.
            pipes_in_patterns: The offsets of the case pattern bars.

        Yields:
            The offset and detail of each fault.
        """
        for index, token in enumerate(tokens):
            if token[0] != _OP:
                offset = self._assignment_fault(source, tokens, index)
                if offset is not None:
                    yield offset, "no space around `=` in an assignment"
                continue
            wanted = _wanted(token, pipes_in_patterns)
            if wanted is None:
                continue
            before, after = wanted
            previous = tokens[index - 1] if index else None
            following = tokens[index + 1]
            if previous is not None and previous[
                _TEXT
            ] not in OWNED_ELSEWHERE - {_CLOSE} | {_TEST_OPEN, "{"}:
                yield from self._gap(source, previous[2], token[1], before)
            yield from self._gap(source, token[2], following[1], after)

    def _gap(self, source, start, end, wanted):
        gap = source.text[start:end]
        if _NEWLINE in gap or end < start:
            return
        offset = _fault_offset(start, gap, wanted)
        if offset is not None:
            yield offset, (
                "use one space either side of this operator, and none "
                "inside a file-descriptor form or before a "
                "here-document delimiter"
            )


class Wsp005(_Gaps):
    """One space inside brackets of tests, arithmetic and brace groups.

    That is `[[ ]]`, `(( ))`, `$(( ))` and `{ ...; }`. None inside `$(
    )` or a one-line `( )`. Function definitions are `name() {`.
    """

    id = "BSH-WSP-005"

    DETAIL = (
        "wrong spacing inside brackets: one space inside `[[ ]]`, `(( "
        "))`, `$(( ))` and `{ }`, none inside `$( )` and a one-line "
        "`( )`"
    )

    def faults(self, source: SourceFile) -> Iterator[tuple[int, str]]:
        """Report each wrong space inside brackets.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each fault.
        """
        yield from self._expansion_faults(source)
        yield from (
            (o, d) for r, o, d in header_faults(source) if r == "WSP-005"
        )
        yield from self._statement_faults(source)

    def _expansion_faults(self, source):
        """Spacing inside `$( )` and `$(( ))`.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each fault.
        """
        text, detail = source.text, self.DETAIL
        for part, _ in source.outline.parts():
            if part.kind == "cmdsub" and _NEWLINE not in part.text:
                body = text[part.file_start + 2 : part.file_end - 1].lstrip(
                    _BLANKS
                )
                # a body that starts with ( needs one space after $( to
                # tell it from $((
                yield from self._inside(
                    text,
                    part.file_start + 2,
                    part.file_end - 1,
                    wanted=_SPACE if body.startswith(_OPEN) else "",
                    detail=detail,
                    trailing_wanted="",
                )
            elif (
                part.kind == _ARITH
                and part.text.startswith(_ARITH_OPENER)
                and _NEWLINE not in part.text
            ):
                yield from self._inside(
                    text,
                    part.file_start + len(_ARITH_OPENER),
                    part.file_end - 2,
                    wanted=_SPACE,
                    detail=detail,
                )

    def _statement_faults(self, source):
        """Spacing inside tests, arithmetic, groups and heads.

        Args:
            source: The file being judged.

        Yields:
            The offset and detail of each fault.
        """
        checks = {
            _ARITH: self._arith_faults,
            "test": self._test_faults,
            _GROUP: self._group_faults,
            _SUBSHELL: self._group_faults,
            "function": self._function_faults,
        }
        for node in source.outline.walk():
            check = checks.get(node.kind)
            if check is not None:
                yield from check(source, node)

    def _arith_faults(self, source, node):
        if _NEWLINE in node.text:
            return
        start = source.offset_of(node.line, node.col) + 2
        yield from self._inside(
            source.text,
            start,
            start + len(node.text),
            wanted=_SPACE,
            detail=self.DETAIL,
        )

    def _test_faults(self, source, node):
        if node.close is None or node.close[0] != node.line:
            return
        yield from self._inside(
            source.text,
            source.offset_of(node.line, node.col) + 2,
            source.offset_of(*node.close),
            wanted=_SPACE,
            detail=self.DETAIL,
        )

    def _group_faults(self, source, node):
        """A one-line group that is not a function's body.

        Args:
            source: The file being judged.
            node: The syntax node.

        Yields:
            The offset and detail of each fault.
        """
        if (
            node.close is None
            or node.close[0] != node.line
            or (node.parent is not None and node.parent.kind == "function")
        ):
            return
        wanted = _SPACE if node.kind == _GROUP else ""
        yield from self._inside(
            source.text,
            source.offset_of(node.line, node.col) + 1,
            source.offset_of(*node.close),
            wanted=wanted,
            detail=self.DETAIL,
        )

    def _function_faults(self, source, node):
        if not node.keyword_style:
            yield from self._function_head(source, node, self.DETAIL)

    def _inside(
        self, text, start, end, *, wanted, detail, trailing_wanted=None
    ):
        """The gap just inside an opener, and just inside its closer.

        Args:
            text: The text.
            start: The offset after the opener.
            end: The offset of the closer (or, for a part, of its last
                character).
            wanted: The whitespace wanted.
            detail: The finding detail.
            trailing_wanted: The whitespace wanted before the closer, if
                different.

        Yields:
            The offset and detail of each fault.
        """
        inner = text[start:end]  # empty if the closer comes before the opener
        blank = _NEWLINE in inner or not inner.strip()
        if blank:
            return
        leading = inner[: len(inner) - len(inner.lstrip(_BLANKS))]
        trailing = inner[len(inner.rstrip(_BLANKS)) :]
        trailing_wanted = (
            wanted if trailing_wanted is None else trailing_wanted
        )
        for gap_start, actual, want in (
            (start, leading, wanted),
            (end - len(trailing), trailing, trailing_wanted),
        ):
            offset = _fault_offset(gap_start, actual, want)
            if offset is not None:
                yield offset, detail

    def _function_head(self, source, node, detail):
        line = source.lines[node.line - 1]
        start = len(
            line.encode(_ENCODING)[: node.col - 1].decode(_ENCODING)
        ) + len(node.name)
        # The parser accepts only `name`, `(`, `)` on one line, so the
        # head always matches here.
        m = _FUNCTION_HEAD.match(line[start:])
        base = source.line_starts[node.line - 1] + start
        wanted = ("", "", _SPACE)
        positions = (
            base,
            base + len(m.group(1)) + 1,
            base + len(m.group(1)) + 1 + len(m.group(2)) + 1,
        )
        for index, (gap, want, where) in enumerate(
            zip(m.groups()[:3], wanted, positions)
        ):
            if index == 2 and not m.group(_BRACE_GROUP):
                # no `{` on this line: FMT-003 and LAY-003 handle that
                continue
            offset = _fault_offset(where, gap, want)
            if offset is not None:
                yield offset, detail
