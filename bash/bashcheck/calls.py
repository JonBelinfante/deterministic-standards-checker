"""Which function calls which, and which functions the traps run.

The text of a `trap` is parsed as a script (never run) to find the commands it calls.
"""
from __future__ import annotations


from .commands import calls, command_name, effective_command, literal
from .outline import Node, Outline, ParseError, parse


def trap_actions(tree: Outline) -> list[tuple[Node, list[str]]]:
    """(the `trap` command, the names of the commands its action calls) for each trap that sets an action."""
    found = []
    for node in calls(tree):
        name, args = effective_command(node)
        if name != "trap":
            continue
        operands = [a for a in args if not (literal(a) or "").startswith("-") or literal(a) == "-"]
        if len(operands) < 2:
            continue
        text = operands[0].static_value()
        if text is None and operands[0].text.startswith('"') and operands[0].text.endswith('"'):
            text = operands[0].text[1:-1]  # "on_signal ${name}": the action still calls on_signal
        if not text:
            continue
        try:
            inner = parse(text)
        except ParseError:
            continue
        names = [command_name(n) for n in calls(inner)]
        found.append((node, [n for n in names if n]))
    return found


def trap_handlers(tree: Outline) -> set[str]:
    """Names of the commands the traps call."""
    return {name for _, names in trap_actions(tree) for name in names}


def call_graph(tree: Outline) -> dict[str, set[str]]:
    """For each function, the names of the commands called inside it. The key '' holds the top level."""
    graph: dict[str, set[str]] = {"": set()}
    for node in tree.walk():
        if node.kind == "function":
            graph.setdefault(node.name, set())
    for node in calls(tree):
        owner = ""
        p = node.parent
        while p is not None:
            if p.kind == "function":
                owner = p.name
                break
            p = p.parent
        name = command_name(node)
        if name:
            graph.setdefault(owner, set()).add(name)
    return graph
