"""ERR: failure handling (ERR-001 to ERR-007)."""
from __future__ import annotations

import re

from ..commands import calls, effective_command, has_short_option, literal
from ..config import Thresholds
from ..libraries import imports_runtime
from ..header import executable_tree
from ..outline import Outline
from ..sources import SourceFile
from ..statements import (assigned_name, assignment_words, enclosing_simple, expansions, has_command_substitution,
                          next_statement, words_of)
from .base import Finding, Outcome, Rule, TreeRule

STRICT_MODE = ["set", "-Eeuo", "pipefail"]


class Err001(Rule):
    """An executable's first command is exactly `set -Eeuo pipefail`."""

    id = "BSH-ERR-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        first = tree.script.body[0]
        if first.kind == "simple" and not first.assigns and not first.redirs and words_of(first) == STRICT_MODE:
            return Outcome(True)
        return Outcome(True, [Finding(first.line, first.col, "the first command is not `set -Eeuo pipefail`")])


class Err002(Rule):
    """No `set +e`, `set +u` or `set +o pipefail` anywhere."""

    id = "BSH-ERR-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Report each `set +e`, `set +u`, `set +eu` and `set +o errexit|nounset|pipefail`, which turn strict mode
        off. Words after `--` are positional parameters and are skipped."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        for node in calls(tree):
            name, args = effective_command(node)
            if name != "set":
                continue
            texts = [literal(a) for a in args]
            for i, text in enumerate(texts):
                if text == "--":
                    break  # what follows are positional parameters, not options
                if text is None or not text.startswith("+") or text.startswith("++"):
                    continue
                if text == "+o":
                    if i + 1 < len(texts) and texts[i + 1] in ("pipefail", "errexit", "nounset"):
                        findings.append(Finding(node.line, node.col, f"`set +o {texts[i + 1]}` turns strict mode off"))
                elif re.fullmatch(r"\+[A-Za-z]+", text) and set(text[1:]) & {"e", "u"}:
                    findings.append(Finding(node.line, node.col, f"`set {text}` turns strict mode off"))
        return Outcome(True, findings)


class Err003(TreeRule):
    """Declare and assign separately when assigning from a command substitution."""

    id = "BSH-ERR-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "simple" or not node.words_ or node.words_[0].text not in (
                    "local", "declare", "typeset", "readonly", "export"):
                continue
            outcome.applicable = True
            for word in assignment_words(node):
                if has_command_substitution(word):
                    outcome.findings.append(Finding(
                        word.line, word.col,
                        f"`{node.words_[0].text}` hides the status of the command substitution; "
                        f"declare `{assigned_name(word)}` first, then assign"))
        return outcome


class Err004(TreeRule):
    """Every result of `mktemp` is appended to `CLEANUP_PATHS` straight away, and nothing else is."""

    id = "BSH-ERR-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        made: set[str] = set()  # the variables that hold the result of a `mktemp`
        for node in calls(tree):
            if effective_command(node)[0] != "mktemp":
                continue
            outcome.applicable = True
            holder = enclosing_simple(node)
            word = _word_holding(holder, node) if holder is not None else None
            if word is None:
                outcome.findings.append(Finding(node.line, node.col, "the result of `mktemp` is not stored in a variable"))
                continue
            name = assigned_name(word)
            if name == "RUN_LOG":
                continue  # the run log is kept, not cleaned up (OBS-001)
            made.add(name)
            follower = next_statement(holder)
            pattern = r'CLEANUP_PATHS\+=\(\s*"\$\{%s\}"\s*\)' % re.escape(name)
            if follower is None or not any(re.fullmatch(pattern, w.text) for w in follower.assigns):
                outcome.findings.append(Finding(
                    holder.line, holder.col, f"`{name}` is not added to CLEANUP_PATHS on the next line"))
        for node in tree.walk():
            for word in getattr(node, "assigns", ()):
                if word.text.startswith("CLEANUP_PATHS+=") and not made.intersection(re.findall(r"\$\{?(\w+)", word.text)):
                    outcome.applicable = True
                    outcome.findings.append(Finding(node.line, node.col, "only the result of a `mktemp` is added to CLEANUP_PATHS"))
        return outcome


def _word_holding(holder, node):
    """The assignment word of a statement that contains this command, or None."""
    for w in assignment_words(holder):
        last_line = w.line + w.text.count("\n")
        if w.line == last_line:
            inside = node.line == w.line and w.col < node.col < w.col + len(w.text.encode("utf-8"))
        else:
            inside = w.line <= node.line <= last_line
        if inside:
            return w
    return None


class Err005(TreeRule):
    """`rm -r` and `rm -rf` targets that contain a variable must use `${var:?}`."""

    id = "BSH-ERR-005"
    GUARDED = re.compile(r"^\$\{[A-Za-z_][A-Za-z0-9_]*(\[[@*]\])?:\?")

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """For each recursive `rm`, report an operand whose expansion can be empty. Only `${name:?message}` (or
        `${name[@]:?message}` for an array), which stops the script when it is empty, is accepted."""
        outcome = Outcome()
        for node in calls(tree):
            name, args = effective_command(node)
            if name != "rm":
                continue
            recursive = any(has_short_option(a, "r") or has_short_option(a, "R") or literal(a) == "--recursive"
                            for a in args)
            if not recursive:
                continue
            outcome.applicable = True
            operands, ended = [], False
            for a in args:
                text = literal(a)
                if not ended and text == "--":
                    ended = True
                elif ended or text is None or not text.startswith("-"):
                    operands.append(a)
            for operand in operands:
                for part in expansions(operand):
                    if not self.GUARDED.match(part.text):
                        outcome.findings.append(Finding(
                            part.line, part.col, f"`{part.text}` can be empty; write `${{name:?message}}` so `rm -r` cannot reach `/`"))
                        break
        return outcome


class Err006(TreeRule):
    """No `|| true` or `|| :`. Tolerated failures use an explicit `if`."""

    id = "BSH-ERR-006"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "andor":
                continue
            for i, op in enumerate(node.ops):
                if op != "||":
                    continue
                outcome.applicable = True
                item = node.items[i + 1]
                if item.kind == "simple" and not item.assigns and words_of(item) in (["true"], [":"]):
                    outcome.findings.append(Finding(item.line, item.col, f"`|| {item.words_[0].text}` hides a failure"))
        return outcome


class Err007(Rule):
    """`CLEANUP_PATHS` is declared at the top as `declare -a CLEANUP_PATHS=()`."""

    id = "BSH-ERR-007"
    DECLARATION = ["declare", "-a", "CLEANUP_PATHS=()"]

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        if imports_runtime(tree):
            return Outcome(True, [Finding(n.line, n.col, "CLEANUP_PATHS belongs to runtime.sh; do not declare it")
                                  for n in tree.script.body
                                  if n.kind == "simple" and any(assigned_name(w) == "CLEANUP_PATHS" for w in assignment_words(n))])
        for node in tree.script.body:
            if node.kind != "simple":
                continue
            if any(assigned_name(w) == "CLEANUP_PATHS" for w in assignment_words(node)):
                if words_of(node) == self.DECLARATION and not node.assigns:
                    return Outcome(True)
                return Outcome(True, [Finding(node.line, node.col, "CLEANUP_PATHS is not declared as `declare -a CLEANUP_PATHS=()`")])
        return Outcome(True, [Finding(1, 1, "CLEANUP_PATHS is not declared at the top level")])
