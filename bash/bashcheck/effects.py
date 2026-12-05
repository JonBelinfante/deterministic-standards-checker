# python-kind: library
"""What a function visibly does: facts for FUN-004.

FUN-004 says a read-only name must not delete, stop or run unseen code.
Only what the shell shows is counted. What an external program does with
its arguments (`docker rm`, a `psql` command that inserts a row) is out
of sight, and the standard says so (section 6). Nothing here judges: the
rule does.
"""
from __future__ import annotations

__all__ = [
    "DELETERS",
    "DELETES",
    "Effect",
    "FIND_RUNS",
    "RUNNERS",
    "RUNS_UNSEEN",
    "STOPPERS",
    "STOPS",
    "TESTS_ONLY",
    "direct_effects",
    "local_calls",
    "local_functions",
    "reached_effects",
]

from dataclasses import dataclass

from bashcheck.commands import (
    command_word,
    effective_command,
    is_declaration,
    is_let,
    is_lookup,
    literal,
)
from bashcheck.names import read_verb
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word

DELETERS = frozenset(("rm", "rmdir", "unlink", "shred", "truncate"))
STOPPERS = frozenset(("kill", "pkill", "killall"))
RUNNERS = frozenset(("eval", "source", "."))
FIND_RUNS = frozenset(("-exec", "-execdir", "-ok", "-okdir"))
TESTS_ONLY = frozenset(
    ("-0", "-l", "-L")
)  # `kill -0 pid` asks whether a process exists; `kill -l` lists signals

DELETES = "deletes"
STOPS = "stops a process"
RUNS_UNSEEN = "runs code the checker cannot see"


@dataclass(frozen=True)
class Effect:
    """One thing a function does.

    Attributes:
        node: The command that does it.
        kind: DELETES, STOPS or RUNS_UNSEEN.
        what: The words that show it, for example `rm`, `find -delete`,
            `eval` or `"${cmd[@]}"`.
    """

    node: Node
    kind: str  # DELETES, STOPS or RUNS_UNSEEN
    what: str  # for example `rm`, `find -delete`, `eval`, `"${cmd[@]}"`


def local_functions(tree: Outline) -> dict[str, Node]:
    """Find the functions defined in the file.

    Args:
        tree: The outline of the file.

    Returns:
        The functions by name, in source order; a name defined twice
        keeps its first definition.
    """
    found: dict[str, Node] = {}
    for node in tree.walk():
        if node.kind == "function":
            found.setdefault(node.name, node)
    return found


def _commands(fn: Node) -> list[Node]:
    """Find every simple command inside a function.

    Those in `$( )` and backticks are included.

    Args:
        fn: The function.

    Returns:
        The commands, in source order.
    """
    return [
        node
        for node in fn.walk()
        if node.kind == "simple"
        and not is_declaration(node)
        and not is_let(node)
    ]


def direct_effects(fn: Node) -> list[Effect]:
    """Find the effects of the commands in a function's own body.

    Args:
        fn: The function.

    Returns:
        The deleting, stopping and unseen-code commands.
    """
    found: list[Effect] = []
    for node in _commands(fn):
        word = command_word(node)
        if word is None or is_lookup(node):
            continue
        found += _effects_of(node, word)
    return found


def _effects_of(node: Node, word: Word) -> list[Effect]:
    """Say what one command does that matters.

    It may delete, stop, or run code that cannot be seen.

    Args:
        node: The command.
        word: The word in command position.

    Returns:
        The effects.
    """
    name, args = effective_command(node)
    effects: list[Effect] = []
    if name == "":
        effects = [Effect(node, RUNS_UNSEEN, word.text)]
    elif name in DELETERS:
        effects = [Effect(node, DELETES, name)]
    elif name in STOPPERS:
        effects = _stop_effects(node, name, args)
    elif name in RUNNERS:
        effects = [Effect(node, RUNS_UNSEEN, name)]
    elif name == "find":
        effects = _find_effects(node, args)
    return effects


def _stop_effects(node: Node, name: str, args: list[Word]) -> list[Effect]:
    """Give the effect of a stopping command, unless it only tests.

    Args:
        node: The command.
        name: The name of the command.
        args: The arguments of the command.

    Returns:
        The effects.
    """
    return (
        []
        if args and literal(args[0]) in TESTS_ONLY
        else [Effect(node, STOPS, name)]
    )


def _find_effects(node: Node, args: list[Word]) -> list[Effect]:
    """Find the ways that a `find` command deletes.

    They are `find -delete` and `find -exec rm`. `find -exec wc` only
    reads.

    Args:
        node: The command.
        args: The arguments of the command.

    Returns:
        The effects.
    """
    texts = [literal(arg) for arg in args]
    found: list[Effect] = []
    if "-delete" in texts:
        found.append(Effect(node, DELETES, "find -delete"))
    found += [
        Effect(node, DELETES, f"find {text} {texts[index + 1]}")
        for index, text in enumerate(texts)
        if (
            text in FIND_RUNS
            and index + 1 < len(texts)
            and texts[index + 1] in DELETERS
        )
    ]
    return found


def local_calls(
    fn: Node, functions: dict[str, Node]
) -> list[tuple[Node, str]]:
    """Find the calls from a function to other functions of the file.

    Args:
        fn: The function.
        functions: The functions of the file by name.

    Returns:
        (the command, the function's name) for each call.
    """
    found = []
    for node in _commands(fn):
        if is_lookup(node):
            continue
        name = effective_command(node)[0]
        if name in functions and name != fn.name:
            found.append((node, name))
    return found


def reached_effects(
    name: str, functions: dict[str, Node], seen: frozenset[str] | None = None
) -> list[Effect]:
    """Find the effects of a function and of those it calls.

    Calls are followed to any depth. A called function that starts with
    a read verb is judged on its own, so it is not followed. Calls that
    go round in a circle are followed once.

    Args:
        name: The name of the function.
        functions: The functions of the file by name.
        seen: The names already followed, or None.

    Returns:
        The effects.
    """
    seen = seen or frozenset()
    fn = functions.get(name)
    if fn is None or name in seen:
        return []
    found = list(direct_effects(fn))
    for _, callee in local_calls(fn, functions):
        if read_verb(callee) is None:
            found += reached_effects(callee, functions, seen | {name})
    return found
