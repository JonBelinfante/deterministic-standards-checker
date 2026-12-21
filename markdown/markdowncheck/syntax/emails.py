# python-kind: library
"""Email addresses in text.

An address is a name, an `@` and a domain. The name is letters, digits
and `.`, `_`, `+` and `-`. The domain is two or more labels of letters,
digits and `-` joined by dots, and its last label is two or more
letters. Only ASCII letters and digits count, so the answer does not
depend on the Unicode tables of the interpreter. This is the shape of an
address that a renderer may or may not turn into a link; nothing here
asks whether the address exists.
"""

__all__ = ["find"]

AT = "@"
DOT = "."
HYPHEN = "-"
WHITESPACE = " \t"
SCHEME_END = "://"
MIN_LABELS = 2
MIN_LAST_LABEL = 2

LETTERS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITS = frozenset("0123456789")
ALPHANUMERIC = LETTERS | DIGITS
NAME = ALPHANUMERIC | frozenset("._+-")
DOMAIN = ALPHANUMERIC | frozenset(".-")


def _name_start(text: str, at: int) -> int:
    """Find where the name before an `@` starts.

    Args:
        text: One line of text.
        at: The index of the `@`.

    Returns:
        The index of the first character of the name, which is a letter
        or a digit, or `at` when there is no name.
    """
    start = at
    while start > 0 and text[start - 1] in NAME:
        start -= 1
    while start < at and text[start] not in ALPHANUMERIC:
        start += 1
    return start


def _is_domain(domain: str) -> bool:
    labels = domain.split(DOT)
    last = labels[-1]
    return (
        len(labels) >= MIN_LABELS
        and all(label and HYPHEN not in (label[0], label[-1])
                for label in labels)
        and len(last) >= MIN_LAST_LABEL
        and all(character in LETTERS for character in last)
    )


def _domain_after(text: str, at: int) -> str:
    end = at + 1
    while end < len(text) and text[end] in DOMAIN:
        end += 1
    return text[at + 1:end].rstrip(DOT + HYPHEN)


def _word_start(text: str, start: int) -> int:
    while start > 0 and text[start - 1] not in WHITESPACE:
        start -= 1
    return start


def find(text: str) -> list[int]:
    """Find the bare email addresses in a line of text.

    An address inside a word that holds `://` is part of a URL, which
    BODY-004 judges as a URL, so it is not found here.

    Args:
        text: One line of text, as written.

    Returns:
        The index of the first character of each address, in order.
    """
    found: list[int] = []
    at = text.find(AT)
    while at >= 0:
        start = _name_start(text, at)
        word = text[_word_start(text, start):start]
        if (
            start < at
            and _is_domain(_domain_after(text, at))
            and SCHEME_END not in word
        ):
            found.append(start)
        at = text.find(AT, at + 1)
    return found
