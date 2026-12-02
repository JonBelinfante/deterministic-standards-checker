# python-kind: library
"""Parser directives: `syntax`, `escape` and `check`.

See decision 005 and design 4.8. They are read only from the top of the
file. `check` is read and never honoured: nothing inside a file switches
a rule off (PRD F5).
"""

from __future__ import annotations

__all__ = ["KNOWN", "read_directives"]

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.tree import Directive

KNOWN = ("syntax", "escape", "check")
ESCAPE = "escape"
BACKSLASH = "\\"
BACKTICK = "`"
BLANKS = " \t"


def directive_of(line: str, number: int) -> Directive | None:
    """Read a line as a directive.

    Args:
        line: The line.
        number: The line number.

    Returns:
        A directive if the line is `# name=value` with a known name,
        else None.
    """
    body = line.strip(BLANKS)
    if not body.startswith("#") or "=" not in body:
        return None
    name, _, value = body[1:].partition("=")
    name = name.strip(BLANKS).lower()
    if name not in KNOWN:
        return None
    return Directive(name, value.strip(BLANKS), number)


def escape_of(found: list[Directive]) -> str:
    """Find the escape character the directives choose.

    Args:
        found: The directives.

    Returns:
        The escape character: a backslash unless an `escape` directive
        says a backtick.

    Raises:
        ParseError: An `escape` directive is neither a backslash nor a
            backtick.
    """
    escape = BACKSLASH
    for directive in found:
        if directive.name == ESCAPE:
            if directive.value not in (BACKSLASH, BACKTICK):
                raise ParseError(
                    "the escape directive must be a backslash or a "
                    "backtick",
                    directive.line,
                    1,
                )
            escape = directive.value
    return escape


def read_directives(
    lines: list[str],
) -> tuple[tuple[Directive, ...], str, int]:
    """Read the directives at the top of the file.

    It stops at the first line that is not a directive.

    Args:
        lines: The lines of the file.

    Returns:
        The directives, the escape character, and the number of
        physical lines they take.
    """
    found: list[Directive] = []
    seen = set()
    for number, line in enumerate(lines, start=1):
        directive = directive_of(line, number)
        if directive is None or directive.name in seen:
            break
        seen.add(directive.name)
        found.append(directive)
    return tuple(found), escape_of(found), len(found)
