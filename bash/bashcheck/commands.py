# python-kind: library
"""Facts about commands that several rules need: which command a simple
command really runs.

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


from bashcheck.outline import Node, Outline, Word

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
SHELLS = {"sh", "bash", "dash", "zsh", "ksh", "ash"}


def _plain_text(part) -> str | None:
    """The text of one part that is plain (literal text or quoted literal text), or None if it has an expansion."""
    if part.kind == "lit":
        return part.text
    if part.kind == "sq":
        return part.text[1:-1]
    if part.kind == "ansic":
        return part.text[2:-1]
    if part.kind == "dq" and all(piece.kind == "lit" for piece in part.inner):
        return "".join(piece.text for piece in part.inner)
    return None


def literal(word: Word) -> str | None:
    """The text of a word made only of literal text and quotes around
    literal text, such as `read` or `'read'`; None if the word contains
    an expansion."""
    out = []
    for part in word.parts:
        text = _plain_text(part)
        if text is None:
            return None
        out.append(text)
    return "".join(out)


def first_word(node: Node) -> str | None:
    """The command word of a simple command, if it is a plain word."""
    if (
        node.kind != "simple"
        or not node.words_
        or not node.words_[0].is_plain()
    ):
        return None
    return node.words_[0].text


def is_declaration(node: Node) -> bool:
    return first_word(node) in DECLARATIONS


def is_let(node: Node) -> bool:
    return first_word(node) == "let"


def calls(tree: Outline) -> list[Node]:
    """Every simple command in the file, in source order, apart from declarations and `let`."""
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
    """The command a simple command runs, when it is spelled out as plain text; else an empty string."""
    return (literal(node.words_[0]) or "") if node.words_ else ""


def _unwrapped(node: Node) -> list[Word]:
    """The words of a simple command once any wrappers (`sudo`, `env`, ...) and their options are taken off."""
    words = list(node.words_)
    while words:
        wrapper = literal(words[0])
        if wrapper is None or wrapper not in WRAPPERS:
            break
        words = _skip_options(words[1:], wrapper)
    return words


def _skip_options(words: list[Word], wrapper: str) -> list[Word]:
    """The words after the options of a wrapper: `-u` and `-g` of `sudo` and `doas` take a value, and `env` takes `NAME=value`."""
    while words:
        option = literal(words[0])
        if option is None or not _is_wrapper_option(option, wrapper):
            break
        words = words[1:]
        if wrapper in ("sudo", "doas") and option in ("-u", "-g") and words:
            words = words[1:]  # the option's value
    return words


def _is_wrapper_option(option: str, wrapper: str) -> bool:
    return option.startswith("-") or (wrapper == "env" and "=" in option)


def effective_command(node: Node) -> tuple[str, list[Word]]:
    """The command a simple command really runs and its arguments, looking through wrappers like `sudo` and `env`."""
    words = _unwrapped(node)
    if not words:
        return "", []
    return literal(words[0]) or "", words[1:]


def command_word(node: Node) -> Word | None:
    """The word in command position once wrappers are taken off, spelled out or not."""
    words = _unwrapped(node)
    return words[0] if words else None


def has_short_option(word: Word, letter: str) -> bool:
    """True if the word is a bundle of short options containing the letter: `-r`, or `-rp` for r."""
    text = literal(word)
    return (
        text is not None
        and len(text) >= 2
        and text[0] == "-"
        and text[1] != "-"
        and letter in text[1:]
    )


def command_chain(node: Node) -> list[str]:
    """The literal words from the start of a simple command through its wrappers to the command it runs:
    `sudo env A=1 make` gives ['sudo', 'env', 'make']."""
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
    """`command -v tool` asks whether a tool exists; it does not run it."""
    words = node.words_
    return (
        bool(words)
        and literal(words[0]) == "command"
        and len(words) > 1
        and literal(words[1]) in ("-v", "-V")
    )
