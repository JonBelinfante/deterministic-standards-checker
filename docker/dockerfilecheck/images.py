# python-kind: library
"""What a FROM reference names, and whether it is pinned.

See design 4.4 and the definition "Pinned base image" of the standard.
"""

from __future__ import annotations

__all__ = ["Reference", "is_pinned", "parse", "resolve", "variables"]

from dataclasses import dataclass
import re

VARIABLE = re.compile(
    r"""
    \$ (?:
        \{ (?P<braced>[A-Za-z_][A-Za-z0-9_]*)   # the name in braces
        (?: :? - (?P<fallback>[^}]*) )? \}      # an optional fallback
      | (?P<bare>[A-Za-z_][A-Za-z0-9_]*)        # the name without braces
    )
    """,
    re.VERBOSE,
)
VERSION = re.compile(r"\d+\.\d+|\d{8}")
LOCALHOST = "localhost"
SLASH = "/"
COLON = ":"


def variable_name(match: re.Match[str]) -> str:
    """Give the name of a variable found.

    Args:
        match: The variable found.

    Returns:
        The name, with or without braces.
    """
    return match.group("braced") or match.group("bare")


@dataclass(frozen=True)
class Reference:
    """A reference to an image.

    Attributes:
        text: The reference as written.
        registry: The registry, or None.
        name: The name of the image.
        tag: The tag, or None.
        digest: The digest, or None.
    """

    text: str
    registry: str | None
    name: str
    tag: str | None
    digest: str | None


class Expansion:
    """The state of one call of `resolve`.

    Attributes:
        defaults: The defaults of the global ARGs.
        complete: Whether nothing has been left unresolved so far.
    """

    def __init__(self, defaults: dict[str, str | None]) -> None:
        """Start with nothing left unresolved.

        Args:
            defaults: The defaults of the global ARGs.
        """
        self.defaults = defaults
        self.complete = True

    def replace(self, match: re.Match[str]) -> str:
        """Give the text that replaces one variable.

        Args:
            match: The variable found.

        Returns:
            The default, else the fallback, else the text as written.
        """
        name = variable_name(match)
        fallback = match.group("fallback")
        value = self.defaults.get(name)
        if value is not None:
            return value
        if fallback is not None:
            return fallback
        self.complete = False
        return match.group(0)


def resolve(
    text: str, defaults: dict[str, str | None]
) -> tuple[str, bool]:
    """Expand `$NAME`, `${NAME}` and `${NAME:-default}`.

    The defaults of the global ARGs are used. A name that has no default
    is left as written.

    Args:
        text: The reference.
        defaults: The defaults of the global ARGs.

    Returns:
        The text, and True when nothing was left unresolved.
    """
    expansion = Expansion(defaults)
    expanded = VARIABLE.sub(expansion.replace, text)
    return expanded, expansion.complete


def variables(text: str) -> list[tuple[str, bool]]:
    """Find the variables a reference uses.

    Args:
        text: The reference.

    Returns:
        Each as the name and whether it has a `:-` or `-` fallback, in
        the order written.
    """
    return [
        (variable_name(match), match.group("fallback") is not None)
        for match in VARIABLE.finditer(text)
    ]


def parse(text: str) -> Reference:
    """Split a reference into its parts.

    Args:
        text: The reference.

    Returns:
        The reference.
    """
    rest, _, digest = text.partition("@")
    first, slash, remainder = rest.partition(SLASH)
    registry = None
    if slash and ("." in first or COLON in first or first == LOCALHOST):
        registry, rest = first, remainder
    if COLON in rest.rsplit(SLASH, 1)[-1]:
        name, _, tag = rest.rpartition(COLON)
        return Reference(text, registry, name, tag, digest or None)
    return Reference(text, registry, rest, None, digest or None)


def is_pinned(reference: Reference) -> bool:
    """Say whether a reference is pinned.

    A digest pins it, and so does a tag with a version of at least
    major.minor or a date stamp. `latest`, no tag and channel tags do
    not.

    Args:
        reference: The reference.

    Returns:
        Whether the reference is pinned.
    """
    if reference.digest:
        return True
    return (
        reference.tag is not None
        and VERSION.search(reference.tag) is not None
    )
