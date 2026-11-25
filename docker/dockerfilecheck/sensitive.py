"""Is a name sensitive, and is a value a literal? (design 4.4; standard, definitions "Sensitive name"). Judges nothing."""
import re

from .standard import FLAG_VALUES, LOCATION_ENDINGS, SECRETS_PATH, SENSITIVE_WORDS


def is_sensitive(name: str) -> bool:
    """A whole `_` part is a sensitive word, and the last part is not a location or checksum word."""
    parts = name.upper().split("_")
    if parts[-1] in LOCATION_ENDINGS:
        return False
    return any(part in SENSITIVE_WORDS for part in parts)


def is_secret_path(value: str) -> bool:
    """A path under /run/secrets/: a reference to a secret, not the secret."""
    return value.startswith(SECRETS_PATH)


def is_literal(value: str) -> bool:
    """A value that could be a secret held in the file: not a reference (`$...`), not a secrets path, not a flag."""
    return not (value.startswith("$") or is_secret_path(value) or value.lower() in FLAG_VALUES)


_URL_CREDENTIALS = re.compile(r"://([^/\s:@'\"]+):([^/\s@'\"]+)@")


def has_url_credentials(text: str) -> bool:
    """The text holds `://user:password@host` with a literal password (a `$` reference is not one)."""
    return any(is_literal(match.group(2)) for match in _URL_CREDENTIALS.finditer(text))
