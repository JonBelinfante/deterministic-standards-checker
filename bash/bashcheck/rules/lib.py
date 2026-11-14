"""LIB: library imports (LIB-001 to LIB-005)."""
from __future__ import annotations

from ..blocks import canonical_lines, numbered_code_lines
from ..config import Thresholds
from ..header import executable_tree, header_of
from ..libraries import (SCRIPT_DIR_DECLARATION, STEM, declares_script_dir, foreign_stem_calls, import_attempts,
                         import_directory_variable, imported_directory_variables, is_import, is_library_tree,
                         is_runtime_path, runtime_imports, RUNTIME_FUNCTIONS, RUNTIME_IMPORT, uses_script_dir)
from ..sources import SourceFile
from ..statements import assigned_name, assignment_words, words_of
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


class Lib003(Rule):
    """A library declares the libraries it calls in `# Depends:`; an executable has no such line."""

    id = "BSH-LIB-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """The line lists well-formed stems, alphabetically, each once and not the library's own; every foreign stem the
        library calls is listed and every stem listed is called. A library that calls no other library has no line."""
        tree = source.outline
        field = header_of(source).field("Depends")
        if tree is None:
            return Outcome()
        if not is_library_tree(tree):
            if field is None:
                return Outcome()
            return Outcome(True, [Finding(field.line, 1, "`# Depends:` is for libraries; an executable imports with `source`")])
        own = self._own_stems(source.path)
        calls = foreign_stem_calls(tree, own)
        if field is None and not calls:
            return Outcome()
        findings = []
        listed = header_of(source).depends or []
        line = field.line if field is not None else 1
        if field is not None:
            findings += self._form_findings(listed, own, line)
        called = []
        for node, stem in calls:
            if stem not in called:
                called.append(stem)
                if stem not in listed:
                    findings.append(Finding(node.line, node.col, f"`{stem}::` is called but `{stem}` is not listed in `# Depends:`"))
        findings += [Finding(line, 1, f"`{stem}` is listed in `# Depends:` but never called") for stem in listed if stem not in called]
        return Outcome(True, findings)

    @staticmethod
    def _own_stems(path: str) -> tuple:
        name = path.rsplit("/", 1)[-1]
        stem = name[:-len(".sh")] if name.endswith(".sh") else name.rsplit(".", 1)[0]
        return (stem, stem.replace("-", "_"))

    @staticmethod
    def _form_findings(listed: list, own: tuple, line: int) -> list:
        findings = []
        if not listed:
            findings.append(Finding(line, 1, "`# Depends:` lists no library"))
        for stem in listed:
            if not STEM.match(stem):
                findings.append(Finding(line, 1, f"`{stem}` is not a library stem: lower-case letters, digits and `_`"))
            elif stem in own:
                findings.append(Finding(line, 1, f"`{stem}` is the library's own stem"))
        if listed != sorted(set(listed)):
            findings.append(Finding(line, 1, "`# Depends:` is not in alphabetical order without repeats"))
        return findings


class Lib004(Rule):
    """The file named `runtime.sh` is the standard's runtime library, word for word."""

    id = "BSH-LIB-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Comments and blank lines are ignored; the first line of code that differs is reported."""
        if not is_runtime_path(source.path) or source.outline is None:
            return Outcome()
        if header_of(source).kind != "library":
            return Outcome(True, [Finding(1, 1, "`runtime.sh` is a library: its header says `# script-kind: library`")])
        have = numbered_code_lines(source, 1, len(source.lines))
        want = canonical_lines("runtime")
        for index, expected in enumerate(want):
            if index >= len(have) or have[index][1] != expected:
                line = have[index][0] if index < len(have) else len(source.lines)
                return Outcome(True, [Finding(line, 1, f"`runtime.sh` differs from the standard's text; expected: {expected}")])
        if len(have) > len(want):
            return Outcome(True, [Finding(have[len(want)][0], 1, "`runtime.sh` has code the standard's text does not have")])
        return Outcome(True)


class Lib005(Rule):
    """`runtime.sh` is imported only as `source "${SCRIPT_DIR}runtime.sh"`, once, as the first import."""

    id = "BSH-LIB-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        runtime = runtime_imports(tree)
        if not runtime:
            return Outcome()
        findings = []
        for position, node in enumerate(runtime):
            if [w.text for w in node.words_] != RUNTIME_IMPORT or node.redirs or node.assigns:
                findings.append(Finding(node.line, node.col, 'runtime.sh is imported only as `source "${SCRIPT_DIR}runtime.sh"`'))
            elif position > 0:
                findings.append(Finding(node.line, node.col, "runtime.sh is imported once"))
        first = import_attempts(tree)[0]
        if first is not runtime[0]:
            findings.append(Finding(first.line, first.col, "runtime.sh is the first library imported"))
        findings += self._carried(tree)
        return Outcome(True, findings)

    @staticmethod
    def _carried(tree) -> list:
        """What the import supplies must not be defined again: a function, or `RUN_LOG_DIR` and `INTEGER_PATTERN`, which
        `runtime.sh` makes read-only (a second `readonly` would stop the script). OBS-002 and ERR-007 judge the rest."""
        findings = []
        for node in tree.script.body:
            if node.kind == "function" and node.name in RUNTIME_FUNCTIONS:
                findings.append(Finding(node.line, node.col, f"`{node.name}` comes from runtime.sh; do not define it again"))
            elif node.kind == "simple":
                for word in assignment_words(node):
                    if assigned_name(word) in ("RUN_LOG_DIR", "INTEGER_PATTERN"):
                        findings.append(Finding(node.line, node.col, f"`{assigned_name(word)}` is set by runtime.sh; do not declare it again"))
        return findings
