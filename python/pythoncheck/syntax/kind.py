# python-kind: library
"""Read the profile a file declares for itself (STRUCT-009; PRD F7)."""

__all__ = ["PREFIX", "PROFILES", "read"]

PROFILES = ("script", "library", "test")
PREFIX = "# python-kind: "


def read(text: str) -> str | None:
    """Read the declaration on line 1, or on line 2 after a shebang.

    The declaration is the exact text `# python-kind: ` and a profile.
    The checker never infers a profile, so a file with no valid
    declaration has none.

    Args:
        text: The text of the file.

    Returns:
        The profile, or None when there is no valid declaration.
    """
    lines = text.split("\n", 2)
    first = 1 if lines[0].startswith("#!") else 0
    if first >= len(lines):
        return None
    line = lines[first]
    if not line.startswith(PREFIX):
        return None
    profile = line[len(PREFIX):]
    return profile if profile in PROFILES else None
