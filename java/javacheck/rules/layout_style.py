# python-kind: library
"""The layout rules on escapes, statements, declarations, modifiers.

JAV-LAY-007 to JAV-LAY-011. Each judges the raw text of a token where it
matters (Java decision 013): an escape is found in the raw text, a
literal suffix is read from the raw token.
"""

__all__ = ["Lay007", "Lay008", "Lay009", "Lay010", "Lay011", "RULES"]

from collections.abc import Iterator
import itertools
from typing import override

from javacheck import nodes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    escapes,
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

LITERAL_KINDS = ("string", "char", "textblock")
BODIES = (
    tree_decls.MethodDecl,
    tree_decls.ConstructorDecl,
    tree_decls.CompactConstructorDecl,
    tree_decls.Initializer,
    tree_exprs.Lambda,
)
SWITCHES = (tree_stmts.SwitchStatement, tree_stmts.SwitchExpression)
MODIFIER_ORDER = (
    "public",
    "protected",
    "private",
    "abstract",
    "default",
    "static",
    "sealed",
    "non-sealed",
    "final",
    "transient",
    "volatile",
    "synchronized",
    "native",
    "strictfp",
)
RANK = {word: place for place, word in enumerate(MODIFIER_ORDER)}


def _escape_spans(text: str) -> Iterator[tuple[int, int]]:
    # Give the raw start and end of each Unicode escape of a text.
    found = escapes.translate(text)
    offsets = found.offsets
    for index in range(len(offsets) - 1):
        if offsets[index + 1] - offsets[index] > 1:
            yield offsets[index], offsets[index + 1]


def _within(
    literals: list[tuple[int, int]], position: int, span: tuple[int, int]
) -> bool:
    # Say whether a span is strictly inside the literal at a position.
    if position >= len(literals):
        return False
    return literals[position][0] < span[0] and span[1] < literals[position][1]


def _outside_literals(
    spans: Iterator[tuple[int, int]], source: Source
) -> Iterator[int]:
    # Give the raw start of each escape that is not strictly inside a
    # string, character or text-block literal.
    literals = [
        (token.start, token.end)
        for token in source.parsed.tokens
        if token.kind in LITERAL_KINDS
    ]
    position = 0
    for start, end in spans:
        while position < len(literals) and literals[position][1] <= start:
            position += 1
        if not _within(literals, position, (start, end)):
            yield start


class Lay007(base.Rule):
    """JAV-LAY-007: a Unicode escape stands only in a literal."""

    rule_id = "JAV-LAY-007"

    @override
    def check_source(self, source: Source) -> base.Outcome:
        parsed = source.parsed
        lines = parsed.decoded.lines
        spans = _escape_spans(parsed.decoded.text)
        found = []
        for offset in _outside_literals(spans, source):
            line, column = lines.position(offset)
            found.append(
                base.Finding(
                    line,
                    column,
                    "a Unicode escape stands outside a string, character "
                    "or text-block literal",
                )
            )
        return base.report(found)


def _switch_open(node: tree_base.Node, source: Source) -> int:
    # Give the index of the `{` token of a switch.
    tokens = source.parsed.tokens
    index = node.selector.last + 1
    while tokens[index].text != "{" or tokens[index].kind != "sep":
        index += 1
    return index


def _groups(
    body: tree_base.Node, source: Source
) -> Iterator[tuple[int, tuple[tree_base.Node, ...]]]:
    # Give each run of statements below a body, with its opening `{`.
    for found in nodes.below(body):
        if isinstance(found, tree_stmts.Block):
            yield found.first, found.statements
        elif isinstance(found, SWITCHES):
            colon = tuple(
                itertools.chain.from_iterable(
                    case.body for case in found.cases if not case.is_arrow
                )
            )
            if colon:
                yield _switch_open(found, source), colon


def _offenders(
    opening: int, statements: tuple[tree_base.Node, ...], source: Source
) -> Iterator[int]:
    # Give the raw offset of each statement that shares a line.
    tokens = source.parsed.tokens
    lines = source.parsed.decoded.lines
    previous = tokens[opening].start
    for statement in statements:
        start = tokens[statement.first].start
        if lines.position(start)[0] == lines.position(previous)[0]:
            yield start
        previous = tokens[statement.last].end - 1


class Lay008(base.NodeRule):
    """JAV-LAY-008: one statement per line."""

    rule_id = "JAV-LAY-008"
    node_types = BODIES

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if any(isinstance(parent, BODIES) for parent in parents):
            return base.Outcome()
        offsets = sorted(
            itertools.chain.from_iterable(
                _offenders(opening, statements, source)
                for opening, statements in _groups(node, source)
            )
        )
        lines = source.parsed.decoded.lines
        found: dict[int, base.Finding] = {}
        for offset in offsets:
            line, column = lines.position(offset)
            found.setdefault(
                line,
                base.Finding(
                    line,
                    column,
                    "a statement begins on the line where another statement "
                    "or a brace ends",
                ),
            )
        return base.report(found.values())


class Lay009(base.NodeRule):
    """JAV-LAY-009: a declaration declares one variable."""

    rule_id = "JAV-LAY-009"
    node_types = (tree_stmts.LocalVariableStatement, tree_decls.FieldDecl)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        header = isinstance(parents[-1], tree_stmts.ForStatement) and any(
            node is item for item in parents[-1].init
        )
        if header or len(node.declarators) < 2:
            return base.report(())
        second = source.parsed.tokens[node.declarators[1].name]
        return base.report(
            (
                base.at_token(
                    source,
                    second,
                    "a declaration declares more than one variable",
                ),
            )
        )


class Lay010(base.NodeRule):
    """JAV-LAY-010: a long literal ends in an upper-case L."""

    rule_id = "JAV-LAY-010"
    node_types = (tree_exprs.Literal,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        token = source.parsed.tokens[node.first]
        raw = source.text[token.start : token.end]
        if node.kind == "int" and raw.endswith("l"):
            return base.report(
                (
                    base.at_token(
                        source, token, "a long literal ends in a lower-case l"
                    ),
                )
            )
        return base.report(())


def _word(source: Source, index: int) -> str:
    # Give the modifier a word token stands for.
    text = source.parsed.tokens[index].text
    return "non-sealed" if text == "non" else text


def _first_out_of_order(
    modifiers: tree_types.Modifiers, source: Source
) -> int | None:
    # Give the token of the first modifier written after a later one.
    highest = -1
    for index in modifiers.words:
        place = RANK[_word(source, index)]
        if place < highest:
            return index
        highest = place
    return None


class Lay011(base.NodeRule):
    """JAV-LAY-011: modifiers stand in the recommended order."""

    rule_id = "JAV-LAY-011"
    node_types = (
        tree_decls.FieldDecl,
        tree_decls.MethodDecl,
        tree_decls.ConstructorDecl,
        tree_decls.CompactConstructorDecl,
        tree_decls.TypeDecl,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if node.modifiers is None:
            return base.report(())
        index = _first_out_of_order(node.modifiers, source)
        if index is None:
            return base.report(())
        return base.report(
            (
                base.at_token(
                    source,
                    source.parsed.tokens[index],
                    "a modifier stands after one that belongs after it",
                ),
            )
        )


RULES: tuple[type[base.Rule], ...] = (Lay007, Lay008, Lay009, Lay010, Lay011)
