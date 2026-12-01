# python-kind: library
"""Facts about literals.

Long exempt lines, raw strings and repeated strings.

These answer LAY-005 (a line with only a URL), RE-002 (a raw string) and
NUM-002 (a string that is written too often).
"""

__all__ = [
    "docstrings",
    "expression_names",
    "is_raw",
    "is_summary",
    "is_unbreakable",
    "prefix",
    "repeated",
    "string_literals",
]

import ast
import collections
import warnings

from pythoncheck import standard

PREFIX_LETTERS = frozenset("rRbBuUfFtT")
QUOTES = ("'", '"')
SCOPES = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def is_unbreakable(line: str) -> bool:
    """Say whether a line is only a URL.

    A line comment marker, and one trailing comma, are not content.

    Args:
        line: One line of source, without its line ending.

    Returns:
        True when the line cannot be broken without changing its
        meaning.
    """
    text = line.strip()
    if text.startswith("#"):
        text = text[1:].strip()
    if not text or any(character.isspace() for character in text):
        return False
    text = text[:-1] if text.endswith(",") else text
    return is_url(text) or is_one_string(text)


def is_url(text: str) -> bool:
    """Say whether the text starts with a scheme.

    Args:
        text: The text.

    Returns:
        True when the text starts with a scheme, `://` and something
        more.
    """
    scheme, separator, rest = text.partition("://")
    return bool(separator and rest) and scheme.isalpha()


def is_one_string(text: str) -> bool:
    """Say whether the text is one quoted string.

    Args:
        text: The text.

    Returns:
        True when the text is one quoted string, with an optional
        prefix.
    """
    quote = text.lstrip("".join(PREFIX_LETTERS))[:1]
    if quote not in QUOTES:
        return False
    body = text[text.index(quote):]
    return len(body) >= 2 and body.endswith(quote)


def expression_names(text: str) -> list[object]:
    """List the names in a string that is read as an expression.

    A string that is not an expression gives no names. Warnings are
    discarded and nothing is run.

    Args:
        text: The text.

    Returns:
        The names in a string that is read as an expression.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(text.strip(), mode="eval")
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return []
    return [
        node.id for node in ast.walk(tree) if isinstance(node, ast.Name)
    ]


def is_summary(line: str) -> bool:
    """Say whether a line is one sentence that ends in a full stop.

    A full stop that is followed by white space ends a sentence, so it
    may only be the last character. A full stop inside a number or a
    name, as in `1.2` and `os.path`, does not end one.

    Args:
        line: The first line of a docstring.

    Returns:
        True when the line has text, ends with a full stop and has no
        other sentence in it.
    """
    text = line.strip()
    if not text.endswith("."):
        return False
    return not any(
        char == "." and following.isspace()
        for char, following in zip(text, text[1:], strict=False)
    )


def prefix(literal: str) -> str:
    """Give the prefix letters of a string literal, in lower case.

    Args:
        literal: The source text of a string token, such as `rb"x"`.

    Returns:
        The letters before the first quote, `rb` for `rb"x"`.
    """
    letters = []
    for character in literal:
        if character not in PREFIX_LETTERS:
            break
        letters.append(character.lower())
    return "".join(letters)


def is_raw(literal: str) -> bool:
    """Say whether a string literal is a raw string (RE-002).

    Args:
        literal: The source text of a string token.

    Returns:
        True when its prefix has an `r`.
    """
    return "r" in prefix(literal)


def docstrings(module: ast.Module) -> tuple[object, ...]:
    """Find the docstrings of a module, its classes and functions.

    Args:
        module: The syntax tree of a file.

    Returns:
        The constant nodes, in tree order.
    """
    found = []
    for node in ast.walk(module):
        if isinstance(node, SCOPES) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and is_text(first.value):
                found.append(first.value)
    return tuple(found)


def is_text(node: ast.AST) -> bool:
    """Say whether a node is a constant string.

    Args:
        node: The syntax node.

    Returns:
        True when a node is a constant string.
    """
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def string_literals(module: ast.Module) -> tuple[object, ...]:
    """Find the string literals, but not docstrings or f-string parts.

    Args:
        module: The syntax tree of a file.

    Returns:
        The constant nodes, in source order.
    """
    skipped = {id(node) for node in docstrings(module)}
    for node in ast.walk(module):
        if isinstance(node, ast.JoinedStr):
            skipped.update(id(part) for part in ast.walk(node))
    found = [
        node
        for node in ast.walk(module)
        if is_text(node) and id(node) not in skipped
    ]
    found.sort(key=lambda node: (node.lineno, node.col_offset))
    return tuple(found)


def repeated(module: ast.Module) -> tuple[object, ...]:
    """Find the strings written more often than the limit (NUM-002).

    The empty string and docstrings are left out.

    Args:
        module: The syntax tree of a file.

    Returns:
        One tuple of the nodes for each repeated string, in the order of
        its first appearance.
    """
    found = [node for node in string_literals(module) if node.value]
    counts = collections.Counter(node.value for node in found)
    limit = standard.THRESHOLDS["repeated string"]
    return tuple(
        tuple(node for node in found if node.value == value)
        for value, count in counts.items()
        if count > limit
    )
