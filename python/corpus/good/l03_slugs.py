# python-kind: library
"""Turn a title into a short name that is safe in an address."""

__all__ = ["slugify"]

import re
import unicodedata

SEPARATOR = "-"
UNSAFE = re.compile(r"[^a-z0-9]+")


def slugify(title: str, *, limit: int = 60) -> str:
    """Make a slug from a title.

    Args:
        title: The title.
        limit: The most characters in the slug.

    Returns:
        Lower-case words that are joined by dashes, cut at the limit.
    """
    plain = unicodedata.normalize("NFKD", title)
    ascii_text = plain.encode("ascii", "ignore").decode("ascii")
    slug = UNSAFE.sub(SEPARATOR, ascii_text.lower()).strip(SEPARATOR)
    return slug[:limit].rstrip(SEPARATOR)
