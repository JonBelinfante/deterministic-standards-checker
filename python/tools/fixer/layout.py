# python-kind: library
"""Add the kind line, make imports absolute, format and reflow."""

__all__ = ["fix_text", "reflow_comments", "reflow_docstrings"]

import ast
import re
import textwrap
import tokenize

from tools.fixer import common

WIDTH = 72
# Comments that must keep their line.
SPECIAL = re.compile(r"""
    ^\#\s*(!|python-kind|type:|-\*-|Requires:|Depends:)
""", re.VERBOSE)
RELATIVE = re.compile(r"from\s+\.+")
SPACE = " "
LIST_ITEM = re.compile(r"\s*([-*]|\d+[.)]|>>>)\s")
KEPT_STARTS = ("#  ", "# - ", "# * ")
QUOTES = '"""'
KIND = "# python-kind:"


def _add_kind(path: str, text: str) -> str:
    # Declare a test or library profile where there is none.
    lines = text.split(common.NEWLINE)
    at = 1 if lines[0].startswith("#!") else 0
    if len(lines) > at and lines[at].startswith(KIND):
        return text
    kind = "test" if "/tests/" in f"/{path}" else "library"
    lines.insert(at, f"{KIND} {kind}")
    return common.NEWLINE.join(lines)


def _absolute_imports(path: str, text: str) -> str:
    # Rewrite each relative import where it stands.
    lines = text.encode().split(b"\n")
    found = [node for node in ast.walk(ast.parse(text))
             if isinstance(node, ast.ImportFrom) and node.level]
    for node in sorted(found, key=lambda item: -item.lineno):
        first = lines[node.lineno - 1]
        head = first[node.col_offset:].decode()
        dots = RELATIVE.match(head)
        rest = head[dots.end():].removeprefix(node.module or "")
        name = common.absolute_module(path, node.level, node.module)
        lines[node.lineno - 1] = (first[: node.col_offset]
                                  + f"from {name}{rest}".encode())
    return b"\n".join(lines).decode()


def _wrap(words: str, indent: str, lead: str) -> list[str]:
    # Wrap words to the comment width, each line with the same start.
    return textwrap.wrap(
        words, width=WIDTH, initial_indent=indent + lead,
        subsequent_indent=indent + lead, break_long_words=False,
        break_on_hyphens=False)


def _usable(lines: list[str], own: set[int], index: int, indent: int) -> bool:
    # Say whether a line is a plain comment line of this indent.
    if index not in own:
        return False
    stripped = lines[index].lstrip()
    if len(lines[index]) - len(stripped) != indent:
        return False
    plain = stripped.startswith("# ") and not SPECIAL.match(stripped)
    return plain and not stripped.startswith(KEPT_STARTS)


def _block(lines: list[str], own: set[int], index: int,
           indent: int) -> tuple[int, int]:
    # Find the first and last line of the comment around a line.
    first, last = index, index
    while _usable(lines, own, first - 1, indent):
        first -= 1
    while _usable(lines, own, last + 1, indent):
        last += 1
    return first, last


def _reflow_at(lines: list[str], own: set[int], index: int,
               done: int) -> int:
    # Reflow the block around a long line; say where it now starts.
    indent = len(lines[index]) - len(lines[index].lstrip())
    long = len(lines[index]) > WIDTH
    if not long or not _usable(lines, own, index, indent):
        return done
    first, last = _block(lines, own, index, indent)
    words = SPACE.join(line.lstrip()[2:].strip()
                       for line in lines[first: last + 1])
    lines[first: last + 1] = _wrap(words, SPACE * indent, "# ")
    return first


def reflow_comments(text: str) -> str:
    """Reflow the comment blocks that hold a line over 72 characters.

    Lists, special comments and inline comments are left alone.

    Args:
        text: The source.

    Returns:
        The new source.
    """
    lines = text.split(common.NEWLINE)
    own = {token.start[0] - 1 for token in common.tokens(text)
           if token.type == tokenize.COMMENT
           and not token.line[: token.start[1]].strip()}
    done = len(lines)
    for index in sorted(own, reverse=True):
        if index < done:
            done = _reflow_at(lines, own, index, done)
    return common.NEWLINE.join(lines)


def _flowable(block: list[str]) -> str | None:
    # Give the indent of a plain paragraph that is too wide.
    if not any(len(line) > WIDTH for line in block):
        return None
    indent = block[0][: len(block[0]) - len(block[0].lstrip())]
    for line in block:
        if not line.startswith(indent) or line[len(indent):][:1].isspace():
            return None
        if LIST_ITEM.match(line):
            return None
    return indent


def _flush(block: list[str]) -> list[str]:
    # Reflow a paragraph if it is plain, else keep it.
    indent = _flowable(block)
    if indent is None:
        return block
    return _wrap(SPACE.join(line.strip() for line in block), indent, "")


def _paragraphs(body: list[str]) -> list[str]:
    # Reflow only plain paragraphs: one indent, no lists or sections.
    out: list[str] = []
    block: list[str] = []
    for line in body:
        if not line.strip() or line.rstrip().endswith(":"):
            out.extend(_flush(block))
            out.append(line)
            block = []
        else:
            block.append(line)
    out.extend(_flush(block))
    return out


def _docstring_lines(part: list[str], indent: str) -> list[str]:
    # Reflow one docstring, given as its source lines.
    summary = part[0].lstrip()[len(QUOTES):]
    rest, end = part[1:-1], [part[-1]]
    if part[-1].strip() != QUOTES:
        rest, end = part[1:], []
    if not summary:
        return [part[0], *_paragraphs(rest), *end]
    flowed = _paragraphs([indent + summary, *rest])
    flowed[0] = indent + QUOTES + flowed[0].lstrip()
    return [*flowed, *end]


def reflow_docstrings(text: str) -> str:
    """Reflow the docstrings that hold a line over 72 characters.

    Args:
        text: The source.

    Returns:
        The new source.
    """
    lines = text.split(common.NEWLINE)
    nodes = common.docstring_nodes(ast.parse(text))
    for node in sorted(nodes, key=lambda item: -item.lineno):
        part = lines[node.lineno - 1: node.end_lineno]
        if len(part) < 2 or all(len(line) <= WIDTH for line in part):
            continue
        if not part[0].lstrip().startswith(QUOTES):
            continue
        indent = SPACE * node.col_offset
        lines[node.lineno - 1: node.end_lineno] = _docstring_lines(
            part, indent)
    return common.NEWLINE.join(lines)


def fix_text(path: str, old: str) -> str | None:
    """Apply every mechanical fix to a source.

    Args:
        path: The file, for its profile and package.
        old: Its text.

    Returns:
        The new text, or None when the meaning or the comment words
        would differ.
    """
    new = _absolute_imports(path, _add_kind(path, old))
    new = reflow_docstrings(reflow_comments(common.run_black(new)))
    same = common.shape(path, old) == common.shape(path, new)
    if not same or common.comment_words(old) != common.comment_words(new):
        return None
    return new
