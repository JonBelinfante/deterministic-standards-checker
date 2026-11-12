"""NAM: names (NAM-001 to NAM-007)."""
from __future__ import annotations

import re

from ..config import Thresholds
from ..header import header_of
from ..names import SHORT_WORDS, VAGUE_WORDS, name_parts, name_words
from ..outline import Outline
from ..sources import SourceFile
from ..statements import writes
from .base import Finding, Outcome, Rule, TreeRule

LOWER_SNAKE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
UPPER_SNAKE = re.compile(r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$")
NAMESPACED = re.compile(r"^[a-z][a-z0-9_]*::[a-z][a-z0-9_]*$")
MUTABLE_STATE = ("RUN_LOG", "CLEANUP_PATHS")
LOOP_COUNTERS = ("i", "j", "k")
EXECUTABLE_FILE = re.compile(r"^[a-z][a-z0-9-]*\.sh$")
LIBRARY_FILE = re.compile(r"^[a-z][a-z0-9-]*\.lib\.sh$")


class Nam001(TreeRule):
    """Functions are `lower_snake_case` (a library's are `lib_name::func`)."""

    id = "BSH-NAM-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "function":
                outcome.applicable = True
                if not (LOWER_SNAKE.match(node.name) or NAMESPACED.match(node.name)):
                    outcome.findings.append(Finding(node.line, node.col, f"`{node.name}` is not lower_snake_case"))
        return outcome


class Nam002(TreeRule):
    """Top-level constants are `UPPER_SNAKE_CASE` and `readonly`; the only mutable ones are RUN_LOG and CLEANUP_PATHS."""

    id = "BSH-NAM-002"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Outside functions, a name is UPPER_SNAKE_CASE and a constant is `readonly`. Prefix assignments, the
        allowed mutable state and the `LC_COLLATE` pin are skipped."""
        outcome = Outcome()
        for top in tree.script.body:
            if top.kind == "function":
                continue
            for node in top.walk():
                if node.kind == "function":
                    continue
                for w in writes(node):
                    if w.how == "prefix" or (w.how == "export" and w.name == "LC_COLLATE"):
                        continue  # a value given to one command, and the locale pin the template allows
                    outcome.applicable = True
                    if w.name in MUTABLE_STATE:
                        continue
                    if not UPPER_SNAKE.match(w.name):
                        outcome.findings.append(Finding(w.line, w.col, f"the top-level name `{w.name}` is not UPPER_SNAKE_CASE"))
                    elif w.how != "readonly":
                        outcome.findings.append(Finding(w.line, w.col, f"the top-level constant `{w.name}` is not declared `readonly`"))
        return outcome


class Nam003(TreeRule):
    """Variables assigned inside a function are `local` and `lower_snake_case`."""

    id = "BSH-NAM-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Inside a function, every variable set is declared `local` first, and is lower_snake_case.
        `CLEANUP_PATHS`, and `RUN_LOG` inside `start_run_log`, are the exceptions."""
        outcome = Outcome()
        for fn in (n for n in tree.walk() if n.kind == "function"):
            declared = set()
            for node in fn.walk():
                for w in writes(node):
                    if w.how == "prefix":
                        continue
                    outcome.applicable = True
                    if w.how == "local":
                        declared.add(w.name)
                        if not LOWER_SNAKE.match(w.name) and w.name != "_":
                            outcome.findings.append(Finding(w.line, w.col, f"`{w.name}` is not lower_snake_case"))
                        continue
                    if w.name == "CLEANUP_PATHS" or (w.name == "RUN_LOG" and fn.name == "start_run_log"):
                        continue
                    if w.name not in declared:
                        outcome.findings.append(Finding(w.line, w.col, f"`{w.name}` is set in `{fn.name}` without being declared `local`"))
        outcome.findings.sort(key=lambda f: (f.line, f.column))
        return outcome


class Nam004(TreeRule):
    """No single-letter names except `i`, `j`, `k`."""

    id = "BSH-NAM-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "function" and len(node.name) == 1:
                outcome.applicable = True
                outcome.findings.append(Finding(node.line, node.col, f"`{node.name}` is a single-letter function name"))
            for w in writes(node):
                outcome.applicable = True
                if len(w.name) == 1 and w.name != "_" and w.name not in LOOP_COUNTERS and w.how != "prefix":
                    outcome.findings.append(Finding(w.line, w.col, f"`{w.name}` is a single-letter name; only i, j and k are allowed"))
        return outcome


class Nam005(Rule):
    """An executable's file name matches `^[a-z][a-z0-9-]*\\.sh$`; a library's `^[a-z][a-z0-9-]*\\.lib\\.sh$`."""

    id = "BSH-NAM-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.text:
            return Outcome()
        name = source.path.rsplit("/", 1)[-1]
        library = header_of(source).kind == "library"
        if library and not LIBRARY_FILE.match(name):
            return Outcome(True, [Finding(1, 1, "a library's file name is lower-case words joined by hyphens, ending `.lib.sh`")])
        if not library and not EXECUTABLE_FILE.match(name):
            return Outcome(True, [Finding(1, 1, "an executable's file name is lower-case words joined by hyphens, ending `.sh`")])
        return Outcome(True)


class Nam006(TreeRule):
    """Every word of a function name is at least three letters, or on the short list; no `x1`; no edge underscores."""

    id = "BSH-NAM-006"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "function":
                continue
            outcome.applicable = True
            problem = self._problem(node.name)
            if problem:
                outcome.findings.append(Finding(node.line, node.col, f"function `{node.name}`: {problem}"))
        return outcome

    @staticmethod
    def _problem(name: str):
        """Why the name does not say anything, or None. A single letter is NAM-004's."""
        if len(name) == 1:
            return None
        for part in name_parts(name):
            if part.startswith("_") or part.endswith("_"):
                return "a function name does not start or end with an underscore"
        for word in name_words(name):
            if re.fullmatch(r"[A-Za-z]\d+|\d+", word):
                return f"`{word}` is a letter with digits, or only digits, not a word"
            if len(word) < 3 and word not in SHORT_WORDS:
                return f"`{word}` is too short to say anything"
        return None


class Nam007(TreeRule):
    """A function name has none of the vague words (`stuff`, `helper`, `foo`, ...)."""

    id = "BSH-NAM-007"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "function":
                continue
            outcome.applicable = True
            vague = [word for word in name_words(node.name) if word.lower() in VAGUE_WORDS]
            if vague:
                outcome.findings.append(Finding(node.line, node.col, f"`{node.name}` has the vague word `{vague[0]}`"))
        return outcome
