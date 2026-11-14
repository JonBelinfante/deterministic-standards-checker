"""LIB: library imports (LIB-001, LIB-002)."""
from __future__ import annotations

from ..config import Thresholds
from ..header import executable_tree
from ..libraries import (SCRIPT_DIR_DECLARATION, declares_script_dir, import_attempts, import_directory_variable,
                         imported_directory_variables, is_import, uses_script_dir)
from ..sources import SourceFile
from ..statements import words_of
from .base import Finding, Outcome, Rule

FORM = ('a library is imported with `source "PATH"`: one argument, no redirect, and PATH is `"./dir/name.sh"` (or `"../..."`), '
        '`"${SCRIPT_DIR}dir/name.sh"` or `"${NAME_DIR}/dir/name.sh"`, made of `.`, `..` and lower-case folder names, then a `name.sh` file')


class Lib001(Rule):
    """A library is imported only by a top-level `source "PATH"` line of one of the three permitted forms."""

    id = "BSH-LIB-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        attempts = import_attempts(tree)
        if not attempts:
            return Outcome()
        top = {id(n) for n in tree.script.body}
        imported = imported_directory_variables(tree)
        findings = []
        for node in attempts:
            variable = import_directory_variable(node)
            if id(node) not in top:
                findings.append(Finding(node.line, node.col, "a library is imported only by a top-level line, not inside a function or a block"))
            elif not is_import(node):
                findings.append(Finding(node.line, node.col, FORM))
            elif variable is not None and variable not in imported:
                findings.append(Finding(node.line, node.col,
                                        f'`{variable}` is not imported as `readonly {variable}="${{{variable}:-}}"` in the environment block'))
        return Outcome(True, findings)


class Lib002(Rule):
    """`SCRIPT_DIR` is declared once, as the standard writes it, after `SCRIPT_NAME`, by a script that uses it to import."""

    id = "BSH-LIB-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        users = [n for n in import_attempts(tree) if uses_script_dir(n)]
        declarations = [n for n in tree.script.body if declares_script_dir(n)]
        if not users and not declarations:
            return Outcome()
        findings = []
        if users and not declarations:
            findings.append(Finding(users[0].line, users[0].col, "a library is imported from SCRIPT_DIR but SCRIPT_DIR is not declared"))
        for position, node in enumerate(declarations):
            if words_of(node) != SCRIPT_DIR_DECLARATION or node.assigns:
                findings.append(Finding(node.line, node.col, 'SCRIPT_DIR is not declared as `readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"`'))
            elif position > 0:
                findings.append(Finding(node.line, node.col, "SCRIPT_DIR is declared more than once"))
            if self._before_script_name(tree, node):
                findings.append(Finding(node.line, node.col, "SCRIPT_DIR is declared before SCRIPT_NAME"))
        return Outcome(True, findings)

    @staticmethod
    def _before_script_name(tree, declaration) -> bool:
        names = [n for n in tree.script.body if n.kind == "simple" and words_of(n)[:1] == ["readonly"]
                 and any(w.startswith("SCRIPT_NAME=") for w in words_of(n)[1:])]
        return bool(names) and declaration.line < names[0].line
