# python-kind: library
"""What a function visibly does: facts for FUN-004 (a read-only name must
not delete, stop or run unseen code).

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
from bashcheck.outline import Node, Outline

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
    """One thing a function does: the command that does it, what kind of thing, and the words that show it."""

    node: Node
    kind: str  # DELETES, STOPS or RUNS_UNSEEN
    what: str  # for example `rm`, `find -delete`, `eval`, `"${cmd[@]}"`


def local_functions(tree: Outline) -> dict[str, Node]:
    """The functions defined in the file, by name, in source order. A name defined twice keeps its first definition."""
    found: dict[str, Node] = {}
    for node in tree.walk():
        if node.kind == "function":
            found.setdefault(node.name, node)
    return found


def _commands(fn: Node) -> list[Node]:
    """Every simple command inside a function, including those in `$( )` and backticks, in source order."""
    return [
        node
        for node in fn.walk()
        if node.kind == "simple"
        and not is_declaration(node)
        and not is_let(node)
    ]


def direct_effects(fn: Node) -> list[Effect]:
    """The deleting, stopping and unseen-code commands that appear in the function's own body."""
    found: list[Effect] = []
    for node in _commands(fn):
        word = command_word(node)
        if word is None or is_lookup(node):
            continue
        found += _effects_of(node, word)
    return found


def _effects_of(node: Node, word) -> list[Effect]:
    """What one command does that matters: delete, stop, or run code that cannot be seen."""
    name, args = effective_command(node)
    if name == "":
        return [Effect(node, RUNS_UNSEEN, word.text)]
    if name in DELETERS:
        return [Effect(node, DELETES, name)]
    if name in STOPPERS:
        return _stop_effects(node, name, args)
    if name in RUNNERS:
        return [Effect(node, RUNS_UNSEEN, name)]
    return _find_effects(node, args) if name == "find" else []


def _stop_effects(node: Node, name: str, args: list) -> list[Effect]:
    """A stopping command, unless it only tests (`exit --help`-style arguments)."""
    return (
        []
        if args and literal(args[0]) in TESTS_ONLY
        else [Effect(node, STOPS, name)]
    )


def _find_effects(node: Node, args) -> list[Effect]:
    """`find -delete`, or `find -exec rm`: the ways `find` deletes. `find -exec wc` only reads."""
    texts = [literal(arg) for arg in args]
    found: list[Effect] = []
    if "-delete" in texts:
        found.append(Effect(node, DELETES, "find -delete"))
    for index, text in enumerate(texts):
        if (
            text in FIND_RUNS
            and index + 1 < len(texts)
            and texts[index + 1] in DELETERS
        ):
            found.append(
                Effect(node, DELETES, f"find {text} {texts[index + 1]}")
            )
    return found


def local_calls(
    fn: Node, functions: dict[str, Node]
) -> list[tuple[Node, str]]:
    """(the command, the function's name) for each call from this function to another function of the file."""
    found = []
    for node in _commands(fn):
        if is_lookup(node):
            continue
        name = effective_command(node)[0]
        if name in functions and name != fn.name:
            found.append((node, name))
    return found


def reached_effects(
    name: str, functions: dict[str, Node], seen: frozenset = frozenset()
) -> list[Effect]:
    """The effects of the named function and of the functions it calls, at
    any depth. A called function that starts with a read verb is judged
    on its own, so it is not followed. Calls that go round in a circle
    are followed once.
    """
    fn = functions.get(name)
    if fn is None or name in seen:
        return []
    found = list(direct_effects(fn))
    for _, callee in local_calls(fn, functions):
        if read_verb(callee) is None:
            found += reached_effects(callee, functions, seen | {name})
    return found
