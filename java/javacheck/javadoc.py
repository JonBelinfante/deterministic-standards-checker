# python-kind: library
"""What a Javadoc comment holds, and which declaration it belongs to.

A Javadoc comment is a `/** ... */` comment. A `///` comment is an
ordinary comment under Java 21 (standard decision B7) and is never read
here. The text of a comment is read by hand, with no Unicode data: its
margin of blanks and stars is dropped, a block tag is an `@` that starts
a line, and an inline tag is a `{@name ...}` with balanced braces. It
judges nothing: a rule decides what is missing or dangling.
"""

__all__ = [
    "Attachment",
    "BlockTag",
    "InlineTag",
    "Javadoc",
    "Reference",
    "attach",
    "read",
]

from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from javacheck.nodes import below
from javacheck.syntax import ascii as ascii_sets
from javacheck.syntax.decode import decode
from javacheck.syntax.tokens import Comment
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import (
    CommentRef,
    CompactConstructorDecl,
    CompilationUnit,
    ConstructorDecl,
    EnumConstant,
    FieldDecl,
    MethodDecl,
    PackageDecl,
    TypeDecl,
)

_ASCII_MAX = 127

_INLINE_TAG = "{@"
_NEWLINE = "\n"
_SPACE = " "

_BLANKS = " \t\f\r\n"
_MARGIN = " \t\f"
_WITH_ARGUMENT = frozenset(("param", "throws", "exception"))
_BLOCK_REFERENCES = frozenset(("see", "throws", "exception"))
_INLINE_REFERENCES = frozenset(("link", "linkplain"))
_DECLARATIONS = (
    PackageDecl,
    TypeDecl,
    MethodDecl,
    ConstructorDecl,
    CompactConstructorDecl,
    FieldDecl,
    EnumConstant,
)
_OPENING = {"(": 1, "<": 1, ")": -1, ">": -1}


@dataclass(frozen=True)
class InlineTag:
    """An inline tag, `{@name text}`.

    Attributes:
        name: The name, without the `@`.
        text: What follows the name, with blanks squeezed to one space.
    """

    name: str
    text: str


@dataclass(frozen=True)
class BlockTag:
    """A block tag: an `@` that starts a line, and what follows it.

    Attributes:
        name: The name, without the `@`.
        text: Everything after the name, to the next block tag, with
            blanks squeezed to one space.
        argument: For `param`, `throws` and `exception`, the first word
            of the text (a name, a type or `<T>`); otherwise empty.
        description: The text after the argument, or all of it.
    """

    name: str
    text: str
    argument: str
    description: str

    @property
    def is_type_parameter(self) -> bool:
        """Say whether this is `@param <T>`, a tag for a type parameter.

        Returns:
            True for a `param` tag whose argument is `<name>`.
        """
        arg = self.argument
        return (
            self.name == "param"
            and len(arg) > 2
            and arg[0] == "<"
            and arg[-1] == ">"
        )


@dataclass(frozen=True)
class Reference:
    """A name a comment points to, from a link, `@see` or `@throws`.

    Attributes:
        tag: One of "link", "linkplain", "see", "throws", "exception".
        target: The first word of the tag's text, with parentheses and
            angle brackets kept whole, as `Foo#bar(int, Baz)`.
        qualifier: The target before the first `#`; empty for `#member`.
        identifiers: Every identifier in the target, in order.
    """

    tag: str
    target: str
    qualifier: str
    identifiers: tuple[str, ...]


@dataclass(frozen=True)
class Javadoc:
    """What one Javadoc comment holds.

    Attributes:
        first_sentence: The text up to the first period followed by a
            blank or by the end, or up to the first block tag. Inline
            tags are part of it. Empty when there is none.
        description: The text before the first block tag.
        tags: The block tags in order.
        inline_tags: Every inline tag in order, in the description and
            in the block tags. A tag inside another's braces is not one.
        references: The `{@link}`, `{@linkplain}`, `@see`, `@throws`
            and `@exception` targets in the order written.
    """

    first_sentence: str
    description: str
    tags: tuple[BlockTag, ...]
    inline_tags: tuple[InlineTag, ...]
    references: tuple[Reference, ...]

    @property
    def inherits(self) -> bool:
        """Say whether the comment holds `{@inheritDoc}`.

        Returns:
            True when an inline tag is `inheritDoc`.
        """
        return any(tag.name == "inheritDoc" for tag in self.inline_tags)


@dataclass(frozen=True)
class Attachment:
    """Which declaration each Javadoc comment of a file belongs to.

    Attributes:
        by_declaration: Each documented declaration and its comment.
        dangling: The Javadoc comments that belong to no declaration,
            in the order of the file.
    """

    by_declaration: dict[Node, Comment]
    dangling: tuple[Comment, ...]

    def comment_of(self, declaration: Node) -> Comment | None:
        """Give the Javadoc comment of a declaration.

        Args:
            declaration: A node of the unit.

        Returns:
            The comment, or None.
        """
        return self.by_declaration.get(declaration)


def _squeeze(text: str) -> str:
    out: list[str] = []
    pending = False
    for char in text:
        if char in _BLANKS:
            pending = bool(out)
            continue
        if pending:
            out.append(_SPACE)
            pending = False
        out.append(char)
    return "".join(out)


def _lines(text: str) -> list[str]:
    lines = decode(text.encode("utf-8", "replace")).lines
    starts = lines.starts
    return [
        text[
            start : (
                starts[index + 1] - len(lines.ends[index])
                if index + 1 < len(starts)
                else len(text)
            )
        ]
        for index, start in enumerate(starts)
    ]


def _body(comment: Comment) -> str:
    text = comment.text[3:]
    if text.endswith("*/"):
        text = text[:-2]
    margin = (
        line.lstrip(_MARGIN).lstrip("*").strip(_MARGIN)
        for line in _lines(text)
    )
    return _NEWLINE.join(margin)


def _close(text: str, start: int) -> int:
    # Find the brace that closes the one before a position.
    #
    # Args:
    #     text: The text.
    #     start: The index just after an opening brace.
    #
    # Returns:
    #     The index after the closing brace, or -1.
    depth = 1
    for index in range(start, len(text)):
        depth += (text[index] == "{") - (text[index] == "}")
        if depth == 0:
            return index + 1
    return -1


def _inline_spans(text: str) -> list[tuple[int, int, InlineTag]]:
    found = []
    at = text.find(_INLINE_TAG)
    while at >= 0:
        end = at + 2
        while end < len(text) and text[end] not in _BLANKS + "}":
            end += 1
        close = _close(text, end) if end > at + 2 else -1
        if close < 0:
            at = text.find(_INLINE_TAG, at + 2)
            continue
        found.append(
            (
                at,
                close,
                InlineTag(text[at + 2 : end], _squeeze(text[end : close - 1])),
            )
        )
        at = text.find(_INLINE_TAG, close)
    return found


def _is_block_start(
    text: str, at: int, spans: list[tuple[int, int, InlineTag]]
) -> bool:
    return (
        text[at] == "@"
        and at + 1 < len(text)
        and ascii_sets.is_letter(text[at + 1])
        and not any(start < at < end for start, end, _ in spans)
    )


def _block_starts(
    text: str, spans: list[tuple[int, int, InlineTag]]
) -> list[int]:
    starts = [0] if text else []
    at = text.find(_NEWLINE)
    while at >= 0:
        starts.append(at + 1)
        at = text.find(_NEWLINE, at + 1)
    return [
        at
        for at in starts
        if at < len(text) and _is_block_start(text, at, spans)
    ]


def _block_tag(segment: str) -> BlockTag:
    end = 0
    while end < len(segment) and segment[end] not in _BLANKS:
        end += 1
    name, text = segment[:end], _squeeze(segment[end:])
    if name not in _WITH_ARGUMENT:
        return BlockTag(name, text, "", text)
    argument, _, description = text.partition(_SPACE)
    return BlockTag(name, text, argument, description)


def _first_sentence(main: str, spans: list[tuple[int, int, InlineTag]]) -> str:
    inside = bytearray(len(main) + 1)
    for start, end, _ in spans:
        inside[start:end] = b"\x01" * (end - start)
    for index, char in enumerate(main):
        if (
            char == "."
            and not inside[index]
            and (index + 1 == len(main) or main[index + 1] in _BLANKS)
        ):
            return _squeeze(main[: index + 1])
    return _squeeze(main)


def _target(text: str) -> str:
    depth = 0
    for index, char in enumerate(text):
        depth += _OPENING.get(char, 0)
        if char == _SPACE and depth <= 0:
            return text[:index]
    return text


def _identifiers(text: str) -> tuple[str, ...]:
    runs: list[str] = []
    current: list[str] = []
    for char in text + _SPACE:
        if (
            ascii_sets.is_letter(char)
            or ascii_sets.is_digit(char)
            or char in "_$"
            or ord(char) > _ASCII_MAX
        ):
            current.append(char)
            continue
        if current and not ascii_sets.is_digit(current[0]):
            runs.append("".join(current))
        current = []
    return tuple(runs)


def _reference(tag: str, text: str) -> Reference | None:
    if not text or text[0] in '"<':
        return None
    target = _target(text)
    return Reference(
        tag, target, target.partition("#")[0], _identifiers(target)
    )


def _references(
    body: str,
    spans: list[tuple[int, int, InlineTag]],
    starts: list[int],
    tags: tuple[BlockTag, ...],
) -> tuple[Reference, ...]:
    found: list[tuple[int, Reference | None]] = [
        (
            start,
            (
                _reference(tag.name, tag.argument or tag.text)
                if tag.name in _BLOCK_REFERENCES
                else None
            ),
        )
        for start, tag in zip(starts, tags, strict=True)
    ]
    found += [
        (
            start,
            (
                _reference(tag.name, tag.text)
                if tag.name in _INLINE_REFERENCES
                else None
            ),
        )
        for start, _, tag in spans
    ]
    return tuple(
        ref
        for _, ref in sorted(found, key=lambda pair: pair[0])
        if ref is not None
    )


def read(comment: Comment) -> Javadoc:
    """Read what a Javadoc comment holds.

    Args:
        comment: A comment of kind "javadoc".

    Returns:
        Its first sentence, description, block tags, inline tags and
        references.

    Raises:
        ValueError: The comment is not a Javadoc comment, for example a
            `///` comment.
    """
    if comment.kind != "javadoc":
        raise ValueError("not a Javadoc comment")
    body = _body(comment)
    spans = _inline_spans(body)
    starts = _block_starts(body, spans)
    ends = [*starts[1:], len(body)][: len(starts)]
    tags = tuple(
        _block_tag(body[start + 1 : end])
        for start, end in zip(starts, ends, strict=True)
    )
    main = body[: starts[0]] if starts else body
    return Javadoc(
        _first_sentence(main, spans),
        _squeeze(main),
        tags,
        tuple(tag for _, _, tag in spans),
        _references(body, spans, starts, tags),
    )


def _anchors(declaration: Node) -> set[int]:
    # The tokens a comment may stand before to document a declaration.
    modifiers = getattr(declaration, "modifiers", None)
    return {
        declaration.first,
        *(modifiers.order if modifiers is not None else ()),
    }


def _anchored(
    unit: CompilationUnit, last: dict[int, Comment]
) -> Iterator[tuple[Node, list[int]]]:
    # Each declaration, with the tokens of it that a comment stands
    # before.
    for found in below(unit):
        if isinstance(found, _DECLARATIONS):
            yield found, sorted(
                index for index in _anchors(found) if index in last
            )


def _last_before_each_token(
    refs: Sequence[CommentRef], comments: Sequence[Comment]
) -> tuple[dict[int, Comment], list[Comment]]:
    last: dict[int, Comment] = {}
    displaced: list[Comment] = []
    for ref in refs:
        found = comments[ref.comment]
        if found.kind != "javadoc":
            continue
        if ref.first in last:
            displaced.append(last[ref.first])
        last[ref.first] = found
    return last, displaced


def attach(unit: CompilationUnit, comments: Sequence[Comment]) -> Attachment:
    """Say which declaration each Javadoc comment belongs to.

    A Javadoc comment belongs to the declaration whose first token (an
    annotation or modifier included), or one of whose annotations or
    modifier words, is the token that follows the comment. Ordinary
    comments between the two do not matter. Of several Javadoc comments
    before one token, or before the tokens of one declaration, the last
    belongs to it and the others are dangling. A declaration is a
    package, a type (also a local one), a method, a constructor, a field
    or an enum constant.

    Args:
        unit: The compilation unit.
        comments: The comments of the file, as the lexer lists them.

    Returns:
        The attachment, with the dangling comments in file order.
    """
    last, dangling = _last_before_each_token(unit.comments, comments)
    attached: dict[Node, Comment] = {}
    used: set[int] = set()
    for found, anchors in _anchored(unit, last):
        if anchors:
            attached[found] = last[anchors[-1]]
            used.update(anchors)
            dangling += [last[index] for index in anchors[:-1]]
    dangling += [item for index, item in last.items() if index not in used]
    return Attachment(
        attached, tuple(sorted(dangling, key=lambda item: item.start))
    )
