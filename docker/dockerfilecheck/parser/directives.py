"""Parser directives (decision 005; design 4.8): `syntax`, `escape` and `check`, read only from the top of the file.

`check` is read and never honoured: nothing inside a file switches a rule off (PRD F5).
"""
from typing import List, Tuple

from .errors import ParseError
from .tree import Directive

KNOWN = ("syntax", "escape", "check")


def _directive(line: str, number: int):
    """A Directive if the line is `# name=value` with a known name, else None."""
    body = line.strip(" \t")
    if not body.startswith("#") or "=" not in body:
        return None
    name, _, value = body[1:].partition("=")
    name = name.strip(" \t").lower()
    if name not in KNOWN:
        return None
    return Directive(name, value.strip(" \t"), number)


def read_directives(lines: List[str]) -> Tuple[Tuple[Directive, ...], str, int]:
    """(directives, escape character, number of physical lines they take). Stops at the first line that is not a directive."""
    found: List[Directive] = []
    seen = set()
    for number, line in enumerate(lines, start=1):
        directive = _directive(line, number)
        if directive is None or directive.name in seen:
            break
        seen.add(directive.name)
        found.append(directive)
    escape = "\\"
    for directive in found:
        if directive.name == "escape":
            if directive.value not in ("\\", "`"):
                raise ParseError("the escape directive must be a backslash or a backtick", directive.line, 1)
            escape = directive.value
    return tuple(found), escape, len(found)
