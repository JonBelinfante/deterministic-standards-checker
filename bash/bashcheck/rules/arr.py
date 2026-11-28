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
    if not _has_array_flag(node):
        return set()
    return _declared_names(node)


def _has_array_flag(node: Node) -> bool:
    flags = [literal(w) or "" for w in node.words_[1:] if (literal(w) or "").startswith("-")]
    return any(set(f[1:]) & {"a", "A"} for f in flags)


def _declared_names(node: Node) -> set[str]:
    """The names a declaration command declares, each without its `=value`."""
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
        names |= {assigned_name(w) for w in array_words(node)}
        names |= _filled_names(node)
    return {n for n in names if n}


def mapfile_target(node: Node) -> Optional[Word]:
    """The array a `mapfile` or `readarray` call fills: its last plain-name argument, or None."""
    plain = [w for w in node.words_[1:] if re.fullmatch(r"[A-Za-z_]\w*", literal(w) or "")]
    return plain[-1] if plain else None


def _filled_names(node: Node) -> set:
    """The arrays a `mapfile`, `readarray` or `read -a` call fills."""
    name = command_name(node)
    if name in ("mapfile", "readarray"):
        target = mapfile_target(node)
        return {literal(target)} if target is not None else set()
    if name == "read":
        return _read_array_targets(node)
    return set()


def _read_array_targets(node: Node) -> set:
    args = node.words_[1:]
    return {literal(args[i + 1]) or "" for i, w in enumerate(args)
            if literal(w) and literal(w).startswith("-") and "a" in literal(w)[1:] and i + 1 < len(args)}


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
                outcome.findings += self._element_findings(word)
            if command_name(node) in ("mapfile", "readarray"):
                outcome.applicable = True
                self._mapfile(node, outcome)
        return outcome

    @staticmethod
    def _element_findings(word: Word) -> list[Finding]:
        found = []
        for part in word.parts:
            if part.kind != "array":
                continue
            for element in part.inner:
                why = Arr001._unsafe(element)
                if why:
                    found.append(Finding(element.line, element.col, why))
        return found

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
        if not Arr001._has_t(node):
            outcome.findings.append(Finding(node.line, node.col, "`mapfile` needs `-t`"))
        for r in node.redirs:
            why = Arr001._herestring_problem(node, r)
            if why:
                outcome.findings.append(Finding(node.line, node.col, why))

    @staticmethod
    def _has_t(node: Node) -> bool:
        options = [literal(w) or "" for w in node.words_[1:] if (literal(w) or "").startswith("-")]
        return any(o.startswith("-") and not o.startswith("--") and "t" in o[1:] for o in options)

    @staticmethod
    def _herestring_problem(node: Node, r) -> Optional[str]:
        """What is wrong with a `<<<` that feeds `mapfile`: a command substitution, or a variable not tested non-empty."""
        if r.op != "<<<" or r.target is None:
            return None
        if any(p.kind in ("cmdsub", "backtick") for p in iter_parts(r.target.parts)):
            return "capture the output first, then `mapfile` it"
        names = [param_name(p) for p in expansions(r.target)]
        if names and not Arr001._guarded_by_nonempty_test(node, names):
            return "`mapfile` should run only when the captured output is not empty"
        return None

    @staticmethod
    def _guarded_by_nonempty_test(node: Node, names: list[str]) -> bool:
        """Whether an enclosing `if` tests one of the variables with `-n`."""
        p = node.parent
        while p is not None:
            if p.kind == "if" and any(Arr001._tests_nonempty(branch, names) for branch in p.branches):
                return True
            p = p.parent
        return False

    @staticmethod
    def _tests_nonempty(branch, names: list[str]) -> bool:
        text = " ".join(getattr(i, "text", "") for c in branch.cond for i in getattr(c, "items", []))
        return "-n" in text and any(n and n in text for n in names)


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
            why = self._why(part, quoted, names)
            if why is not None:
                outcome.findings.append(Finding(part.line, part.col, why))
        return outcome

    @staticmethod
    def _why(part, quoted: bool, names: set[str]) -> Optional[str]:
        if part.kind != "param":
            return None
        m = SUBSCRIPTED.match(part.text)
        if not m or m.group(2) not in names:
            return None
        return Arr002._problem((m.group(1) or "{")[1:], m.group(2), m.group(4), part.text, quoted)

    @staticmethod
    def _problem(prefix: str, name: str, subscript: Optional[str], text: str, quoted: bool) -> Optional[str]:
        """What is wrong with one expansion of an array, by its subscript; an indexed element is fine."""
        if subscript is None:  # `${!name}` is an indirect reference, not the array
            return None if prefix == "!" else f"`{text}` gives only the first element of `{name}`"
        if subscript == "*":
            return None if prefix == "#" else f"`{text}` joins the elements of `{name}`; use `\"${{{name}[@]}}\"`"
        if subscript == "@":
            return None if prefix in ("#", "!") or quoted else f"`{text}` must be in double quotes"
        return None


class Arr003(TreeRule):
    """Arrays are declared explicitly: `local -a`, `declare -a`, or `-A`."""

    id = "BSH-ARR-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Collect where arrays are declared (by scope) and where each is used or filled, then report a use with no
        earlier declaration in its own function or at the top level."""
        declared, uses = self._collect(tree)
        supplied = set(RUNTIME_STATE) if imports_runtime(tree) else set()  # declared in runtime.sh
        return Outcome(bool(uses) or bool(declared), self._undeclared(uses, declared, supplied))

    @staticmethod
    def _collect(tree: Outline) -> tuple:
        """Where arrays are declared, by scope, and every place one is used or filled."""
        declared: dict[str, list[tuple[int, int, set[str]]]] = {}
        uses: list[tuple[Node, str, int, int]] = []
        for node in tree.walk():
            if node.kind != "simple":
                continue
            scope = enclosing_function(node) or ""
            for name in declared_as_array(node):
                declared.setdefault(scope, []).append((node.line, node.col, {name}))
            uses += Arr003._uses_in(node)
        return declared, uses

    @staticmethod
    def _uses_in(node: Node) -> list:
        uses = []
        if command_name(node) not in DECLARERS or not declared_as_array(node):
            uses += [(node, assigned_name(w), w.line, w.col) for w in array_words(node)]
        if command_name(node) in ("mapfile", "readarray"):
            target = mapfile_target(node)
            if target is not None:
                uses.append((node, literal(target), target.line, target.col))
        return uses

    @staticmethod
    def _undeclared(uses: list, declared: dict, supplied: set) -> list[Finding]:
        found = []
        for node, name, line, col in uses:
            if name in supplied:
                continue
            if not Arr003._declared_before(declared, enclosing_function(node) or "", name, (line, col)):
                found.append(Finding(line, col, f"`{name}` is an array but is not declared with `-a` or `-A`"))
        return found

    @staticmethod
    def _declared_before(declared: dict, scope: str, name: str, at: tuple) -> bool:
        """Whether `name` is declared as an array earlier, in its own function or at the top level."""
        return any(name in d[2] and (d[0], d[1]) < at for s in {scope, ""} for d in declared.get(s, []))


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
            if not (array_words(node) or declared_as_array(node)):
                continue
            outcome.applicable = True
            finding = self._finding(node)
            if finding is not None:
                outcome.findings.append(finding)
        return outcome

    @staticmethod
    def _finding(node: Node) -> Optional[Finding]:
        command = command_name(node)
        if enclosing_function(node) is not None:
            if command in ("declare", "typeset", "readonly", "export"):
                return Finding(node.line, node.col, f"an array inside a function is `local -a`, not `{command}`")
            return None
        names = declared_as_array(node) or {assigned_name(w) for w in array_words(node)}
        return Arr004._top_level_finding(node, command, names)

    @staticmethod
    def _top_level_finding(node: Node, command: str, names: set) -> Optional[Finding]:
        """A top-level array is `readonly -a`; CLEANUP_PATHS is exempt."""
        names = {n for n in names if n != "CLEANUP_PATHS"}
        if names and not (command == "readonly" and declared_as_array(node)):
            return Finding(node.line, node.col, "a top-level array is a constant: `readonly -a NAME=(...)`")
        return None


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
