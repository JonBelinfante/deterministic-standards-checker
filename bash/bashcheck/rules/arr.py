"""ARR: arrays (ARR-001 to ARR-006)."""
from __future__ import annotations

import re
from typing import Optional

from ..commands import calls, command_name, command_word, is_lookup, literal
from ..config import Thresholds
from ..libraries import RUNTIME_STATE, imports_runtime
from ..outline import Node, Outline, Word
from ..sources import SourceFile
from ..statements import assigned_name, assignment_words, enclosing_function, expansions, iter_parts, param_name
from .base import Finding, Outcome, Rule, TreeRule

GLOB = re.compile(r"[*?\[]")
DECLARERS = ("local", "declare", "typeset", "readonly", "export")
SUBSCRIPTED = re.compile(r"^\$(\{[#!]?)?([A-Za-z_][A-Za-z0-9_]*)(\[([^\]]*)\])?")


def array_words(node: Node) -> list[Word]:
    """The words of a statement that assign an array: `name=(...)` and `name+=(...)`."""
    return [w for w in assignment_words(node) if any(p.kind == "array" for p in w.parts)]


def declared_as_array(node: Node) -> set[str]:
    """Names a declaration command declares as arrays (`local -a x`, `declare -A y=()`)."""
    if node.kind != "simple" or command_name(node) not in DECLARERS:
        return set()
    flags = [literal(w) or "" for w in node.words_[1:] if (literal(w) or "").startswith("-")]
    if not any(set(f[1:]) & {"a", "A"} for f in flags):
        return set()
    names = set()
    for w in node.words_[1:]:
        t = literal(w) if "=" not in w.text else w.text
        if t and not t.startswith("-"):
            names.add(t.split("=", 1)[0])
    return names


def array_names(tree) -> set[str]:
    """Every name the file treats as an array."""
    names: set[str] = set()
    for node in tree.walk():
        if node.kind != "simple":
            continue
        names |= declared_as_array(node)
        for w in array_words(node):
            names.add(assigned_name(w))
        name = command_name(node)
        if name in ("mapfile", "readarray"):
            plain = [w for w in node.words_[1:] if re.fullmatch(r"[A-Za-z_]\w*", literal(w) or "")]
            if plain:
                names.add(literal(plain[-1]))
        elif name == "read":
            args = node.words_[1:]
            for i, w in enumerate(args):
                if literal(w) and literal(w).startswith("-") and "a" in literal(w)[1:] and i + 1 < len(args):
                    names.add(literal(args[i + 1]) or "")
    return {n for n in names if n}


class _Text:
    """A literal part with the `[index]=` of an indexed element taken off."""

    def __init__(self, kind: str, text: str) -> None:
        self.kind, self.text = kind, text


def _without_subscript(part):
    m = re.match(r"^\[[^\]]*\]\+?=", part.text)
    return _Text(part.kind, part.text[m.end():]) if m else part


class Arr001(TreeRule):
    """Array elements are literals or double-quoted expansions; `mapfile` has `-t` and a captured, non-empty source."""

    id = "BSH-ARR-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "simple":
                continue
            for word in array_words(node):
                outcome.applicable = True
                for part in word.parts:
                    if part.kind != "array":
                        continue
                    for element in part.inner:
                        why = self._unsafe(element)
                        if why:
                            outcome.findings.append(Finding(element.line, element.col, why))
            if command_name(node) in ("mapfile", "readarray"):
                outcome.applicable = True
                self._mapfile(node, outcome)
        return outcome

    @staticmethod
    def _unsafe(element: Word) -> Optional[str]:
        for i, part in enumerate(element.parts):
            if i == 0 and part.kind == "lit":
                part = _without_subscript(part)
            if part.kind in ("param", "cmdsub", "backtick", "arith", "procsub"):
                return "an array element with an unquoted expansion splits into several elements; quote it"
            if part.kind == "lit" and GLOB.search(part.text):
                return "an array element with an unquoted pattern is expanded by the shell; quote it"
        return None

    @staticmethod
    def _mapfile(node: Node, outcome: Outcome) -> None:
        """Check one `mapfile` call: it needs `-t`, it must not read a command substitution directly, and when it
        reads a variable it should run only if that variable is tested non-empty."""
        options = [literal(w) or "" for w in node.words_[1:] if (literal(w) or "").startswith("-")]
        if not any(o.startswith("-") and not o.startswith("--") and "t" in o[1:] for o in options):
            outcome.findings.append(Finding(node.line, node.col, "`mapfile` needs `-t`"))
        for r in node.redirs:
            skip = r.op != "<<<" or r.target is None
            if skip:
                continue
            if any(p.kind in ("cmdsub", "backtick") for p in iter_parts(r.target.parts)):
                outcome.findings.append(Finding(node.line, node.col, "capture the output first, then `mapfile` it"))
                continue
            names = [param_name(p) for p in expansions(r.target)]
            if names and not Arr001._guarded_by_nonempty_test(node, names):
                outcome.findings.append(Finding(node.line, node.col, "`mapfile` should run only when the captured output is not empty"))

    @staticmethod
    def _guarded_by_nonempty_test(node: Node, names: list[str]) -> bool:
        """Whether an enclosing `if` tests one of the variables with `-n`."""
        p = node.parent
        while p is not None:
            if p.kind == "if":
                for branch in p.branches:
                    text = " ".join(getattr(i, "text", "") for c in branch.cond for i in getattr(c, "items", []))
                    if "-n" in text and any(n and n in text for n in names):
                        return True
            p = p.parent
        return False


class Arr002(TreeRule):
    """Arrays are expanded only as `"${name[@]}"`."""

    id = "BSH-ARR-002"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Report each array expansion that is not `"${name[@]}"`: a bare name (the first element only), `[*]`
        (joins the elements) or an unquoted `[@]`. Indexed elements and the `#` and `!` forms are fine."""
        names = array_names(tree)
        if not names:
            return Outcome()
        outcome = Outcome(True)
        for part, quoted in tree.parts():
            if part.kind != "param":
                continue
            m = SUBSCRIPTED.match(part.text)
            if not m or m.group(2) not in names:
                continue
            prefix, name, subscript = (m.group(1) or "{")[1:], m.group(2), m.group(4)
            if subscript is None:
                if prefix == "!":
                    continue  # `${!name}` is an indirect reference, not the array
                why = f"`{part.text}` gives only the first element of `{name}`"
            elif subscript == "*":
                if prefix == "#":
                    continue
                why = f"`{part.text}` joins the elements of `{name}`; use `\"${{{name}[@]}}\"`"
            elif subscript == "@":
                if prefix in ("#", "!") or quoted:
                    continue
                why = f"`{part.text}` must be in double quotes"
            else:
                why = None  # one element, by index
            if why is None:
                continue
            outcome.findings.append(Finding(part.line, part.col, why))
        return outcome


class Arr003(TreeRule):
    """Arrays are declared explicitly: `local -a`, `declare -a`, or `-A`."""

    id = "BSH-ARR-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Collect where arrays are declared (by scope) and where each is used or filled, then report a use with no
        earlier declaration in its own function or at the top level."""
        declared: dict[str, list[tuple[int, int, set[str]]]] = {}
        uses: list[tuple[Node, str, int, int]] = []
        for node in tree.walk():
            if node.kind != "simple":
                continue
            scope = enclosing_function(node) or ""
            for name in declared_as_array(node):
                declared.setdefault(scope, []).append((node.line, node.col, {name}))
            if command_name(node) not in DECLARERS or not declared_as_array(node):
                for w in array_words(node):
                    uses.append((node, assigned_name(w), w.line, w.col))
            if command_name(node) in ("mapfile", "readarray"):
                plain = [w for w in node.words_[1:] if re.fullmatch(r"[A-Za-z_]\w*", literal(w) or "")]
                if plain:
                    uses.append((node, literal(plain[-1]), plain[-1].line, plain[-1].col))
        supplied = set(RUNTIME_STATE) if imports_runtime(tree) else set()  # declared in runtime.sh
        outcome = Outcome(bool(uses) or bool(declared))
        for node, name, line, col in uses:
            if name in supplied:
                continue
            scope = enclosing_function(node) or ""
            earlier = [d for s in {scope, ""} for d in declared.get(s, []) if name in d[2] and (d[0], d[1]) < (line, col)]
            if not earlier:
                outcome.findings.append(Finding(line, col, f"`{name}` is an array but is not declared with `-a` or `-A`"))
        return outcome


class Arr004(TreeRule):
    """A temporary array is `local` inside a function; a top-level array is `readonly -a` (except CLEANUP_PATHS)."""

    id = "BSH-ARR-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Inside a function an array is `local -a`, so `declare`, `typeset`, `readonly` and `export` are reported.
        At the top level it is a constant: `readonly -a NAME=(...)`. `CLEANUP_PATHS` is exempt."""
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "simple":
                continue
            words = array_words(node) or ([w for w in node.words_[1:]] if declared_as_array(node) else [])
            if not words:
                continue
            command = command_name(node)
            in_function = enclosing_function(node) is not None
            names = declared_as_array(node) or {assigned_name(w) for w in array_words(node)}
            outcome.applicable = True
            if in_function:
                if command in ("declare", "typeset", "readonly", "export"):
                    outcome.findings.append(Finding(node.line, node.col, f"an array inside a function is `local -a`, not `{command}`"))
            else:
                names = {n for n in names if n != "CLEANUP_PATHS"}
                if names and not (command == "readonly" and declared_as_array(node)):
                    outcome.findings.append(Finding(node.line, node.col, "a top-level array is a constant: `readonly -a NAME=(...)`"))
        return outcome


class Arr005(TreeRule):
    """A command held in a variable is an array run as `"${cmd[@]}"`; no other expansion is in command position."""

    id = "BSH-ARR-005"
    ARRAY_FORM = re.compile(r'^"\$\{[A-Za-z_][A-Za-z0-9_]*\[@\]\}"$')

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in calls(tree):
            word = command_word(node)
            if word is None or is_lookup(node):
                continue
            outcome.applicable = True
            if any(p.kind == "param" for p in iter_parts(word.parts)) and not self.ARRAY_FORM.match(word.text):
                outcome.findings.append(Finding(word.line, word.col, f"`{word.text}` is run as a command; hold the command in an array and run `\"${{cmd[@]}}\"`"))
        return outcome


class Arr006(TreeRule):
    """`IFS` is assigned only as a prefix to a single `read`."""

    id = "BSH-ARR-006"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "simple":
                continue
            for word in assignment_words(node):
                if assigned_name(word) != "IFS":
                    continue
                outcome.applicable = True
                prefix_of_read = word in node.assigns and command_name(node) == "read"
                if not prefix_of_read:
                    outcome.findings.append(Finding(word.line, word.col, "`IFS` is changed for the rest of the script; assign it only as a prefix to `read`"))
        return outcome
