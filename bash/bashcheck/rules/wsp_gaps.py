# python-kind: library
"""WSP: spaces inside brackets and around operators (WSP-006 and WSP-005)."""
from __future__ import annotations

__all__ = ["Wsp005", "Wsp006"]

import re
from typing import Iterator

from bashcheck.cstylefor import header_faults
from bashcheck.rules.wsp_shared import (
    LIST_OPERATORS,
    OWNED_ELSEWHERE,
    SPACED_REDIRECTS,
    TIGHT_REDIRECTS,
    _ARITH,
    _ARITH_OPENER,
    _BLANKS,
    _CLOSE,
    _ENCODING,
    _GROUP,
    _NEWLINE,
    _OP,
    _OPEN,
    _SPACE,
    _SUBSHELL,
    _TEST_OPEN,
    _TEXT,
    _Gaps,
    _arithmetic_regions,
    _fault_offset,
    _mask_expansions,
    _operator,
)
from bashcheck.sources import SourceFile


_BRACE_GROUP = 4

_ASSIGNED_NAME = re.compile(r"^[A-Za-z_]\w*\+?=$")

_FUNCTION_HEAD = re.compile(r"^([ \t]*)\(([ \t]*)\)([ \t]*)(\{?)")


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
                    token[1]
                    for token in source.outline.tokens
                    if token[0] == _OP
                    and token[_TEXT] == "|"
                    and low <= token[1] < high
                )
    return bars


class Wsp006(_Gaps):
    """One space either side of pipes, lists and redirections.

    That is `|`, `||`, `&&`, `>`, `>>`, `<` and `<<<`. None inside
    file-descriptor forms (`2>&1`, `>&2`) or before a here-document
    delimiter (`<<'EOF'`).
    """

    rule_id = "BSH-WSP-006"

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
            (offset, detail)
            for rule, offset, detail in header_faults(source)
            if rule == "WSP-006"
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
            for match in self.ARITHMETIC_OPERATOR.finditer(masked):
                yield from self._operator_gaps(start, masked, match)

    def _operator_gaps(self, start, masked, match):
        """The gaps either side of one operator inside arithmetic.

        Args:
            start: The offset where it starts.
            masked: The masked arithmetic text.
            match: The match of the operator.

        Yields:
            The offset and detail of each fault, none if the operator
            has nothing on one side.
        """
        before, after = masked[: match.start()], masked[match.end() :]
        if before.strip() == "" or after.strip() == "":
            return
        gap_before = before[len(before.rstrip(_BLANKS)) :]
        gap_after = after[: len(after) - len(after.lstrip(_BLANKS))]
        for gap_start, gap in (
            (start + match.start() - len(gap_before), gap_before),
            (start + match.end(), gap_after),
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

    rule_id = "BSH-WSP-005"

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
            (offset, detail)
            for rule, offset, detail in header_faults(source)
            if rule == "WSP-005"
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
        match = _FUNCTION_HEAD.match(line[start:])
        base = source.line_starts[node.line - 1] + start
        wanted = ("", "", _SPACE)
        positions = (
            base,
            base + len(match.group(1)) + 1,
            base + len(match.group(1)) + 1 + len(match.group(2)) + 1,
        )
        for index, (gap, want, where) in enumerate(
            zip(match.groups()[:3], wanted, positions)
        ):
            if index == 2 and not match.group(_BRACE_GROUP):
                # no `{` on this line: FMT-003 and LAY-003 handle that
                continue
            offset = _fault_offset(where, gap, want)
            if offset is not None:
                yield offset, detail
