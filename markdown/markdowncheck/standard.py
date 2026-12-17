# python-kind: library
"""The lists and numbers that the rule texts quote.

Each is written once, here. A test compares each with the approved rule
text that quotes it, so the two cannot drift apart.
"""

__all__ = [
    "BULLET_MARKER",
    "DELIMITER_ALIGNMENT",
    "DELIMITER_DASH",
    "DELIMITER_PADDING",
    "DELIMITER_SEPARATOR",
    "FENCE_CHARACTER",
    "HEADING_LEVELS",
    "URL_SCHEMES",
]

# The levels of a heading, lowest first (DIALECT-001).
HEADING_LEVELS = (1, 2, 3, 4, 5, 6)

# The character of the only fence a code block may have (DIALECT-002).
FENCE_CHARACTER = "`"

# The parts of a delimiter row (DIALECT-005): what separates its cells,
# what a cell is made of, what may stand at either end of a cell, and
# what may stand around it.
DELIMITER_SEPARATOR = "|"
DELIMITER_DASH = "-"
DELIMITER_ALIGNMENT = ":"
DELIMITER_PADDING = " \t"

# The marker of every bullet list (BODY-002).
BULLET_MARKER = "-"

# How a bare URL begins, in lower case; the rule matches them in any
# letter case (BODY-004).
URL_SCHEMES = ("http://", "https://")
