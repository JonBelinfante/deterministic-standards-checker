# python-kind: library
"""The projection of the tree that cmark gives as XML.

cmark escapes `<`, `>`, `&` and `"` in text and in attribute values, so
its output is read as tags and the characters between them. No XML
library is used, and nothing that a document declares is expanded.
"""

from __future__ import annotations

__all__ = ["Element", "project", "read"]

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
import re

from tools import oracle_blocks as blocks

_TOKEN = re.compile(
    r"""
      <[?!][^>]*+>                    # the declarations at the top
    | </ (?P<closed> [a-z_]++) >
    | < (?P<name> [a-z_]++) (?P<inside> [^<>]*+) >
    | (?P<characters> [^<]++)
    """,
    re.ASCII | re.VERBOSE,
)
_ATTRIBUTE = re.compile(r'([a-z:]++)="([^"]*+)"', re.ASCII)
_ENTITY = re.compile(r"&(lt|gt|quot|apos|amp);", re.ASCII)
_ENTITIES = {"lt": "<", "gt": ">", "quot": '"', "apos": "'", "amp": "&"}
_SOURCEPOS = re.compile(r"(\d++):(\d++)-\d++:\d++", re.ASCII)
_SPACE_RUN = re.compile(r"[ \t]*+", re.ASCII)
_ATX = re.compile(r"#{1,6}(?:[ \t]|\Z)", re.ASCII)
_TRANSPARENT = frozenset({"emph", "strong"})
_BREAKS = frozenset({"softbreak", "linebreak"})
_LEAVES = {"code": blocks.CODE, "html_inline": blocks.HTML}


@dataclass
class Element:
    """One element of cmark's XML.

    Attributes:
        name: The name of the element.
        attributes: Its attributes, their values decoded.
        children: The elements inside it, in order.
        literal: The characters directly inside it, decoded.
    """

    name: str
    attributes: dict[str, str]
    children: list[Element] = field(default_factory=list)
    literal: str = ""


def _decoded(text: str) -> str:
    return _ENTITY.sub(lambda found: _ENTITIES[found[1]], text)


def _element(token: re.Match[str]) -> Element:
    pairs = _ATTRIBUTE.findall(token["inside"])
    attributes = {name: _decoded(value) for name, value in pairs}
    return Element(token["name"], attributes)


def _open(stack: list[Element], token: re.Match[str]) -> None:
    element = _element(token)
    stack[-1].children.append(element)
    if not token["inside"].endswith("/"):
        stack.append(element)


def _close(stack: list[Element], name: str) -> None:
    if len(stack) == 1 or stack.pop().name != name:
        raise blocks.NotRunError("cmark's XML closes what it did not open")


def _take(stack: list[Element], token: re.Match[str]) -> None:
    if token["characters"] is not None:
        stack[-1].literal += _decoded(token["characters"])
    elif token["closed"] is not None:
        _close(stack, token["closed"])
    elif token["name"] is not None:
        _open(stack, token)


def read(xml: str) -> Element:
    """Read the XML that cmark writes.

    Args:
        xml: The output of `cmark --to xml --sourcepos`.

    Returns:
        The `document` element.

    Raises:
        NotRunError: The text is not such XML.
    """
    stack = [Element("", {})]
    at = 0
    while token := _TOKEN.match(xml, at):
        _take(stack, token)
        at = token.end()
    if at != len(xml) or len(stack) != 1:
        raise blocks.NotRunError("cmark's XML cannot be read")
    roots = [element.name for element in stack[0].children]
    if roots != ["document"]:
        raise blocks.NotRunError("cmark's XML holds no single document")
    return stack[0].children[0]


def _place(element: Element, lines: Sequence[str]) -> blocks.Place:
    """Give where a block of cmark starts, in code points.

    Args:
        element: The block.
        lines: The lines of the source.

    Returns:
        The line and the column. A code block is placed after all the
        indentation that follows cmark's column.

    Raises:
        NotRunError: The block has no source position.
    """
    found = _SOURCEPOS.fullmatch(element.attributes.get("sourcepos", ""))
    if found is None:
        message = f"cmark gave no position for a {element.name}"
        raise blocks.NotRunError(message)
    line, byte_column = int(found[1]), int(found[2])
    text = blocks.rest(lines, (line, 1))
    before = text.encode(blocks.ENCODING)[: byte_column - 1]
    at = len(before.decode(blocks.ENCODING, "replace"))
    if element.name == blocks.CODE_BLOCK:
        at = _SPACE_RUN.match(text, at).end()
    return line, at + 1


def _is_autolink(element: Element, text: str) -> bool:
    if element.name != blocks.LINK or len(element.children) != 1:
        return False
    child = element.children[0]
    destination = element.attributes.get("destination", "")
    if destination not in (child.literal, f"mailto:{child.literal}"):
        return False
    return child.name == blocks.TEXT and f"<{child.literal}>" in text


def _leaf(element: Element) -> tuple[str, str]:
    if element.name == blocks.TEXT:
        return blocks.TEXT, element.literal
    if element.name in _BREAKS:
        return blocks.TEXT, "\n"
    kind = _LEAVES.get(element.name)
    if kind is None:
        message = f"cmark's XML holds an inline {element.name}"
        raise blocks.NotRunError(message)
    return kind, ""


def _opened(element: Element, text: str) -> list[Element | str]:
    """Give what stands for an element that holds others.

    Args:
        element: An emphasis, a link or an image.
        text: The source, which tells an autolink from a link.

    Returns:
        What to read in its place, in order: the elements inside it,
        and around those of a link or an image its opening and its
        closing. An autolink is its kind alone.
    """
    if _is_autolink(element, text):
        return [blocks.AUTOLINK]
    if element.name in _TRANSPARENT:
        return list(element.children)
    closing = blocks.CLOSED + element.name
    return [element.name, *element.children, closing]


def _items(block: Element, text: str) -> Iterator[tuple[str, str]]:
    waiting: list[Element | str] = list(reversed(block.children))
    while waiting:
        element = waiting.pop()
        if isinstance(element, str):
            yield element, ""
        elif element.name in _TRANSPARENT | blocks.HOLDERS:
            waiting += reversed(_opened(element, text))
        else:
            yield _leaf(element)


def _detail(element: Element, source: str) -> str:
    if element.name == blocks.HEADING:
        form = "atx" if _ATX.match(source) else "setext"
        return blocks.heading(element.attributes.get("level"), form)
    if element.name != blocks.LIST:
        return ""
    if element.attributes.get("type") == "ordered":
        return blocks.ordered(element.attributes.get("start"))
    return blocks.bullet(source[:1])


def _block(
    element: Element, depth: int, lines: Sequence[str], text: str
) -> blocks.Block:
    place = _place(element, lines)
    source = blocks.rest(lines, place)
    inlines: tuple[str, ...] = ()
    if element.name in blocks.WITH_INLINES:
        inlines = blocks.joined(_items(element, text))
    detail = _detail(element, source)
    return blocks.Block(
        depth, element.name, detail, *place, source[:1], inlines
    )


def project(xml: str, text: str) -> list[blocks.Block]:
    """Project the tree that cmark gave as XML.

    Args:
        xml: The output of `cmark --to xml --sourcepos`.
        text: The decoded text of the input that cmark read.

    Returns:
        The blocks of the tree, in document order.

    Raises:
        NotRunError: The XML is not what cmark writes.
    """
    lines = blocks.readable(text)
    found: list[blocks.Block] = []
    waiting = [(child, 0) for child in reversed(read(xml).children)]
    while waiting:
        element, depth = waiting.pop()
        found.append(_block(element, depth, lines, text))
        if element.name not in blocks.WITH_INLINES:
            inside = reversed(element.children)
            waiting += [(child, depth + 1) for child in inside]
    return found
