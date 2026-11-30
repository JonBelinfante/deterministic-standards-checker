# python-kind: library
"""Facts about sensitive names (SEC-006).

A name is sensitive when one of its parts, split at underscores, is a
sensitive word in any letter case. Whole parts are matched, so `MONKEY` is
not sensitive and `CACHE_KEY` is. A name whose last part says where
something is, or what it hashes, is not sensitive: `KEY_FILE` names a path.
"""

from pythoncheck import standard

__all__ = ["is_sensitive", "parts"]


def parts(name: str) -> list:
    """Split a name at its underscores, in upper case, without empty parts.

    Args:
        name: A variable, attribute or keyword name.

    Returns:
        The parts, so `_api_Key` gives `["API", "KEY"]`.
    """
    return [part.upper() for part in name.split("_") if part]


def is_sensitive(name: str) -> bool:
    """Say whether a name holds something that must not be in the source.

    Args:
        name: A variable, attribute or keyword name.

    Returns:
        True when a part is a sensitive word and the last part is not a
        checksum or path ending.
    """
    found = parts(name)
    if not found or found[-1] in standard.CHECKSUM_ENDINGS:
        return False
    return any(part in standard.SENSITIVE_WORDS for part in found)
