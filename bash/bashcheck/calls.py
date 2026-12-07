# python-kind: library
"""Which function calls which, and which functions the traps run.

The text of a `trap` is parsed as a script (never run) to find the
commands it calls.
"""
from __future__ import annotations

__all__ = ["call_graph", "trap_actions", "trap_handlers"]


from bashcheck.commands import calls, command_name, effective_command, literal
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.parser import parse
from bashcheck.outline.pieces import ParseError, Word


def trap_actions(tree: Outline) -> list[tuple[Node, list[str]]]:
    """Find each trap that sets an action.

    Args:
        tree: The outline of the file.

    Returns:
        (the `trap` command, the names of the commands its action calls)
        for each such trap.
    """
    found = []
    for node in calls(tree):
        name, args = effective_command(node)
        if name != "trap":
            continue
        names = _action_names(args)
        if names is not None:
            found.append((node, names))
    return found


def _action_names(args: list[Word]):
    """Name the commands that the action of a `trap` calls.

    Args:
        args: The arguments of the `trap` command.

    Returns:
        The names, or None when it has no action or does not parse.
    """
    operands = [
        arg
        for arg in args
        if not (literal(arg) or "").startswith("-") or literal(arg) == "-"
    ]
    if len(operands) < 2:
        return None
    text = _action_text(operands[0])
    return _names_called(text) if text else None


def _names_called(text: str):
    """Name the commands that a piece of script calls.

    Args:
        text: The text of the action.

    Returns:
        The names, or None when the text does not parse.
    """
    try:
        inner = parse(text)
    except ParseError:
        return None
    names = [command_name(call) for call in calls(inner)]
    return [name for name in names if name]


def _action_text(word):
    """Give the text of a trap's action.

    It is the value of the word, or the inside of a double-quoted word
    (`"on_signal ${name}"` still calls `on_signal`).

    Args:
        word: The word that holds the action.

    Returns:
        The text, or None when it is not known.
    """
    text = word.static_value()
    if text is None and word.text.startswith('"') and word.text.endswith('"'):
        return word.text[1:-1]
    return text


def trap_handlers(tree: Outline) -> set[str]:
    """Find the commands that the traps call.

    Args:
        tree: The outline of the file.

    Returns:
        The names of those commands.
    """
    handlers: set[str] = set()
    for _, names in trap_actions(tree):
        handlers.update(names)
    return handlers


def call_graph(tree: Outline) -> dict[str, set[str]]:
    """Find the commands called by each function.

    Args:
        tree: The outline of the file.

    Returns:
        The names called inside each function; the key '' holds the top
        level.
    """
    graph: dict[str, set[str]] = {"": set()}
    for node in tree.walk():
        if node.kind == "function":
            graph.setdefault(node.name, set())
    for node in calls(tree):
        owner = ""
        ancestor = node.parent
        while ancestor is not None:
            if ancestor.kind == "function":
                owner = ancestor.name
                break
            ancestor = ancestor.parent
        name = command_name(node)
        if name:
            graph.setdefault(owner, set()).add(name)
    return graph
