# python-kind: library
"""Facts about commands: which command a simple command really runs.

A simple command is a command word and its arguments. A command may be
wrapped (`sudo rm`, `env A=1 make`), and the rules that care about what
runs look through the wrapper. A declaration (`local x`, `readonly Y=1`)
and `let` are not simple commands for this purpose: the parser treats
them as commands of their own.
"""
from __future__ import annotations

__all__ = [
    "DECLARATIONS",
    "SHELLS",
    "WRAPPERS",
    "calls",
    "command_chain",
    "command_name",
    "command_word",
    "effective_command",
    "first_word",
    "has_short_option",
    "is_declaration",
    "is_let",
    "is_lookup",
    "literal",
]


from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word

DECLARATIONS = {"declare", "typeset", "local", "readonly", "export"}
WRAPPERS = {
    "sudo",
    "doas",
    "env",
    "command",
    "exec",
    "builtin",
    "nohup",
    "nice",
    "time",
}
_DASH = "-"
SHELLS = {"sh", "bash", "dash", "zsh", "ksh", "ash"}


def _plain_text(part) -> str | None:
    """Give the text of one part that is plain.

    Plain is literal text or quoted literal text.

    Args:
        part: The part of a word.

    Returns:
        The text, or None if the part has an expansion.
    """
    text = None
    if part.kind == "lit":
        text = part.text
    elif part.kind == "sq":
        text = part.text[1:-1]
    elif part.kind == "ansic":
        text = part.text[2:-1]
    elif part.kind == "dq" and all(
        piece.kind == "lit" for piece in part.inner
    ):
        text = "".join(piece.text for piece in part.inner)
    return text


def literal(word: Word) -> str | None:
    """Give the text of a word made only of literal and quoted text.

    Such a word is `read` or `'read'`.

    Args:
        word: The word to look at.

    Returns:
        The text, or None if the word contains an expansion.
    """
    out = []
    for part in word.parts:
        text = _plain_text(part)
        if text is None:
            return None
        out.append(text)
    return "".join(out)


def first_word(node: Node) -> str | None:
    """Give the command word of a simple command.

    Args:
        node: The node to look at.

    Returns:
        The word, or None if there is none or it is not plain.
    """
    if (
        node.kind != "simple"
        or not node.words_
        or not node.words_[0].is_plain()
    ):
        return None
    return node.words_[0].text


def is_declaration(node: Node) -> bool:
    """Say whether a command is a declaration.

    Args:
        node: The node to look at.

    Returns:
        True if its command word declares variables.
    """
    return first_word(node) in DECLARATIONS


def is_let(node: Node) -> bool:
    """Say whether a command is `let`.

    Args:
        node: The node to look at.

    Returns:
        True if its command word is `let`.
    """
    return first_word(node) == "let"


def calls(tree: Outline) -> list[Node]:
    """Find every simple command in a file.

    Args:
        tree: The outline of the file.

    Returns:
        The commands in source order, apart from declarations and `let`.
    """
    return tree.memo(
        "calls",
        lambda: [
            node
            for node in tree.walk()
            if node.kind == "simple"
            and not is_declaration(node)
            and not is_let(node)
        ],
    )


def command_name(node: Node) -> str:
    """Name the command that a simple command runs.

    Args:
        node: The node to look at.

    Returns:
        The name when it is spelled out as plain text, else an empty
        string.
    """
    return (literal(node.words_[0]) or "") if node.words_ else ""


def _unwrapped(node: Node) -> list[Word]:
    """Take the wrappers off a simple command.

    Wrappers are such commands as `sudo` and `env`; their options go
    too.

    Args:
        node: The node to look at.

    Returns:
        The words that remain.
    """
    words = list(node.words_)
    while words:
        wrapper = literal(words[0])
        if wrapper is None or wrapper not in WRAPPERS:
            break
        words = _skip_options(words[1:], wrapper)
    return words


def _skip_options(words: list[Word], wrapper: str) -> list[Word]:
    """Take off the options of a wrapper.

    `-u` and `-g` of `sudo` and `doas` take a value, and `env` takes
    `NAME=value`.

    Args:
        words: The words after the wrapper.
        wrapper: The name of the wrapper.

    Returns:
        The words after the options.
    """
    while words:
        option = literal(words[0])
        if option is None or not _is_wrapper_option(option, wrapper):
            break
        words = words[1:]
        if wrapper in ("sudo", "doas") and option in ("-u", "-g") and words:
            words = words[1:]  # the option's value
    return words


def _is_wrapper_option(option: str, wrapper: str) -> bool:
    """Say whether a word is an option of a wrapper.

    Args:
        option: The text of the option.
        wrapper: The name of the wrapper.

    Returns:
        True if it is.
    """
    return option.startswith(_DASH) or (wrapper == "env" and "=" in option)


def effective_command(node: Node) -> tuple[str, list[Word]]:
    """Find the command that a simple command really runs.

    It looks through wrappers like `sudo` and `env`.

    Args:
        node: The node to look at.

    Returns:
        The name of the command and its arguments.
    """
    words = _unwrapped(node)
    if not words:
        return "", []
    return literal(words[0]) or "", words[1:]


def command_word(node: Node) -> Word | None:
    """Find the word in command position once wrappers are taken off.

    Args:
        node: The node to look at.

    Returns:
        The word, spelled out or not, or None if there is none.
    """
    words = _unwrapped(node)
    return words[0] if words else None


def has_short_option(word: Word, letter: str) -> bool:
    """Say whether a word is a bundle of short options with a letter.

    For r it matches `-r` and `-rp`.

    Args:
        word: The word to look at.
        letter: The option letter.

    Returns:
        True if it is.
    """
    text = literal(word)
    return (
        text is not None
        and len(text) >= 2
        and text[0] == _DASH
        and text[1] != _DASH
        and letter in text[1:]
    )


def command_chain(node: Node) -> list[str]:
    """Give the literal words through the wrappers to the command.

    `sudo env A=1 make` gives ['sudo', 'env', 'make'].

    Args:
        node: The node to look at.

    Returns:
        The words from the start of the simple command.
    """
    chain: list[str] = []
    words = list(node.words_)
    while words:
        text = literal(words[0])
        if text is None:
            break
        chain.append(text)
        if text not in WRAPPERS:
            break
        words = _skip_options(words[1:], text)
    return chain


def is_lookup(node: Node) -> bool:
    """Say whether a command only asks whether a tool exists.

    `command -v tool` does not run the tool.

    Args:
        node: The node to look at.

    Returns:
        True for such a lookup.
    """
    words = node.words_
    return (
        bool(words)
        and literal(words[0]) == "command"
        and len(words) > 1
        and literal(words[1]) in ("-v", "-V")
    )
