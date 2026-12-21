# python-kind: library
"""The comment markers that the standard allows.

They are the two of a table of contents and the two of a generated
table of rules, which name a family in capital letters (Markdown
decisions 014 and 016). A marker is a whole line, written exactly.
"""

__all__ = ["is_marker", "is_rules_begin", "is_rules_end"]

TOC_MARKERS = ("<!-- toc -->", "<!-- tocstop -->")
RULES_BEGIN = "<!-- rules:begin "
RULES_END = "<!-- rules:end "
MARKER_CLOSE = " -->"
NAME_LETTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ-")


def _is_rules_marker(text: str, start: str) -> bool:
    name = text[len(start) : -len(MARKER_CLOSE)]
    shaped = text.startswith(start) and text.endswith(MARKER_CLOSE)
    return shaped and bool(name) and set(name) <= NAME_LETTERS


def is_rules_begin(text: str) -> bool:
    """Say whether a line begins a generated table of rules.

    Args:
        text: The line, as written.

    Returns:
        True when it is exactly `<!-- rules:begin NAME -->`.
    """
    return _is_rules_marker(text, RULES_BEGIN)


def is_rules_end(text: str) -> bool:
    """Say whether a line ends a generated table of rules.

    Args:
        text: The line, as written.

    Returns:
        True when it is exactly `<!-- rules:end NAME -->`.
    """
    return _is_rules_marker(text, RULES_END)


def is_marker(text: str) -> bool:
    """Say whether a line is one of the four markers.

    Args:
        text: The line, as written.

    Returns:
        True when it is a table-of-contents marker or a rules marker.
    """
    return text in TOC_MARKERS or is_rules_begin(text) or is_rules_end(text)
