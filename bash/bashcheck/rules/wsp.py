"""WSP: whitespace (WSP-001 to WSP-007)."""
from __future__ import annotations

import re
from typing import Iterator, Optional

from ..config import Thresholds
from ..cstylefor import header_faults
from ..outline import Node, Outline
from ..sources import SourceFile
from .base import Finding, Outcome, Rule, TreeRule


class Wsp001(Rule):
    """No trailing whitespace; blank lines are empty.

    Whitespace inside a quoted string or a here-document body is data and is never flagged.
    This rule works on raw text, so it still runs when the file does not parse; there is then
    no outline to say what is data, so every line is checked.
    """

    id = "BSH-WSP-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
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
                detail = "the line has only whitespace; blank lines must be empty"
            else:
                extra = len(line) - len(trimmed)
                detail = f"the line ends with {extra} whitespace character" + ("" if extra == 1 else "s")
            outcome.findings.append(Finding(number, kept + 1, detail))
        return outcome


class Wsp002(Rule):
    """No blank line directly after an opener (`{`, `then`, `do`, `else`, `(`) or directly before a closer
    (`}`, `fi`, `done`, `esac`, `)`). No consecutive blank lines. No blank lines at the start or end of the file."""

    id = "BSH-WSP-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Blank lines: none at the start or end of the file, no two in a row, none right after an opener or right
        before a closer. Blank lines inside here-document bodies are data."""
        lines = source.real_lines
        if not lines:
            return Outcome()
        tree = source.outline
        openers, closers = set(), set()
        for node in (tree.walk() if tree is not None else []):
            self._bounds(node, openers, closers)

        def blank(number: int) -> bool:
            text = lines[number - 1][1]
            return not text.strip() and not (tree is not None and tree.in_data(source.line_starts[number - 1]))

        outcome = Outcome(applicable=True)
        for number in range(1, len(lines) + 1):
            if not blank(number):
                continue
            if number == 1:
                detail = "the file starts with a blank line"
            elif number == len(lines):
                detail = "the file ends with a blank line"
            elif blank(number - 1):
                detail = "two blank lines in a row"
            elif number - 1 in openers:
                detail = "a blank line directly after an opener"
            elif number < len(lines) and number + 1 in closers:
                detail = "a blank line directly before a closer"
            else:
                detail = None  # an ordinary blank line between two lines of code
            if detail is None:
                continue
            outcome.findings.append(Finding(number, 1, detail))
        return outcome

    @staticmethod
    def _bounds(node: Node, openers: set, closers: set) -> None:
        """The lines of the openers and closers of a compound command."""
        k = node.kind
        if k in ("group", "subshell"):
            openers.add(node.line)
        elif k == "if":
            openers.update(b.then_pos[0] for b in node.branches)
            if node.else_pos is not None:
                openers.add(node.else_pos[0])
        elif k in ("while", "until", "for", "select"):
            openers.add(node.do_pos[0])
        if k in ("group", "subshell", "if", "while", "until", "for", "select", "case") and node.close is not None:
            closers.add(node.close[0])


class Wsp004(TreeRule):
    """An inline comment has exactly one space before `#`, and `#` is followed by exactly one space
    (except `#!` on the first line)."""

    id = "BSH-WSP-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """A comment's `#` is followed by exactly one space, and an inline comment has exactly one space before its
        `#`. The shebang is not a comment. One finding per line."""
        outcome = Outcome()
        found: dict[int, Finding] = {}
        for c in tree.comments:
            if c.line == 1 and c.col == 1 and c.text.startswith("#!"):
                continue  # the shebang
            outcome.applicable = True
            line_text = source.lines[c.line - 1]
            index = len(line_text.encode("utf-8")[: c.col - 1].decode("utf-8", errors="ignore"))
            before = line_text[:index]
            if not c.own_line:  # an inline comment: one space before the #
                gap = before[len(before.rstrip(" \t")):]
                if gap != " ":
                    column = c.col if not gap else _fault_column(source, c.line, index - len(gap), gap, " ")
                    self._add(found, Finding(c.line, column, "an inline comment has exactly one space before `#`"))
            after = c.text[1:]
            if after and not (len(after) >= 2 and after[0] == " " and after[1] not in " \t"):
                self._add(found, Finding(c.line, c.col + 1, "a comment's `#` must be followed by exactly one space"))
        outcome.findings = sorted(found.values(), key=lambda f: (f.line, f.column))
        return outcome

    @staticmethod
    def _add(found: dict[int, Finding], finding: Finding) -> None:
        if finding.line not in found or finding.column < found[finding.line].column:
            found[finding.line] = finding


class Wsp007(Rule):
    """A line-continuation backslash has one space before it and nothing after it."""

    id = "BSH-WSP-007"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """A continuation backslash has exactly one space before it and nothing after it. A backslash in a comment
        or here-document body continues nothing and is skipped."""
        tree = source.outline
        outcome = Outcome()
        for number, line in source.real_lines:
            if tree is not None and tree.in_data(source.line_starts[number - 1]):
                continue
            stripped = line.lstrip(" \t")
            if not stripped or stripped[0] == "#":
                continue  # blank, or a comment: a backslash there continues nothing
            trimmed = line.rstrip(" \t")
            slashes = len(trimmed) - len(trimmed.rstrip("\\"))
            if slashes % 2 == 0:
                continue  # no trailing backslash, or an escaped one
            outcome.applicable = True
            column = len(trimmed.encode("utf-8"))
            if len(trimmed) != len(line):
                outcome.findings.append(Finding(number, column, "the backslash is followed by whitespace, which stops it continuing the line"))
            elif len(line) < 2 or line[-2] != " " or (len(line) >= 3 and line[-3] == " "):
                outcome.findings.append(Finding(number, column, "a continuation backslash needs exactly one space before it"))
        return outcome


# -- WSP-003, WSP-005 and WSP-006 look at the gaps between tokens ---------------------------------------


def _fault_column(source: SourceFile, line: int, start: int, actual: str, wanted: str) -> int:
    """Byte column of the first difference between the whitespace found and the whitespace wanted. `start` is
    the character index in the line where the gap begins. If the gap is too short, it is the character after it."""
    k = next((i for i, (a, w) in enumerate(zip(actual, wanted)) if a != w), min(len(actual), len(wanted)))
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
        return Outcome(True, sorted(found.values(), key=lambda f: (f.line, f.column)))

    @staticmethod
    def fault_offset(gap_start: int, actual: str, wanted: str) -> Optional[int]:
        """Offset of the first difference between a gap and the whitespace wanted there, or None."""
        if actual == wanted:
            return None
        k = next((i for i, (a, w) in enumerate(zip(actual, wanted)) if a != w), min(len(actual), len(wanted)))
        return gap_start + k


LIST_OPERATORS = {"|", "||", "&&", "|&"}
SPACED_REDIRECTS = {">", ">>", "<", "<<<", "&>", "&>>", ">|", "<>"}
TIGHT_REDIRECTS = {">&", "<&", "<<", "<<-"}
OWNED_ELSEWHERE = {";", ";;", ";&", ";;&", "&", "(", ")"}  # FMT-008, LAY-004, WSP-005 and the case patterns


def _operator(text: str) -> str:
    """A redirection operator without its file-descriptor prefix: `2>&` is `>&`."""
    return text.lstrip("0123456789")


def _neighbours(source: SourceFile) -> Iterator[tuple[tuple, tuple, str]]:
    """Each pair of tokens that sit next to each other on one line, with the whitespace between them."""
    text = source.text
    for tokens in source.outline.token_rows():
        for a, b in zip(tokens, tokens[1:]):
            gap = text[a[2]:b[1]]
            continued = a[2] > 0 and text[a[2] - 1] == "\n"  # the first token ended at a line continuation: the gap is indentation
            if "\n" not in gap and a[2] <= b[1] and not continued:
                yield a, b, gap


class Wsp003(_Gaps):
    """No run of two or more spaces between tokens, apart from indentation. No column alignment.
    Whitespace next to an operator, a bracket or a comment belongs to the rule for that (WSP-004 to WSP-006)."""

    id = "BSH-WSP-003"

    def faults(self, source):
        """Report padding between words (more than one space), then spaces just inside the grouping parentheses of
        a test or arithmetic, then the C-style `for` header faults that belong to this rule."""
        for a, b, gap in _neighbours(source):
            if gap in ("", " "):
                continue
            if a[3] in OWNED_ELSEWHERE or b[3] in OWNED_ELSEWHERE or a[3] in ("[[", "{") or b[3] in ("]]", "}"):
                continue
            if self._is_operator(a) or self._is_operator(b) or a[3].endswith("="):
                continue
            yield self.fault_offset(a[2], gap, " "), "use a single space between words; do not pad or align"
        yield from self._grouping_parentheses(source)
        yield from ((o, d) for r, o, d in header_faults(source) if r == "WSP-003")

    GROUPING_DETAIL = "no space just inside a grouping parenthesis"

    def _grouping_parentheses(self, source):
        """Spaces just inside `(` and `)` that group a test, `[[ ( a == b ) ]]`, or an arithmetic expression,
        `(( ( a + b ) * c ))`. They are reported as WSP-003."""
        yield from ((offset, self.GROUPING_DETAIL) for offset in self._spaces_in_tests(source))
        for start, inner, parts in self._arithmetic_regions(source):
            masked = self._mask_expansions(start, inner, parts)
            for m in re.finditer(r"\(([ \t]+)\S", masked):
                yield start + m.start(1), self.GROUPING_DETAIL
            for m in re.finditer(r"\S([ \t]+)\)", masked):
                yield start + m.start(1), self.GROUPING_DETAIL

    @staticmethod
    def _spaces_in_tests(source):
        """Offsets of a space just inside a parenthesis within `[[ ... ]]`, read from the tokens."""
        text = source.text
        for tokens in source.outline.token_rows():
            inside = False
            for a, b in zip(tokens, tokens[1:]):
                if a[0] == "word" and a[3] == "[[":
                    inside = True
                elif a[0] == "word" and a[3] == "]]":
                    inside = False
                skip = not inside or "\n" in text[a[2]:b[1]]
                if skip:
                    continue
                gap = text[a[2]:b[1]]
                if gap and ((a[0] == "op" and a[3] == "(") or (b[0] == "op" and b[3] == ")" and b[1] > a[2])):
                    yield a[2]

    @staticmethod
    def _arithmetic_regions(source):
        """(file offset, text, parts) of each one-line `(( ... ))` and `$(( ... ))`."""
        regions = []
        for node in source.outline.walk():
            if node.kind == "arith" and "\n" not in node.text:
                regions.append((source.offset_of(node.line, node.col) + 2, node.text, node.parts))
        for part, _ in source.outline.parts():
            if part.kind == "arith" and part.text.startswith("$((") and "\n" not in part.text:
                regions.append((part.file_start + 3, part.text[3:-2], part.inner))
        return regions

    @staticmethod
    def _mask_expansions(start, inner, parts):
        """The text with every expansion inside it replaced by `X`, so only the arithmetic itself is searched."""
        masked = list(inner)
        for p in parts:
            if p.kind != "lit":
                for k in range(max(p.file_start - start, 0), min(p.file_end - start, len(masked))):
                    masked[k] = "X"
        return "".join(masked)

    @staticmethod
    def _is_operator(token: tuple) -> bool:
        return token[0] == "op" and (token[3] in LIST_OPERATORS or _operator(token[3]) in SPACED_REDIRECTS | TIGHT_REDIRECTS)


class Wsp006(_Gaps):
    """One space either side of `|`, `||`, `&&`, `>`, `>>`, `<` and `<<<`. None inside file-descriptor forms
    (`2>&1`, `>&2`) or before a here-document delimiter (`<<'EOF'`)."""

    id = "BSH-WSP-006"

    def faults(self, source):
        pipes_in_patterns = self._case_pattern_bars(source)
        for tokens in source.outline.token_rows():
            yield from self._row(source, tokens, pipes_in_patterns)
        yield from self._arithmetic(source)
        yield from ((o, d) for r, o, d in header_faults(source) if r == "WSP-006")

    ARITHMETIC_OPERATOR = re.compile(r"<<=|>>=|<=|>=|<<|>>|&&|\|\||<|>|&|\|")

    def _arithmetic(self, source):
        """The same one-space rule for `<`, `>`, `&&`, `||` and the like inside `(( ))` and `$(( ))`."""
        regions = []
        for node in source.outline.walk():
            if node.kind == "arith" and "\n" not in node.text:
                regions.append((source.offset_of(node.line, node.col) + 2, node.text, node.parts))
        for part, _ in source.outline.parts():
            if part.kind == "arith" and part.text.startswith("$((") and "\n" not in part.text:
                regions.append((part.file_start + 3, part.text[3:-2], part.inner))
        for start, inner, parts in regions:
            masked = list(inner)  # an expansion inside is opaque: its characters are not operators
            for p in parts:
                if p.kind != "lit":
                    for k in range(max(p.file_start - start, 0), min(p.file_end - start, len(masked))):
                        masked[k] = "X"
            masked = "".join(masked)
            for m in self.ARITHMETIC_OPERATOR.finditer(masked):
                before = masked[:m.start()]
                after = masked[m.end():]
                blank_side = before.strip() == "" or after.strip() == ""
                if blank_side:
                    continue
                gap_before = before[len(before.rstrip(" \t")):]
                gap_after = after[: len(after) - len(after.lstrip(" \t"))]
                for gap_start, gap in ((start + m.start() - len(gap_before), gap_before), (start + m.end(), gap_after)):
                    offset = self.fault_offset(gap_start, gap, " ")
                    if offset is not None:
                        yield offset, "use one space either side of this operator"

    def _assignment_fault(self, source, tokens, index):
        """The offset of padding after the `=` of an assignment (`name= value`), or None."""
        token = tokens[index]
        if index + 1 >= len(tokens) or not token[3].endswith("="):
            return None
        gap = source.text[token[2]:tokens[index + 1][1]]
        if gap.strip(" ") != "" or gap in ("", " ") or "\n" in gap:
            return None
        offset = self.fault_offset(token[2], gap, " ")
        if offset is not None and re.match(r"^[A-Za-z_]\w*\+?=$", token[3]):
            return offset
        return None

    def _row(self, source, tokens, pipes_in_patterns):
        """Spacing around operators on one row of tokens: a space either side of `|`, `||`, `&&` and plain
        redirections, a space before and none after the tight ones (`>&`, `<<`), and none around the `=` of an
        assignment."""
        for index, token in enumerate(tokens):
            if token[0] != "op":
                offset = self._assignment_fault(source, tokens, index)
                yield from [(offset, "no space around `=` in an assignment")] * (offset is not None)
                continue
            text, operator = token[3], _operator(token[3])
            if operator in LIST_OPERATORS:
                if token[1] in pipes_in_patterns:
                    continue
                before, after = " ", " "
            elif operator in SPACED_REDIRECTS:
                before, after = " ", " "
            elif operator in TIGHT_REDIRECTS:
                before, after = " ", ""
            else:
                before = after = None
            if before is None:
                continue
            previous = tokens[index - 1] if index else None
            following = tokens[index + 1]
            if previous is not None and previous[3] not in OWNED_ELSEWHERE - {")"} | {"[[", "{"}:
                yield from self._gap(source, previous[2], token[1], before)
            yield from self._gap(source, token[2], following[1], after)

    def _gap(self, source, start, end, wanted):
        gap = source.text[start:end]
        if "\n" in gap or end < start:
            return
        offset = self.fault_offset(start, gap, wanted)
        if offset is not None:
            yield offset, "use one space either side of this operator, and none inside a file-descriptor form or before a here-document delimiter"

    @staticmethod
    def _case_pattern_bars(source) -> set:
        """Offsets of the `|` that separate case patterns (FMT-008 owns their spacing)."""
        bars = set()
        for node in source.outline.walk():
            if node.kind == "case":
                for branch in node.branches:
                    low = source.offset_of(branch.line, branch.col)
                    high = source.offset_of(*branch.paren_pos)
                    bars.update(t[1] for t in source.outline.tokens if t[0] == "op" and t[3] == "|" and low <= t[1] < high)
        return bars


class Wsp005(_Gaps):
    """One space inside `[[ ]]`, `(( ))`, `$(( ))` and `{ ...; }`. None inside `$( )` or a one-line `( )`.
    Function definitions are `name() {`."""

    id = "BSH-WSP-005"

    DETAIL = "wrong spacing inside brackets: one space inside `[[ ]]`, `(( ))`, `$(( ))` and `{ }`, none inside `$( )` and a one-line `( )`"

    def faults(self, source):
        yield from self._expansion_faults(source)
        yield from ((o, d) for r, o, d in header_faults(source) if r == "WSP-005")
        yield from self._statement_faults(source)

    def _expansion_faults(self, source):
        """Spacing inside `$( )` and `$(( ))`."""
        text, detail = source.text, self.DETAIL
        for part, _ in source.outline.parts():
            if part.kind == "cmdsub" and "\n" not in part.text:
                body = text[part.file_start + 2:part.file_end - 1].lstrip(" \t")
                # a body that starts with ( needs one space after $( to tell it from $((
                yield from self._inside(text, part.file_start + 2, part.file_end - 1, " " if body.startswith("(") else "", detail, trailing_wanted="")
            elif part.kind == "arith" and part.text.startswith("$((") and "\n" not in part.text:
                yield from self._inside(text, part.file_start + 3, part.file_end - 2, " ", detail)

    def _statement_faults(self, source):
        """Spacing inside `(( ))`, `[[ ]]`, `{ }`, `( )` and function heads."""
        text, detail = source.text, self.DETAIL
        for node in source.outline.walk():
            if node.kind == "arith" and "\n" not in node.text:
                start = source.offset_of(node.line, node.col) + 2
                yield from self._inside(text, start, start + len(node.text), " ", detail)
            elif node.kind == "test" and node.close is not None and node.close[0] == node.line:
                yield from self._inside(text, source.offset_of(node.line, node.col) + 2, source.offset_of(*node.close), " ", detail)
            elif node.kind in ("group", "subshell") and node.close is not None and node.close[0] == node.line:
                if not (node.parent is not None and node.parent.kind == "function"):
                    wanted = " " if node.kind == "group" else ""
                    yield from self._inside(text, source.offset_of(node.line, node.col) + 1, source.offset_of(*node.close), wanted, detail)
            elif node.kind == "function" and not node.keyword_style:
                yield from self._function_head(source, node, detail)

    def _inside(self, text, start, end, wanted, detail, trailing_wanted=None):
        """The gap just inside an opener, and the gap just inside its closer. `start` is the offset after the
        opener; `end` is the offset of the closer (or, for a part, of its last character)."""
        inner = text[start:end]  # empty if the closer comes before the opener
        blank = "\n" in inner or not inner.strip()
        if blank:
            return
        leading = inner[: len(inner) - len(inner.lstrip(" \t"))]
        trailing = inner[len(inner.rstrip(" \t")):]
        trailing_wanted = wanted if trailing_wanted is None else trailing_wanted
        for gap_start, actual, want in ((start, leading, wanted), (end - len(trailing), trailing, trailing_wanted)):
            offset = self.fault_offset(gap_start, actual, want)
            if offset is not None:
                yield offset, detail

    def _function_head(self, source, node, detail):
        line = source.lines[node.line - 1]
        start = len(line.encode("utf-8")[: node.col - 1].decode("utf-8")) + len(node.name)
        # The parser accepts only `name`, `(`, `)` on one line, so the head always matches here.
        m = re.match(r"^([ \t]*)\(([ \t]*)\)([ \t]*)(\{?)", line[start:])
        base = source.line_starts[node.line - 1] + start
        wanted = ("", "", " ")
        positions = (base, base + len(m.group(1)) + 1, base + len(m.group(1)) + 1 + len(m.group(2)) + 1)
        for i, (gap, want, where) in enumerate(zip(m.groups()[:3], wanted, positions)):
            if i == 2 and not m.group(4):
                continue  # no `{` on this line: FMT-003 and LAY-003 handle that
            offset = self.fault_offset(where, gap, want)
            if offset is not None:
                yield offset, detail
