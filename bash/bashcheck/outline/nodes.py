# python-kind: library
"""What an outline is made of: nodes, words, parts, redirects, comments.

Block tree ("outline") for Bash scripts, using only the Python standard
library.

The outline is the one shared structure that the structural rules read.
It records, for a whole file: every compound command and where it starts
and ends, every simple command with its words broken into quoted and
unquoted parts, redirections, here-document bodies, comments, and the
parent of every node.

It never runs, sources or evaluates the input. It reads no environment.

Node kinds and their fields
    script    body
    simple    assigns, words_, redirs          (words_[0] is the command word)
    pipeline  stages, negated, op_pos
    andor     items, ops, op_pos
    if        branches (kw 'if'/'elif', cond, body), else_body, else_pos
    while / until   cond, body
    for / select    var, items, arith, body
    case      subject, branches (patterns, body, terminator)
    group     body            ( { ...; } )
    subshell  body            ( ( ... ) )
    function  name, keyword_style, body_node
    time      body_node (None if `time` stands alone)
    arith     text            ( (( ... )) as a command )
    test      items           ( [[ ... ]] )
Every node also has: kind, line, col (1-based, col counted in bytes), end_line, parent, redirs, background.
"""
from __future__ import annotations

import bisect
import re
from typing import Iterator, Optional


class ParseError(Exception):
    def __init__(self, line: int, col: int, message: str) -> None:
        super().__init__(f"{line}:{col}: {message}")
        self.line, self.col, self.message = line, col, message


class Part:
    """One piece of a word.

    kind: lit | sq | dq | param | cmdsub | arith | backtick | ansic |
    procsub | array line, col: where the part starts in the file
    (1-based, col in bytes) inner: dq/param -> list[Part];
    cmdsub/procsub/backtick -> list[Node]; array -> list[Word]
    """

    __slots__ = (
        "kind",
        "start",
        "end",
        "text",
        "inner",
        "line",
        "col",
        "end_line",
        "end_col",
        "file_start",
        "file_end",
    )

    def __init__(
        self,
        kind: str,
        start: int,
        end: int,
        text: str,
        inner=None,
        line: int = 0,
        col: int = 0,
    ) -> None:
        self.kind, self.start, self.end, self.text, self.inner = (
            kind,
            start,
            end,
            text,
            inner,
        )
        self.line, self.col = line, col  # position in the file, in bytes
        self.end_line, self.end_col = (
            line,
            col,
        )  # position of the last character (set for arrays)
        self.file_start, self.file_end = (
            start,
            end,
        )  # character offsets in the whole file

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Part({self.kind},{self.text!r})"


class Word:
    __slots__ = ("parts", "start", "end", "text", "line", "col")

    def __init__(
        self,
        parts: list[Part],
        start: int,
        end: int,
        text: str,
        line: int,
        col: int,
    ) -> None:
        self.parts, self.start, self.end, self.text, self.line, self.col = (
            parts,
            start,
            end,
            text,
            line,
            col,
        )

    def is_plain(self) -> bool:
        """True if the word is a single unquoted literal (a possible reserved word)."""
        return len(self.parts) == 1 and self.parts[0].kind == "lit"

    def static_value(self) -> Optional[str]:
        """The word's value if it has no expansions, else None."""
        out = []
        for part in self.parts:
            text = self._plain_text(part)
            if text is None:
                return None
            out.append(text)
        return "".join(out)

    @staticmethod
    def _plain_text(part) -> Optional[str]:
        """The unescaped text of one plain part (literal or quoted literal), or None if it has an expansion."""
        if part.kind == "lit":
            return _unescape(part.text)
        if part.kind == "sq":
            return part.text[1:-1]
        if part.kind == "dq" and all(
            inner.kind == "lit" for inner in part.inner
        ):
            return "".join(_unescape(inner.text) for inner in part.inner)
        return None

    def __repr__(self) -> str:  # pragma: no cover
        return f"Word({self.text!r})"


def _unescape(text: str) -> str:
    return re.sub(r"\\(.)", r"\1", text, flags=re.S)


class Redirect:
    __slots__ = ("op", "fd", "target", "line", "col", "heredoc")

    def __init__(self, op, fd, line, col) -> None:
        self.op, self.fd, self.line, self.col = op, fd, line, col
        self.target: Optional[Word] = None
        self.heredoc: Optional[dict] = (
            None  # delimiter, quoted, strip_tabs, body, body_line, end_line, parts
        )


class Comment:
    __slots__ = ("line", "col", "text", "own_line")

    def __init__(self, line, col, text, own_line) -> None:
        self.line, self.col, self.text, self.own_line = (
            line,
            col,
            text,
            own_line,
        )


class Node:
    def __init__(self, kind: str, line: int, col: int) -> None:
        self.kind = kind
        self.line, self.col, self.end_line = line, col, line
        self.parent: Optional[Node] = None
        self.redirs: list[Redirect] = []
        self.background = False
        self.close: Optional[tuple[int, int]] = (
            None  # line, col of fi / done / esac / } / ) / ]]
        )
        self.semicolon: Optional[tuple[int, int]] = (
            None  # line, col of the ; that ends this statement
        )
        self.do_pos: Optional[tuple[int, int]] = (
            None  # line, col of `do` (loops)
        )

    # -- structure helpers
    # -------------------------------------------------
    def body_lists(self) -> Iterator[list["Node"]]:
        """The lists of child statements this node holds, in source order:
        a block's body, the condition and body of each branch, the
        stages of a pipeline, and so on."""
        kind = self.kind
        if kind in ("script", "group", "subshell"):
            yield self.body
        elif kind == "if":
            yield from self._if_lists()
        elif kind in ("while", "until"):
            yield self.cond
            yield self.body
        elif kind in ("for", "select"):
            yield self.body
        elif kind == "case":
            for branch in self.branches:
                yield branch.body
        else:
            yield from self._other_lists()

    def _if_lists(self) -> Iterator[list["Node"]]:
        for branch in self.branches:
            yield branch.cond
            yield branch.body
        if self.else_body is not None:
            yield self.else_body

    def _other_lists(self) -> Iterator[list["Node"]]:
        """The lists of a function, `time`, a pipeline or an and-or list."""
        kind = self.kind
        if kind == "function":
            yield [self.body_node]
        elif kind == "time":
            if self.body_node is not None:
                yield [self.body_node]
        elif kind == "pipeline":
            yield self.stages
        elif kind == "andor":
            yield self.items

    def children(self) -> Iterator["Node"]:
        for lst in self.body_lists():
            yield from lst

    def words(self) -> Iterator[Word]:
        """Every word that belongs directly to this node."""
        kind = self.kind
        if kind == "simple":
            yield from self.assigns
            yield from self.words_
        elif kind in ("for", "select"):
            yield from self._loop_words()
        elif kind == "case":
            yield from self._case_words()
        elif kind == "test":
            yield from self._test_words()
        elif kind == "arith":
            yield Word(self.parts, 0, 0, self.text, self.line, self.col)
        for redirect in self.redirs:
            yield redirect.target

    def _test_words(self) -> Iterator[Word]:
        yield from (item for item in self.items if isinstance(item, Word))

    def _loop_words(self) -> Iterator[Word]:
        if self.items:
            yield from self.items
        if self.arith_parts:
            yield Word(self.arith_parts, 0, 0, self.arith, self.line, self.col)

    def _case_words(self) -> Iterator[Word]:
        yield self.subject
        for branch in self.branches:
            yield from branch.patterns

    def substitutions(self) -> Iterator[list["Node"]]:
        """Statement lists inside this node's own words and here-document bodies."""
        for word in self.words():
            yield from _word_subs(word.parts)
        for redirect in self.redirs:
            if redirect.heredoc is not None and redirect.heredoc.get("parts"):
                yield from _word_subs(redirect.heredoc["parts"])

    def walk_outside_functions(self) -> Iterator["Node"]:
        """This node and its descendants, but not the body of a function: a
        function node is yielded, not entered (its body is code inside a
        function, which the rules that read the top level do not judge).
        """
        yield self
        if self.kind == "function":
            return
        for child in self.children():
            yield from child.walk_outside_functions()
        for lst in self.substitutions():
            for node in lst:
                yield from node.walk_outside_functions()

    def memo(self, key: str, build):
        """A fact about this subtree that several rules need, worked out once: `build()` runs the first time `key` is asked for."""
        cache = self.__dict__.setdefault("_memo", {})
        if key not in cache:
            cache[key] = build()
        return cache[key]

    def walk(self, into_substitutions: bool = True) -> Iterator["Node"]:
        """This node and every descendant, depth first, in source order (the nodes of the substitutions after the children)."""
        found: list["Node"] = []
        self._collect(found, into_substitutions)
        return iter(found)

    def _collect(self, found: list, into_substitutions: bool) -> None:
        found.append(self)
        for child in self.children():
            child._collect(found, into_substitutions)
        if into_substitutions:
            for lst in self.substitutions():
                for node in lst:
                    node._collect(found, into_substitutions)

    @property
    def depth_in_function(self) -> int:
        """Number of enclosing compound blocks since the nearest function (LAY-007)."""
        depth, ancestor = 0, self.parent
        while ancestor is not None and ancestor.kind not in (
            "function",
            "script",
        ):
            is_function_body = (
                ancestor.kind == "group"
                and ancestor.parent is not None
                and ancestor.parent.kind == "function"
            )
            if (
                ancestor.kind
                in (
                    "if",
                    "while",
                    "until",
                    "for",
                    "select",
                    "case",
                    "group",
                    "subshell",
                )
                and not is_function_body
            ):
                depth += 1
            ancestor = ancestor.parent
        return depth

    def __repr__(self) -> str:  # pragma: no cover
        return f"<{self.kind} {self.line}:{self.col}>"


class Branch:
    """An if/elif branch."""

    def __init__(self, kw, line, col, cond, body) -> None:
        self.kw, self.line, self.col, self.cond, self.body = (
            kw,
            line,
            col,
            cond,
            body,
        )
        self.then_pos: Optional[tuple[int, int]] = None  # line, col of `then`


class CaseBranch:
    def __init__(
        self,
        patterns,
        body,
        terminator,
        line,
        col,
        term_pos=None,
        paren_pos=None,
    ) -> None:
        self.patterns, self.body, self.terminator, self.line, self.col = (
            patterns,
            body,
            terminator,
            line,
            col,
        )
        self.term_pos = term_pos  # line, col of ;; ;& ;;&
        self.paren_pos = paren_pos  # line, col of the ) that ends the patterns


def _word_subs(parts: list[Part]) -> Iterator[list[Node]]:
    for part in parts:
        if part.kind in ("cmdsub", "procsub", "backtick"):
            yield part.inner
        elif part.kind in ("dq", "param", "arith"):
            yield from _word_subs(part.inner)
        elif part.kind == "array":
            for word in part.inner:
                yield from _word_subs(word.parts)


class Source:
    def __init__(self, text: str) -> None:
        self.text = text
        self.line_starts = [0] + [
            index + 1
            for index, character in enumerate(text)
            if character == "\n"
        ]

    def file_offset(self, offset: int) -> int:
        """Offset in the whole file of character i of this text (the same, for the file itself)."""
        return offset

    def pos(self, offset: int) -> tuple[int, int]:
        line = bisect.bisect_right(self.line_starts, offset) - 1
        start = self.line_starts[line]
        return line + 1, len(self.text[start:offset].encode("utf-8")) + 1


class Outline:
    """The result of parsing one file."""

    def __init__(
        self,
        script: Node,
        comments: list[Comment],
        source: "Source",
        semicolons=None,
        tokens=None,
    ) -> None:
        self.script, self.comments, self.source = script, comments, source
        self.tokens: list[tuple[str, int, int, str]] = (
            tokens or []
        )  # kind, start, end, text; offsets in the file
        self.semicolons: list[tuple[int, int]] = (
            semicolons or []
        )  # line, col of every ';' separator
        self._data_index: Optional[tuple[list[int], list[int]]] = (
            None  # starts and ends of the data spans, merged
        )
        self._nodes: Optional[list[Node]] = None
        self._memo: dict = {}

    def walk(self) -> Iterator[Node]:
        """Every node of the file in source order. The tree is not changed
        once it is parsed, so it is walked once and the list is kept for
        every rule that asks."""
        if self._nodes is None:
            self._nodes = list(self.script.walk())
        return iter(self._nodes)

    def memo(self, key: str, build):
        """A fact about this file that several rules need, worked out once: `build()` runs the first time `key` is asked for."""
        if key not in self._memo:
            self._memo[key] = build()
        return self._memo[key]

    def token_rows(self) -> list[list[tuple[str, int, int, str]]]:
        """The tokens in lists of siblings. A token inside another (a
        command inside `$( )` or backticks) is in a list of its own, so
        whitespace is only ever compared between tokens at the same
        level.
        """
        rows: dict[int, list[tuple[str, int, int, str]]] = {}
        open_tokens: list[tuple[str, int, int, str]] = []
        for token in sorted(
            self.tokens, key=lambda entry: (entry[1], -entry[2])
        ):
            while open_tokens and open_tokens[-1][2] <= token[1]:
                open_tokens.pop()
            rows.setdefault(
                id(open_tokens[-1]) if open_tokens else 0, []
            ).append(token)
            open_tokens.append(token)
        return list(rows.values())

    def parts(self) -> Iterator[tuple[Part, bool]]:
        """Every word part anywhere in the file, with whether it is inside
        double quotes. A command substitution starts a new context, so
        quotes around it do not reach what it holds. The body of a
        here-document is not counted as quoted."""

        def walk(parts, quoted):
            for part in parts:
                yield part, quoted
                if part.kind == "dq":
                    yield from walk(part.inner, True)
                elif part.kind in ("param", "arith"):
                    yield from walk(part.inner or [], quoted)
                elif part.kind == "array":
                    for element in part.inner:
                        yield from walk(element.parts, False)

        for node in self.walk():
            for word in node.words():
                yield from walk(word.parts, False)
            for redirect in node.redirs:
                if redirect.heredoc is not None and redirect.heredoc.get(
                    "parts"
                ):
                    yield from walk(redirect.heredoc["parts"], False)

    def in_data(self, offset: int) -> bool:
        """True if the character at this file offset is inside a quoted
        string or a here-document body: text that is data, not
        layout."""
        if self._data_index is None:
            self._data_index = _merged(sorted(_data_spans(self)))
        starts, ends = self._data_index
        index = (
            bisect.bisect_right(starts, offset) - 1
        )  # the last span that starts at or before the offset
        return index >= 0 and offset < ends[index]


def _merged(spans: list[tuple[int, int]]) -> tuple[list[int], list[int]]:
    """Sorted spans joined into separate ones, as two lists (starts, ends),
    so that a point can be found by search. A point is inside the merged
    spans exactly when it is inside one of the originals.
    """
    starts: list[int] = []
    ends: list[int] = []
    for start, end in spans:
        if ends and start <= ends[-1]:
            ends[-1] = max(ends[-1], end)
        else:
            starts.append(start)
            ends.append(end)
    return starts, ends


def _data_spans(tree: "Outline") -> Iterator[tuple[int, int]]:
    def walk_parts(parts):
        for part in parts:
            if part.kind in ("sq", "dq"):
                yield part.file_start, part.file_end
            elif part.kind in ("dq", "param"):
                yield from walk_parts(part.inner)
            elif part.kind == "array":
                for element in part.inner:
                    yield from walk_parts(element.parts)

    for node in tree.walk():
        for word in node.words():
            yield from walk_parts(word.parts)
        for redirect in node.redirs:
            if redirect.heredoc is not None:
                yield redirect.heredoc["file_start"], redirect.heredoc[
                    "file_end"
                ]


def dump(node: Node, indent: int = 0) -> str:
    """Readable tree, for humans and for golden tests."""
    pad = "  " * indent
    head = f"{pad}{node.kind} {node.line}:{node.col}-{node.end_line}"
    if node.kind == "function":
        head += f" {node.name}"
    elif node.kind == "simple":
        head += " " + " ".join(
            word.text for word in node.assigns + node.words_
        )
    lines = [head]
    if node.kind == "if":
        lines += _dump_if(node, pad, indent)
    elif node.kind == "case":
        lines += _dump_case(node, pad, indent)
    else:
        lines += [dump(child, indent + 1) for child in node.children()]
    return "\n".join(lines)


def _dump_if(node: Node, pad: str, indent: int) -> list[str]:
    lines = []
    for branch in node.branches:
        lines.append(f"{pad}  {branch.kw} {branch.line}:{branch.col}")
        lines += [
            dump(child, indent + 2) for child in branch.cond + branch.body
        ]
    if node.else_body is not None:
        lines.append(f"{pad}  else {node.else_pos[0]}:{node.else_pos[1]}")
        lines += [dump(child, indent + 2) for child in node.else_body]
    return lines


def _dump_case(node: Node, pad: str, indent: int) -> list[str]:
    lines = []
    for branch in node.branches:
        lines.append(
            f"{pad}  branch {branch.line}:{branch.col} "
            + " | ".join(pattern.text for pattern in branch.patterns)
        )
        lines += [dump(child, indent + 2) for child in branch.body]
    return lines
