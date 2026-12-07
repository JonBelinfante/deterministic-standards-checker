# python-kind: library
"""The input and output rules (IO): files, processes and the network."""

__all__ = [
    "EncodingOfText",
    "NetworkTimeout",
    "NoInputInLibraries",
    "NoShellCalls",
    "RULES",
    "RunWithCheck",
    "SubprocessWithList",
]

import ast
import itertools
from typing import override

from pythoncheck import imports, nodes
from pythoncheck.rules import base
from pythoncheck.sources import Source

PROCESSES = frozenset(
    {"subprocess.run", "subprocess.call", "subprocess.check_call",
     "subprocess.check_output", "subprocess.Popen"})
SHELL_ONLY = frozenset({"subprocess.getoutput", "subprocess.getstatusoutput"})
OS_SHELLS = frozenset({"os.system", "os.popen"})
VERBS = ("get", "post", "put", "patch", "delete", "head", "options",
         "request", "stream")
NETWORK = {
    "urllib.request.urlopen": 2,
    "socket.create_connection": 1,
    **{f"{module}.{verb}": None for module, verb in
       itertools.product(("requests", "httpx"), VERBS)},
}
OPEN_PLACES = (1, 3)
PATH_OPEN_PLACES = (0, 2)
READ_PLACES = (None, 0)
WRITE_PLACES = (None, 1)


def _argument(call: ast.Call, name: str, index: int | None) -> ast.AST | None:
    # Give an argument of a call, by keyword or else by position.
    for item in call.keywords:
        if item.arg == name:
            return item.value
    if index is not None and len(call.args) > index:
        return call.args[index]
    return None


def _passes(call: ast.Call, name: str, index: int | None) -> bool:
    # Does a call pass an argument, or hide it in `*` or `**`?
    hidden = any(item.arg is None for item in call.keywords) or any(
        isinstance(item, ast.Starred) for item in call.args)
    return hidden or _argument(call, name, index) is not None


def _is_path_like(node: ast.AST) -> bool:
    # Is a node a path, by its name or by a call of `Path`?
    target = node.func if isinstance(node, ast.Call) else node
    return nodes.call_name(target).lower().endswith("path")


def _text_form(
    call: ast.Call, known: dict[str, str]
) -> tuple[int | None, int] | None:
    # Give the places of `mode` and `encoding` for a call that reads or
    # writes a file, or None for any other call.
    func = call.func
    if imports.dotted(func, known) in ("open", "io.open"):
        return OPEN_PLACES
    if not isinstance(func, ast.Attribute):
        return None
    if func.attr == "open" and _is_path_like(func.value):
        return PATH_OPEN_PLACES
    return {"read_text": READ_PLACES,
            "write_text": WRITE_PLACES}.get(func.attr)


def _is_text_mode(call: ast.Call, place: int | None) -> bool:
    # Does a call open a file in text mode? Only a literal mode that has
    # a `b` in it says otherwise.
    mode = _argument(call, "mode", place) if place is not None else None
    if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
        return "b" not in mode.value
    return True


def _lacks_encoding(call: ast.Call, known: dict[str, str]) -> bool:
    # Is a call one that opens text and does not pass an encoding?
    form = _text_form(call, known)
    return (form is not None and _is_text_mode(call, form[0])
            and not _passes(call, "encoding", form[1]))


class EncodingOfText(base.TreeRule):
    """IO-001: text files are opened with an `encoding=`."""

    rule_id = "PYT-IO-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        return base.report(
            [node for node in base.find(tree, (ast.Call,))
             if _lacks_encoding(node, known)],
            source, "a text file opened with no encoding")


def _is_string(node: ast.AST) -> bool:
    # Is a node a string, an f-string or a sum or a format of one?
    if isinstance(node, ast.BinOp):
        return _is_string(node.left) or _is_string(node.right)
    return isinstance(node, ast.JoinedStr) or nodes.is_text_constant(node)


def _is_shell_call(call: ast.Call) -> bool:
    # Does a call run a shell, or take its command as one string?
    shell = _argument(call, "shell", None)
    if isinstance(shell, ast.Constant) and shell.value:
        return True
    return bool(call.args) and _is_string(call.args[0])


class SubprocessWithList(base.TreeRule):
    """IO-002: `subprocess` calls take a list, never `shell=True`."""

    rule_id = "PYT-IO-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = [node for node in imports.called(tree, PROCESSES)
                 if _is_shell_call(node)]
        found += imports.called(tree, SHELL_ONLY)
        return base.report(found, source,
                           "a process started through a shell")


class RunWithCheck(base.TreeRule):
    """IO-003: `subprocess.run` passes `check=` and `timeout=`."""

    rule_id = "PYT-IO-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in imports.called(
                tree, frozenset({"subprocess.run"}))
             if not (_passes(node, "check", None)
                     and _passes(node, "timeout", None))],
            source, "`subprocess.run` with no `check=` or `timeout=`")


def _is_shell_function(path: str) -> bool:
    # Is a path `os.system`, `os.popen` or one of the `os.exec` family?
    return path in OS_SHELLS or path.startswith("os.exec")


class NoShellCalls(base.TreeRule):
    """IO-004: no `os.system`, `os.popen` and `os.exec*`."""

    rule_id = "PYT-IO-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        return base.report(
            [node for node in base.find(tree, (ast.Call,))
             if _is_shell_function(imports.dotted(node.func, known))],
            source, "a call that starts a shell or replaces the process")


class NetworkTimeout(base.TreeRule):
    """IO-005: a network call passes `timeout=`."""

    rule_id = "PYT-IO-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        found = []
        for node in base.find(tree, (ast.Call,)):
            path = imports.dotted(node.func, known)
            if path in NETWORK and not _passes(node, "timeout",
                                               NETWORK[path]):
                found.append(node)
        return base.report(found, source, "a network call with no timeout")


class NoInputInLibraries(base.TreeRule):
    """IO-006: no `input()` in a library."""

    rule_id = "PYT-IO-006"
    profiles = base.ONLY_LIBRARIES

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(imports.called(tree, frozenset({"input"})),
                           source, "a call of `input` in a library")


RULES = (
    EncodingOfText,
    SubprocessWithList,
    RunWithCheck,
    NoShellCalls,
    NetworkTimeout,
    NoInputInLibraries,
)
