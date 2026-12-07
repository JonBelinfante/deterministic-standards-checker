# python-kind: library
"""Whether a name is sensitive and a value is a literal.

See design 4.4 and the definition "Sensitive name" of the standard. The
module judges nothing.
"""

__all__ = ["has_url_credentials", "is_literal", "is_secret_path",
           "is_sensitive"]

import re

from dockerfilecheck.standard import (
    FLAG_VALUES,
    LOCATION_ENDINGS,
    SECRETS_PATH,
    SENSITIVE_WORDS,
)

URL_CREDENTIALS = re.compile(r"://([^/\s:@'\"]+):([^/\s@'\"]+)@")


def is_sensitive(name: str) -> bool:
    """Say whether a name is sensitive.

    A whole `_` part is a sensitive word, and the last part is not a
    location or checksum word.

    Args:
        name: The name of a variable.

    Returns:
        Whether the name is sensitive.
    """
    parts = name.upper().split("_")
    if parts[-1] in LOCATION_ENDINGS:
        return False
    return any(part in SENSITIVE_WORDS for part in parts)


def is_secret_path(value: str) -> bool:
    """Say whether a value is under /run/secrets/.

    That is a reference to a secret, not the secret.

    Args:
        value: The value.

    Returns:
        Whether the value is a path under /run/secrets/.
    """
    return value.startswith(SECRETS_PATH)


def is_literal(value: str) -> bool:
    """Say whether a value could be a secret held in the file.

    A reference (`$...`), a secrets path and a flag are not.

    Args:
        value: The value.

    Returns:
        Whether the value could be a secret held in the file.
    """
    return not (
        value.startswith("$")
        or is_secret_path(value)
        or value.lower() in FLAG_VALUES
    )


def has_url_credentials(text: str) -> bool:
    """Say whether a text holds `://user:password@host`.

    A `$` reference is not a literal password.

    Args:
        text: The text.

    Returns:
        Whether the text holds a literal password in a URL.
    """
    return any(
        is_literal(match.group(2))
        for match in URL_CREDENTIALS.finditer(text)
    )
