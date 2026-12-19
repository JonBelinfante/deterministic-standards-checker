# python-kind: library
"""Where the parser and cmark are known to differ, and why.

`PROJECTED` names the differences that hold for every input, which the
projection removes (`tools.oracle_blocks`). `KNOWN` holds those that
only some inputs can show, each with what the input must hold, and
`EXAMPLES` those found on one example of the specification (Markdown
decision 007).
"""

__all__ = ["EXAMPLES", "KNOWN", "PROJECTED", "KnownDifference", "excuse"]

from collections.abc import Callable
from dataclasses import dataclass
import itertools
import re

from markdowncheck.syntax import front_matter

# The differences between the two readings that hold for every file, and
# how the projection removes each of them.
PROJECTED = (
    (
        "link reference definitions are not blocks",
        "cmark takes them out of its tree, so the parser's definitions are"
        " left out of the projection.",
    ),
    (
        "a paragraph or setext heading after link reference definitions",
        "cmark starts it at the first definition of the paragraph, and the"
        " parser at its own first line. It is projected at the first"
        " definition.",
    ),
    (
        "where an indented code block starts",
        "cmark starts it after four columns of indentation, and the parser"
        " after all of it (C3). It is projected after all of it.",
    ),
    (
        "a tab that is read in part",
        "The parser keeps the tab in the content line (`Line.split_tab`)"
        " and cmark writes spaces for it. The content of code and HTML"
        " blocks is not projected.",
    ),
    (
        "U+0000",
        "cmark replaces it with U+FFFD, and the parser keeps it as written."
        " The source is read with U+FFFD for both.",
    ),
    (
        "columns of bytes",
        "cmark counts a column in bytes of UTF-8, and the parser in code"
        " points (C2). A column of cmark is projected in code points. cmark"
        " is given the decoded text, so it sees no byte order mark.",
    ),
    (
        "emphasis",
        "The parser does not read it (Markdown decision 001). The emphasis"
        " nodes of cmark are taken out, and text of nothing but `*` and `_`"
        " counts as no text.",
    ),
    (
        "text as written",
        "The parser keeps backslashes, entities and the spaces before a line"
        " ending, where cmark resolves them and has nodes for line breaks."
        " Only whether text stands between two other inlines is projected.",
    ),
    (
        "autolinks",
        "cmark has no node for an autolink. A link whose only text is its"
        " destination, and whose text stands between `<` and `>` in the"
        " source, is projected as an autolink.",
    ),
    (
        "destinations, titles and reference forms",
        "No rule reads them. Only the text of a link or an image is"
        " projected.",
    ),
)



@dataclass(frozen=True)
class KnownDifference:
    """A difference that some inputs are expected to show.

    Attributes:
        name: What the difference is called in a report.
        reason: Why the two readings differ.
        applies: Whether the text of an input can show the difference.
    """

    name: str
    reason: str
    applies: Callable[[str], bool]


_BRACKETED = re.compile(r"\[((?:\\.|[^\[\]\\])++)\]", re.ASCII | re.DOTALL)
_DEFINED = re.compile(r"\[((?:\\.|[^\[\]\\])++)\]:", re.ASCII | re.DOTALL)
_SPACES = re.compile(r"[ \t\n]++", re.ASCII)
_FOLD = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"
)
_BLANK_LABEL = re.compile(r"\]\[[ \t\n]++\]", re.ASCII)
_DEEP_PARENTHESES = re.compile(r"(?:\([^()\s]*+){32}", re.ASCII)
_SELF_CLOSED = re.compile(
    r"""
    ^ [ \t>0-9.)*+-]*+                # container markers, if any
    <(?:pre|script|style|textarea)/>  # the tag
    [ \t]*+ $                         # alone on its line
    """,
    re.ASCII | re.MULTILINE | re.IGNORECASE | re.VERBOSE,
)


def _keys(pattern: re.Pattern[str], text: str) -> set[str]:
    found = (_SPACES.sub(" ", label) for label in pattern.findall(text))
    return {label.strip(" ").translate(_FOLD) for label in found}


def _match_in_cmark_only(labels: tuple[str, str]) -> bool:
    used, defined = labels
    return used != defined and used.casefold() == defined.casefold()


def _labels_differ(text: str) -> bool:
    """Tell whether two labels of a text match in cmark only.

    Args:
        text: The decoded text of an input.

    Returns:
        True when a label and the label of a definition are the same
        after Unicode case folding and not after the folding of A to Z.
    """
    pairs = itertools.product(_keys(_BRACKETED, text), _keys(_DEFINED, text))
    return any(map(_match_in_cmark_only, pairs))


# Each entry is expected from reading the parser and the specification.
# None has been seen against cmark yet: task V-1 removes an entry that
# cmark does not show.
KNOWN = (
    KnownDifference(
        "front matter",
        "CommonMark has no front matter: it reads the opening `---` as a"
        " thematic break. The parser reads the lines of front matter as"
        " blank lines (Markdown decision 015). A file is compared with"
        " those lines blank on both sides, so only an example of the"
        " specification can show this.",
        lambda text: front_matter.mask(text) != text,
    ),
    KnownDifference(
        "a lone CR",
        "CommonMark ends a line at a CR. The parser keeps a CR that is not"
        " before an LF as a character of its line, so that lines are those"
        " that positions are counted in (C1, Markdown decision 008).",
        lambda text: "\r" in text,
    ),
    KnownDifference(
        "a label with non-ASCII letters",
        "CommonMark matches labels after Unicode case folding, and the"
        " parser folds A to Z only (Markdown decision 009).",
        _labels_differ,
    ),
    KnownDifference(
        "a label of white space after link text",
        "`[ ]` is no link label in the specification, so `[text][ ]` is a"
        " shortcut link and then text. cmark trims the label first and"
        " reads it as `[]`, which it takes into the link.",
        lambda text: _BLANK_LABEL.search(text) is not None,
    ),
    KnownDifference(
        "parentheses at the nesting limit",
        "The specification lets an implementation limit how deep"
        " parentheses nest in a link destination. The parser's limit is 32,"
        " and cmark's may be counted differently there.",
        lambda text: _DEEP_PARENTHESES.search(text) is not None,
    ),
    KnownDifference(
        "a self-closing tag of a literal element",
        "Condition 7 of the specification excludes an open tag named pre,"
        " script, style or textarea, and condition 1 does not take `<pre/>`,"
        " so the line starts a paragraph. cmark does not exclude the names"
        " and starts an HTML block.",
        lambda text: _SELF_CLOSED.search(text) is not None,
    ),
)

# Differences found on one example of the specification that no entry of
# `KNOWN` describes: the number of the example, and the reason.
EXAMPLES: dict[int, str] = {}


def excuse(text: str, example: int | None) -> str | None:
    """Name the known difference that an input may show.

    Args:
        text: The decoded text of the input.
        example: Its number in the specification, or None for a file.

    Returns:
        The reason recorded for the example, or the name of the first
        entry of `KNOWN` that applies to the input, or None.
    """
    if example in EXAMPLES:
        return EXAMPLES[example]
    applying = (known.name for known in KNOWN if known.applies(text))
    return next(applying, None)
