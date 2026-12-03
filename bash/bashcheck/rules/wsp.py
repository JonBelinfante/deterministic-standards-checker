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
from typing import Iterator, Optional

from bashcheck.config import Thresholds
from bashcheck.cstylefor import header_faults
from bashcheck.outline import Node, Outline
from bashcheck.sources import SourceFile
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule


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
            trimmed = line.rstrip(" \t")
            if len(trimmed) == len(line):
                continue
            newline_offset = source.line_starts[number - 1] + len(line)
            if tree is not None and tree.in_data(newline_offset):
                continue  # a line inside a multi-line string ends in data
            kept = len(trimmed.encode("utf-8"))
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
    number: int, total: int, blank, openers: set, closers: set
) -> Optional[str]:
    """What is wrong with the blank line `number`, or None for an ordinary blank line between two lines of code."""
    if number == 1:
        return "the file starts with a blank line"
    if number == total:
        return "the file ends with a blank line"
    if blank(number - 1):
        return "two blank lines in a row"
    if number - 1 in openers:
        return "a blank line directly after an opener"
    if number < total and number + 1 in closers:
        return "a blank line directly before a closer"
    return None


def _bounds(node: Node, openers: set, closers: set) -> None:
    """The lines of the openers and closers of a compound command."""
    k = node.kind
    if k in ("group", "subshell"):
        openers.add(node.line)
    elif k == "if":
        openers.update(branch.then_pos[0] for branch in node.branches)
        if node.else_pos is not None:
            openers.add(node.else_pos[0])
    elif k in ("while", "until", "for", "select"):
        openers.add(node.do_pos[0])
    if (
        k
        in (
            "group",
            "subshell",
            "if",
            "while",
            "until",
            "for",
            "select",
            "case",
        )
        and node.close is not None
    ):
        closers.add(node.close[0])


class Wsp002(Rule):
    """No blank line directly after an opener (`{`, `then`, `do`, `else`,
    `(`) or directly before a closer (`}`, `fi`, `done`, `esac`, `)`).
    No consecutive blank lines. No blank lines at the start or end of
    the file.
    """

    id = "BSH-WSP-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Blank lines: none at the start or end of the file, no two in a
        row, none right after an opener or right before a closer. Blank
        lines inside here-document bodies are data."""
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


def _comment_faults(c, source: SourceFile) -> list[Finding]:
    """The space before an inline comment's `#`, then the space after the `#`."""
    line_text = source.lines[c.line - 1]
    index = len(
        line_text.encode("utf-8")[: c.col - 1].decode("utf-8", errors="ignore")
    )
    before = line_text[:index]
    faults = []
    if not c.own_line:  # an inline comment: one space before the #
        gap = before[len(before.rstrip(" \t")) :]
        if gap != " ":
            column = (
                c.col
                if not gap
                else _fault_column(source, c.line, index - len(gap), gap, " ")
            )
            faults.append(
                Finding(
                    c.line,
                    column,
                    "an inline comment has exactly one space before `#`",
                )
            )
    after = c.text[1:]
    if after and not (
        len(after) >= 2 and after[0] == " " and after[1] not in " \t"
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
    """An inline comment has exactly one space before `#`, and `#` is
    followed by exactly one space (except `#!` on the first line)."""

    id = "BSH-WSP-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """A comment's `#` is followed by exactly one space, and an inline
        comment has exactly one space before its `#`. The shebang is not
        a comment. One finding per line."""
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
    """The line ends in an unescaped backslash. A blank line or a comment continues nothing."""
    stripped = line.lstrip(" \t")
    if not stripped or stripped[0] == "#":
        return False
    trimmed = line.rstrip(" \t")
    return (len(trimmed) - len(trimmed.rstrip("\\"))) % 2 == 1


def _spacing_fault(line: str) -> Optional[str]:
    if len(line.rstrip(" \t")) != len(line):
        return (
            "the backslash is followed by whitespace, which stops it "
            "continuing the line"
        )
    if (
        len(line) < 2
        or line[-2] != " "
        or (len(line) >= 3 and line[-3] == " ")
    ):
        return "a continuation backslash needs exactly one space before it"
    return None


class Wsp007(Rule):
    """A line-continuation backslash has one space before it and nothing after it."""

    id = "BSH-WSP-007"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """A continuation backslash has exactly one space before it and
        nothing after it. A backslash in a comment or here-document body
        continues nothing and is skipped."""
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
                        number, len(line.rstrip(" \t").encode("utf-8")), detail
                    )
                )
        return outcome


# -- WSP-003, WSP-005 and WSP-006 look at the gaps between tokens
# ---------------------------------------


def _fault_column(
    source: SourceFile, line: int, start: int, actual: str, wanted: str
) -> int:
    """Byte column of the first difference between the whitespace found and
    the whitespace wanted. `start` is the character index in the line
    where the gap begins. If the gap is too short, it is the character
    after it.
    """
    k = next(
        (index for index, (a, w) in enumerate(zip(actual, wanted)) if a != w),
        min(len(actual), len(wanted)),
    )
    return len(source.lines[line - 1][: start + k].encode("utf-8")) + 1


class _Gaps(Rule):
    """A rule about whitespace between tokens on one line. One finding per line, at the first fault."""

    def faults(self, source: SourceFile) -> Iterator[tuple[int, str]]:
        """(offset in the text, detail) of each wrong gap."""
        raise NotImplementedError

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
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

    @staticmethod
    def fault_offset(
        gap_start: int, actual: str, wanted: str
    ) -> Optional[int]:
        """Offset of the first difference between a gap and the whitespace wanted there, or None."""
        if actual == wanted:
            return None
        k = next(
            (
                index
                for index, (a, w) in enumerate(zip(actual, wanted))
                if a != w
            ),
            min(len(actual), len(wanted)),
        )
        return gap_start + k


LIST_OPERATORS = {"|", "||", "&&", "|&"}
SPACED_REDIRECTS = {">", ">>", "<", "<<<", "&>", "&>>", ">|", "<>"}
TIGHT_REDIRECTS = {">&", "<&", "<<", "<<-"}
OWNED_ELSEWHERE = {
    ";",
    ";;",
    ";&",
    ";;&",
    "&",
    "(",
    ")",
}  # FMT-008, LAY-004, WSP-005 and the case patterns


def _operator(text: str) -> str:
    """A redirection operator without its file-descriptor prefix: `2>&` is `>&`."""
    return text.lstrip("0123456789")


def _neighbours(source: SourceFile) -> Iterator[tuple[tuple, tuple, str]]:
    """Each pair of tokens that sit next to each other on one line, with the whitespace between them."""
    text = source.text
    for tokens in source.outline.token_rows():
        for a, b in zip(tokens, tokens[1:]):
            gap = text[a[2] : b[1]]
            continued = (
                a[2] > 0 and text[a[2] - 1] == "\n"
            )  # the first token ended at a line continuation: the gap is indentation
            if "\n" not in gap and a[2] <= b[1] and not continued:
                yield a, b, gap


def _belongs_elsewhere(a: tuple, b: tuple) -> bool:
    """A gap next to an operator, a bracket or a comment is judged by another rule."""
    return (
        a[3] in OWNED_ELSEWHERE
        or b[3] in OWNED_ELSEWHERE
        or a[3] in ("[[", "{")
        or b[3] in ("]]", "}")
        or _is_operator(a)
        or _is_operator(b)
        or a[3].endswith("=")
    )


def _spaces_in_tests(source):
    """Offsets of a space just inside a parenthesis within `[[ ... ]]`, read from the tokens."""
    text = source.text
    for tokens in source.outline.token_rows():
        inside = False
        for a, b in zip(tokens, tokens[1:]):
            inside = _inside_test(a, inside)
            if inside and _space_by_parenthesis(text, a, b):
                yield a[2]


def _inside_test(a: tuple, inside: bool) -> bool:
    """Whether the tokens after `a` are inside `[[ ... ]]`."""
    if a[0] == "word" and a[3] == "[[":
        return True
    if a[0] == "word" and a[3] == "]]":
        return False
    return inside


def _space_by_parenthesis(text: str, a: tuple, b: tuple) -> bool:
    """A gap on one line that sits just inside a `(` or just before a `)`."""
    gap = text[a[2] : b[1]]
    if "\n" in gap:
        return False
    return bool(gap) and (
        (a[0] == "op" and a[3] == "(")
        or (b[0] == "op" and b[3] == ")" and b[1] > a[2])
    )


def _arithmetic_regions(source):
    """(file offset, text, parts) of each one-line `(( ... ))` and `$(( ... ))`."""
    regions = []
    for node in source.outline.walk():
        if node.kind == "arith" and "\n" not in node.text:
            regions.append(
                (
                    source.offset_of(node.line, node.col) + 2,
                    node.text,
                    node.parts,
                )
            )
    for part, _ in source.outline.parts():
        if (
            part.kind == "arith"
            and part.text.startswith("$((")
            and "\n" not in part.text
        ):
            regions.append((part.file_start + 3, part.text[3:-2], part.inner))
    return regions


def _mask_expansions(start, inner, parts):
    """The text with every expansion inside it replaced by `X`, so only the arithmetic itself is searched."""
    masked = list(inner)
    for part in parts:
        if part.kind != "lit":
            for index in range(
                max(part.file_start - start, 0),
                min(part.file_end - start, len(masked)),
            ):
                masked[index] = "X"
    return "".join(masked)


def _is_operator(token: tuple) -> bool:
    return token[0] == "op" and (
        token[3] in LIST_OPERATORS
        or _operator(token[3]) in SPACED_REDIRECTS | TIGHT_REDIRECTS
    )


class Wsp003(_Gaps):
    """No run of two or more spaces between tokens, apart from indentation.
    No column alignment. Whitespace next to an operator, a bracket or a
    comment belongs to the rule for that (WSP-004 to WSP-006).
    """

    id = "BSH-WSP-003"

    def faults(self, source):
        """Report padding between words (more than one space), then spaces
        just inside the grouping parentheses of a test or arithmetic,
        then the C-style `for` header faults that belong to this rule.
        """
        yield from self._padding(source)
        yield from self._grouping_parentheses(source)
        yield from (
            (o, d) for r, o, d in header_faults(source) if r == "WSP-003"
        )

    def _padding(self, source):
        for a, b, gap in _neighbours(source):
            if gap not in ("", " ") and not _belongs_elsewhere(a, b):
                yield self.fault_offset(
                    a[2], gap, " "
                ), "use a single space between words; do not pad or align"

    GROUPING_DETAIL = "no space just inside a grouping parenthesis"

    def _grouping_parentheses(self, source):
        """Spaces just inside `(` and `)` that group a test, `[[ ( a == b )
        ]]`, or an arithmetic expression, `(( ( a + b ) * c ))`. They
        are reported as WSP-003."""
        yield from (
            (offset, self.GROUPING_DETAIL)
            for offset in _spaces_in_tests(source)
        )
        for start, inner, parts in _arithmetic_regions(source):
            masked = _mask_expansions(start, inner, parts)
            for m in re.finditer(r"\(([ \t]+)\S", masked):
                yield start + m.start(1), self.GROUPING_DETAIL
            for m in re.finditer(r"\S([ \t]+)\)", masked):
                yield start + m.start(1), self.GROUPING_DETAIL


def _wanted(token, pipes_in_patterns):
    """(the space wanted before, the space wanted after) an operator, or None when this rule does not judge it."""
    operator = _operator(token[3])
    if operator in LIST_OPERATORS:
        return None if token[1] in pipes_in_patterns else (" ", " ")
    if operator in SPACED_REDIRECTS:
        return " ", " "
    if operator in TIGHT_REDIRECTS:
        return " ", ""
    return None


def _case_pattern_bars(source) -> set:
    """Offsets of the `|` that separate case patterns (FMT-008 owns their spacing)."""
    bars = set()
    for node in source.outline.walk():
        if node.kind == "case":
            for branch in node.branches:
                low = source.offset_of(branch.line, branch.col)
                high = source.offset_of(*branch.paren_pos)
                bars.update(
                    t[1]
                    for t in source.outline.tokens
                    if t[0] == "op" and t[3] == "|" and low <= t[1] < high
                )
    return bars


class Wsp006(_Gaps):
    """One space either side of `|`, `||`, `&&`, `>`, `>>`, `<` and `<<<`.
    None inside file-descriptor forms (`2>&1`, `>&2`) or before a
    here-document delimiter (`<<'EOF'`)."""

    id = "BSH-WSP-006"

    def faults(self, source):
        pipes_in_patterns = _case_pattern_bars(source)
        for tokens in source.outline.token_rows():
            yield from self._row(source, tokens, pipes_in_patterns)
        yield from self._arithmetic(source)
        yield from (
            (o, d) for r, o, d in header_faults(source) if r == "WSP-006"
        )

    ARITHMETIC_OPERATOR = re.compile(r"<<=|>>=|<=|>=|<<|>>|&&|\|\||<|>|&|\|")

    def _arithmetic(self, source):
        """The same one-space rule for `<`, `>`, `&&`, `||` and the like inside `(( ))` and `$(( ))`."""
        for start, inner, parts in _arithmetic_regions(source):
            masked = _mask_expansions(
                start, inner, parts
            )  # an expansion inside is opaque
            for m in self.ARITHMETIC_OPERATOR.finditer(masked):
                yield from self._operator_gaps(start, masked, m)

    def _operator_gaps(self, start, masked, m):
        """The gaps either side of one operator inside arithmetic, unless the operator has nothing on one side."""
        before, after = masked[: m.start()], masked[m.end() :]
        if before.strip() == "" or after.strip() == "":
            return
        gap_before = before[len(before.rstrip(" \t")) :]
        gap_after = after[: len(after) - len(after.lstrip(" \t"))]
        for gap_start, gap in (
            (start + m.start() - len(gap_before), gap_before),
            (start + m.end(), gap_after),
        ):
            offset = self.fault_offset(gap_start, gap, " ")
            if offset is not None:
                yield offset, "use one space either side of this operator"

    def _assignment_fault(self, source, tokens, index):
        """The offset of padding after the `=` of an assignment (`name= value`), or None."""
        token = tokens[index]
        if index + 1 >= len(tokens) or not token[3].endswith("="):
            return None
        gap = source.text[token[2] : tokens[index + 1][1]]
        if gap.strip(" ") != "" or gap in ("", " ") or "\n" in gap:
            return None
        offset = self.fault_offset(token[2], gap, " ")
        if offset is not None and re.match(r"^[A-Za-z_]\w*\+?=$", token[3]):
            return offset
        return None

    def _row(self, source, tokens, pipes_in_patterns):
        """Spacing around operators on one row of tokens: a space either
        side of `|`, `||`, `&&` and plain redirections, a space before
        and none after the tight ones (`>&`, `<<`), and none around the
        `=` of an assignment."""
        for index, token in enumerate(tokens):
            if token[0] != "op":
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
            if previous is not None and previous[3] not in OWNED_ELSEWHERE - {
                ")"
            } | {"[[", "{"}:
                yield from self._gap(source, previous[2], token[1], before)
            yield from self._gap(source, token[2], following[1], after)

    def _gap(self, source, start, end, wanted):
        gap = source.text[start:end]
        if "\n" in gap or end < start:
            return
        offset = self.fault_offset(start, gap, wanted)
        if offset is not None:
            yield offset, (
                "use one space either side of this operator, and none "
                "inside a file-descriptor form or before a "
                "here-document delimiter"
            )


class Wsp005(_Gaps):
    """One space inside `[[ ]]`, `(( ))`, `$(( ))` and `{ ...; }`. None
    inside `$( )` or a one-line `( )`. Function definitions are `name()
    {`."""

    id = "BSH-WSP-005"

    DETAIL = (
        "wrong spacing inside brackets: one space inside `[[ ]]`, `(( "
        "))`, `$(( ))` and `{ }`, none inside `$( )` and a one-line "
        "`( )`"
    )

    def faults(self, source):
        yield from self._expansion_faults(source)
        yield from (
            (o, d) for r, o, d in header_faults(source) if r == "WSP-005"
        )
        yield from self._statement_faults(source)

    def _expansion_faults(self, source):
        """Spacing inside `$( )` and `$(( ))`."""
        text, detail = source.text, self.DETAIL
        for part, _ in source.outline.parts():
            if part.kind == "cmdsub" and "\n" not in part.text:
                body = text[part.file_start + 2 : part.file_end - 1].lstrip(
                    " \t"
                )
                # a body that starts with ( needs one space after $( to
                # tell it from $((
                yield from self._inside(
                    text,
                    part.file_start + 2,
                    part.file_end - 1,
                    " " if body.startswith("(") else "",
                    detail,
                    trailing_wanted="",
                )
            elif (
                part.kind == "arith"
                and part.text.startswith("$((")
                and "\n" not in part.text
            ):
                yield from self._inside(
                    text, part.file_start + 3, part.file_end - 2, " ", detail
                )

    KIND_FAULTS = {
        "arith": "_arith_faults",
        "test": "_test_faults",
        "group": "_group_faults",
        "subshell": "_group_faults",
        "function": "_function_faults",
    }

    def _statement_faults(self, source):
        """Spacing inside `(( ))`, `[[ ]]`, `{ }`, `( )` and function heads."""
        for node in source.outline.walk():
            name = self.KIND_FAULTS.get(node.kind)
            if name is not None:
                yield from getattr(self, name)(source, node)

    def _arith_faults(self, source, node):
        if "\n" in node.text:
            return
        start = source.offset_of(node.line, node.col) + 2
        yield from self._inside(
            source.text, start, start + len(node.text), " ", self.DETAIL
        )

    def _test_faults(self, source, node):
        if node.close is None or node.close[0] != node.line:
            return
        yield from self._inside(
            source.text,
            source.offset_of(node.line, node.col) + 2,
            source.offset_of(*node.close),
            " ",
            self.DETAIL,
        )

    def _group_faults(self, source, node):
        """A one-line `{ ...; }` or `( ... )` that is not a function's body."""
        if (
            node.close is None
            or node.close[0] != node.line
            or (node.parent is not None and node.parent.kind == "function")
        ):
            return
        wanted = " " if node.kind == "group" else ""
        yield from self._inside(
            source.text,
            source.offset_of(node.line, node.col) + 1,
            source.offset_of(*node.close),
            wanted,
            self.DETAIL,
        )

    def _function_faults(self, source, node):
        if not node.keyword_style:
            yield from self._function_head(source, node, self.DETAIL)

    def _inside(self, text, start, end, wanted, detail, trailing_wanted=None):
        """The gap just inside an opener, and the gap just inside its
        closer. `start` is the offset after the opener; `end` is the
        offset of the closer (or, for a part, of its last character).
        """
        inner = text[start:end]  # empty if the closer comes before the opener
        blank = "\n" in inner or not inner.strip()
        if blank:
            return
        leading = inner[: len(inner) - len(inner.lstrip(" \t"))]
        trailing = inner[len(inner.rstrip(" \t")) :]
        trailing_wanted = (
            wanted if trailing_wanted is None else trailing_wanted
        )
        for gap_start, actual, want in (
            (start, leading, wanted),
            (end - len(trailing), trailing, trailing_wanted),
        ):
            offset = self.fault_offset(gap_start, actual, want)
            if offset is not None:
                yield offset, detail

    def _function_head(self, source, node, detail):
        line = source.lines[node.line - 1]
        start = len(
            line.encode("utf-8")[: node.col - 1].decode("utf-8")
        ) + len(node.name)
        # The parser accepts only `name`, `(`, `)` on one line, so the
        # head always matches here.
        m = re.match(r"^([ \t]*)\(([ \t]*)\)([ \t]*)(\{?)", line[start:])
        base = source.line_starts[node.line - 1] + start
        wanted = ("", "", " ")
        positions = (
            base,
            base + len(m.group(1)) + 1,
            base + len(m.group(1)) + 1 + len(m.group(2)) + 1,
        )
        for index, (gap, want, where) in enumerate(
            zip(m.groups()[:3], wanted, positions)
        ):
            if index == 2 and not m.group(4):
                continue  # no `{` on this line: FMT-003 and LAY-003 handle that
            offset = self.fault_offset(where, gap, want)
            if offset is not None:
                yield offset, detail
