"""CFG: configuration (CFG-001 to CFG-008)."""
from __future__ import annotations

import re
from typing import Optional

from ..blocks import functions, is_config_load
from ..commands import calls, command_name, literal
from ..config import Thresholds
from ..environment import IMPORT, imports
from ..libraries import is_import, is_runtime_path
from ..outline import Node, Outline, Word
from ..sources import SourceFile
from ..statements import (assigned_name, assignment_words, expansions, 
                          iter_parts, param_name, words_of)
from ..tables import bash_provided, secret_like
from .base import Finding, Outcome, Rule, TreeRule

DEFAULT_OF = re.compile(r"^\$\{[A-Za-z_][A-Za-z0-9_]*:?[-=+?](.*)\}$", re.S)
ALLOWED_HOSTS = ("localhost", "127.0.0.1", "::1")
ALLOWED_PATHS = ("/dev/null", "/dev/stdin", "/dev/stdout", "/dev/stderr", "/tmp")
INTEGER_SUFFIXES = ("_days", "_count", "_seconds", "_port", "_size", "_limit", "_max", "_min", "_percent")


def value_of(word: Word) -> str:
    """The text of an assignment word after the `=`."""
    return word.text.split("=", 1)[1] if "=" in word.text else ""


def literal_defaults(word: Word) -> list[str]:
    """The fixed text a value can take: the whole value when it has no expansion, and the default of each
    `${name:-default}` that is plain text."""
    out = []
    static = word.static_value()
    if static is not None:
        out.append(static.split("=", 1)[1] if "=" in static else static)
    for p in iter_parts(word.parts):
        if p.kind == "param":
            m = DEFAULT_OF.match(p.text)
            if m and "$" not in m.group(1) and "`" not in m.group(1):
                out.append(m.group(1))
    return out


def targets_in(node: Node) -> set[str]:
    """Names a statement sets other than by `name=value`: loop variables, `local`/`declare` names and the targets
    of `read`, `mapfile` and `getopts`."""
    names: set[str] = set()
    for sub in node.walk():
        if sub.kind in ("for", "select") and sub.var:
            names.add(sub.var)
        if sub.kind != "simple":
            continue
        cmd = command_name(sub)
        if cmd in ("local", "declare", "typeset", "readonly"):
            for w in sub.words_[1:]:
                t = literal(w)
                if t and not t.startswith("-"):
                    names.add(t.split("=", 1)[0])
        elif cmd in ("read", "mapfile", "readarray", "getopts"):
            for w in sub.words_[1:]:
                t = literal(w)
                if t and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", t):
                    names.add(t)
    return names


def top_level_declared(source: SourceFile) -> set[str]:
    """Names assigned or declared outside every function."""
    names: set[str] = set()

    def visit(node: Node) -> None:
        if node.kind == "function":
            return
        for w in assignment_words(node):
            names.add(assigned_name(w))
        for child in node.children():
            visit(child)
        for statements in node.substitutions():
            for inner in statements:
                visit(inner)

    for node in source.outline.script.body:
        visit(node)
    return names | targets_in_top_level(source)


def targets_in_top_level(source: SourceFile) -> set[str]:
    names: set[str] = set()
    for node in source.outline.script.body:
        if node.kind != "function":
            names |= targets_in(node)
    return names


class Cfg001(TreeRule):
    """No literal value assigned to a secret-like name."""

    id = "BSH-CFG-001"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            for word in assignment_words(node):
                name = assigned_name(word)
                if not secret_like(name):
                    continue
                outcome.applicable = True
                if any(v != "" for v in literal_defaults(word)):
                    outcome.findings.append(Finding(word.line, word.col, f"`{name}` is given a literal value"))
        return outcome


class Cfg002(Rule):
    """Environment values are imported in one block at the top as `readonly NAME="${NAME:-default}"`."""

    id = "BSH-CFG-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Walk the top-level statements in order and report any read of an environment value that is not declared
        earlier or imported by this statement. Also reports an import whose default is not a literal or another
        environment value."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        declared: set[str] = set()
        for node in tree.script.body:
            if node.kind == "function":
                declared.add(node.name)
                continue
            allowed = set(targets_in(node))
            if any(n is node for n, _, _ in imports(source)):
                allowed |= {param_name(p) for p in expansions(node.words_[1])}
                default = IMPORT.match(node.words_[1].text).group(3)
                if "$" in default and not re.fullmatch(r"\$\{[A-Za-z_][A-Za-z0-9_]*(:-[^$`]*)?\}", default):
                    findings.append(Finding(node.words_[1].line, node.words_[1].col,
                                            "the default of an imported value is a literal or another environment value"))
            for sub in node.walk():
                if self._config_line(sub):
                    continue
                for w in sub.words():
                    for part in expansions(w):
                        name = param_name(part)
                        if name and name not in declared and name not in allowed and not bash_provided(name):
                            findings.append(Finding(part.line, part.col,
                                                    f"`{name}` is read from the environment outside the import block"))
            for sub in node.walk():
                for w in assignment_words(sub):
                    declared.add(assigned_name(w))
            declared |= allowed
        return Outcome(True, findings)

    @staticmethod
    def _config_line(node: Node) -> bool:
        return node.kind == "simple" and words_of(node) in (["source", '"${CONFIG_FILE}"'], [".", '"${CONFIG_FILE}"']) \
            or node.kind == "test"


URL = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*://([^\s/:@\"']*@)?(\[[0-9a-fA-F:]+\]|[^\s/:\"']*)")
IPV4 = re.compile(r"(?<![\w.])((?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3})(?![\w.])")
TLDS = ("com", "net", "org", "io", "dev", "app", "cloud", "co", "uk", "de", "fr", "eu", "us", "gov", "edu", "int",
        "local", "internal", "lan", "corp", "info", "biz", "ai", "me")
HOSTNAME = re.compile(r"^(?:[\w.\-]+@)?((?:[a-z0-9\-]+\.)+(?:%s))(?::\d+)?(?:/.*)?$" % "|".join(TLDS), re.I)


class Cfg003(TreeRule):
    """No literal URL, IP address or hostname in a constant or an argument (a risky rule)."""

    id = "BSH-CFG-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "function":
                continue
            for word in node.words():
                outcome.applicable = True
                what = self.address_in(word)
                if what:
                    outcome.findings.append(Finding(word.line, word.col, f"`{what}` is written into the script; pass it in"))
        return outcome

    @staticmethod
    def address_in(word: Word) -> Optional[str]:
        texts = [p.text for p in iter_parts(word.parts) if p.kind in ("lit", "sq")]
        for text in texts:
            for m in URL.finditer(text):
                host = m.group(2).strip("[]")
                if host not in ALLOWED_HOSTS:
                    return m.group(0)
            for m in IPV4.finditer(text):
                if m.group(1) not in ALLOWED_HOSTS:
                    return m.group(1)
        static = word.static_value()
        if static is not None:
            m = HOSTNAME.match(static)
            if m and m.group(1).lower() not in ALLOWED_HOSTS:
                return m.group(1)
        return None


class Cfg004(TreeRule):
    """No absolute path literal assigned to a constant (a risky rule). A constant is made by `readonly`,
    by `declare -r` or `typeset -r`, or by `name=value` followed later by `readonly name`."""

    id = "BSH-CFG-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Check the value of every constant: a `readonly`, `declare -r` or `typeset -r` assignment, or a plain
        assignment that a later `readonly name` makes constant. Each value must be wholly literal."""
        outcome = Outcome()
        assigned = {}  # name -> its plain assignment word so far, for `name=value` then `readonly name`
        for node in tree.walk():
            if node.kind != "simple":
                continue
            words = words_of(node)
            if self._declares_constant(words):
                for word in assignment_words(node):
                    outcome.applicable = True
                    self._check_word(word, outcome)
                for word in node.words_[1:]:
                    if words[0] == "readonly" and not assigned_name(word) and word.text in assigned:
                        outcome.applicable = True
                        self._check_word(assigned[word.text], outcome)
            else:
                for word in node.assigns:
                    if assigned_name(word):
                        assigned[assigned_name(word)] = word
        return outcome

    @staticmethod
    def _declares_constant(words: list[str]) -> bool:
        if not words:
            return False
        if words[0] == "readonly":
            return True
        return words[0] in ("declare", "typeset") and any(
            w.startswith("-") and not w.startswith("--") and "r" in w for w in words[1:])

    @staticmethod
    def _check_word(word: Word, outcome: Outcome) -> None:
        for text in literal_defaults(word):
            if text.startswith("/") and text not in ALLOWED_PATHS:
                outcome.findings.append(Finding(word.line, word.col,
                                                f"`{assigned_name(word)}` is the fixed path `{text}`"))
                break


class Cfg005(TreeRule):
    """Inside functions, environment variables are not read directly (definition 13)."""

    id = "BSH-CFG-005"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """In each function, report a read of a variable that the function does not set, that is not declared at
        the top level, and that Bash does not provide. Duplicate findings are removed."""
        top = top_level_declared(source)
        if is_runtime_path(source.path):
            top = top | {"SCRIPT_NAME"}  # the importing script declares it (decision 023)
        outcome = Outcome()
        for fn in (n for n in tree.walk() if n.kind == "function"):
            outcome.applicable = True
            mine = self.names_in(fn)
            for node in fn.walk():
                words = list(node.words()) + [Word(r.heredoc["parts"], 0, 0, "", r.line, r.col)
                                              for r in node.redirs if r.heredoc is not None and r.heredoc.get("parts")]
                for w in words:
                    for part in expansions(w):
                        name = param_name(part)
                        if name and name not in mine and name not in top and not bash_provided(name):
                            outcome.findings.append(Finding(part.line, part.col,
                                                            f"`{name}` is read from the environment inside `{fn.name}`"))
        outcome.findings = sorted(set((f.line, f.column, f.detail) for f in outcome.findings))
        outcome.findings = [Finding(*t) for t in outcome.findings]
        return outcome

    @staticmethod
    def names_in(fn: Node) -> set[str]:
        """Names a function sets itself: declared, assigned, or loop and read targets."""
        names = set(targets_in(fn))
        for node in fn.walk():
            for w in assignment_words(node):
                names.add(assigned_name(w))
        return names


class Cfg006(TreeRule):
    """A numeric value is checked against an integer pattern before first use (definition 14; a risky rule)."""

    id = "BSH-CFG-006"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        fns = functions(source)
        outcome = Outcome()
        under: dict[int, list[Node]] = {}  # the nodes under a scope, listed once for all the names checked against it
        for node, name, _ in imports(source):
            if name.lower().endswith(INTEGER_SUFFIXES):
                outcome.applicable = True
                self._obligation(outcome, name, fns.get("check_environment"), tree.script, node, under)
        for fn in fns.values():
            for name, assignment in self._option_values(fn):
                outcome.applicable = True
                self._obligation(outcome, name, fn, fn, assignment, under)
        return outcome

    @staticmethod
    def _under(scope: Node, under: dict) -> list:
        if id(scope) not in under:
            under[id(scope)] = list(scope.walk())
        return under[id(scope)]

    def _obligation(self, outcome: Outcome, name: str, home: Optional[Node], uses_in: Node, where: Node,
                    under: dict) -> None:
        uses = self._uses(self._under(uses_in, under), name, where)
        if not uses:
            return
        check = self._first_check(self._under(home, under), name) if home is not None else None
        if check is None:
            outcome.findings.append(Finding(uses[0][0], uses[0][1], f"`{name}` is used but never checked to be a whole number"))
            return
        early = [u for u in uses if home.line <= u[0] <= home.end_line and u[0] < check]
        if early:
            outcome.findings.append(Finding(early[0][0], early[0][1], f"`{name}` is used before it is checked to be a whole number"))

    @staticmethod
    def _option_values(fn: Node):
        """The (name, statement) pairs where an option branch of an argument `case` assigns `$2` to a variable
        whose name ends like a number (`DAYS`, `COUNT`...)."""
        out = []
        for node in fn.walk():
            if node.kind != "case":
                continue
            for branch in node.branches:
                if not any(p.text.startswith("-") for p in branch.patterns):
                    continue
                for stmt in branch.body:
                    for sub in stmt.walk():
                        for w in assignment_words(sub):
                            name = assigned_name(w)
                            if name.lower().endswith(INTEGER_SUFFIXES) and re.search(r"\$\{?2\b", w.text):
                                out.append((name, sub))
        return out

    @staticmethod
    def _first_check(nodes: list, name: str) -> Optional[int]:
        """The first line where `name` is checked as an integer, by `require_integer` or by `[[ ... =~
        ${INTEGER_PATTERN} ]]`, or None if it never is. `nodes` are the nodes under the place it must be checked."""
        lines = []
        for node in nodes:
            if node.kind == "simple" and command_name(node) == "require_integer" and len(node.words_) > 2 \
                    and any(param_name(p) == name for p in expansions(node.words_[2])):
                lines.append(node.line)
            if node.kind == "test":
                text = " ".join(getattr(i, "text", "") for i in node.items)
                if "=~" in text and re.search(r"\$\{?%s\b" % re.escape(name), text) and "INTEGER_PATTERN" in text:
                    lines.append(node.line)
        return min(lines) if lines else None

    @staticmethod
    def _uses(nodes: list, name: str, skip: Node):
        """Positions, in order, where the value is passed to a command or used in arithmetic, among the nodes under
        the place it is used."""
        found = []
        for node in nodes:
            if node is skip or (node.kind == "simple" and command_name(node) in (
                    "require_integer", "local", "declare", "typeset", "readonly", "export")):
                continue
            if node.kind == "simple":
                found += Cfg006._arithmetic_assignment_uses(node, name)
            for w in Cfg006._words_to_search(node):
                found += Cfg006._uses_in_word(node, w, name)
        return sorted(found)

    @staticmethod
    def _words_to_search(node: Node):
        """The words of a command's arguments, or the text of an `(( ))`, as one word."""
        if node.kind == "simple":
            return node.words_[1:]
        if node.kind == "arith":
            return [Word(node.parts, 0, 0, node.text, node.line, node.col)]
        return []

    @staticmethod
    def _arithmetic_assignment_uses(node: Node, name: str):
        """`x=$(( n + 1 ))` is arithmetic and a use; `x="${n}"` is a copy and is not."""
        found = []
        for w in node.assigns:
            for p in w.parts:
                m = p.kind == "arith" and re.search(r"(?<![\w])%s\b" % re.escape(name), p.text)
                if m:
                    found.append((p.line or node.line, (p.col or node.col) + len(p.text[:m.start()].encode("utf-8"))))
        return found

    @staticmethod
    def _uses_in_word(node: Node, word: Word, name: str):
        """Positions of `$name`, `${name}` and a bare `name` inside arithmetic, within one word."""
        found = []
        for p in iter_parts(word.parts):
            in_arith = (node.kind == "arith" and p.kind == "lit") or p.kind == "arith"
            bare = in_arith and re.search(r"(?<![\w${])%s\b" % re.escape(name), p.text)
            if p.kind == "param" and param_name(p) == name:
                found.append((p.line or node.line, p.col or node.col))
            elif bare:
                before = p.text[:bare.start()]
                line = (p.line or node.line) + before.count("\n")
                col = len(before.rsplit("\n", 1)[-1].encode("utf-8")) + ((p.col or node.col) if "\n" not in before else 1)
                found.append((line, col))
        return found


class Cfg007(TreeRule):
    """Every required environment value is checked in `check_environment`, which `main` calls."""

    id = "BSH-CFG-007"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Every required import (one with no default) must be checked by `check_environment`, and `main` must call
        it, after the arguments are read."""
        fns = functions(source)
        required = [(n, name) for n, name, default in imports(source) if default == "" and name != "CONFIG_FILE"]
        checker = fns.get("check_environment")
        if not required and checker is None:
            return Outcome()
        findings = []
        for node, name in required:
            if checker is None or not self._checks(checker, name):
                findings.append(Finding(node.line, node.col, f"`{name}` is required but `check_environment` does not check it"))
        main = fns.get("main")
        if main is not None and (required or checker is not None):
            calls_at = [n for n in calls(main) if command_name(n) == "check_environment"]
            loop = next((n for n in main.walk() if n.kind in ("while", "until")), None)
            if not calls_at:
                findings.append(Finding(main.line, main.col, "`main` does not call `check_environment`"))
            elif loop is not None and (calls_at[0].line, calls_at[0].col) < (loop.line, loop.col):
                findings.append(Finding(calls_at[0].line, calls_at[0].col,
                                        "`check_environment` is called before the arguments are read"))
        return Outcome(True, findings)

    @staticmethod
    def _checks(checker: Node, name: str) -> bool:
        tested = any(n.kind == "test" and [getattr(i, "text", "") for i in n.items] == ["-z", '"${%s}"' % name]
                     for n in checker.walk())
        died = any(n.kind == "simple" and len(n.words_) == 3 and command_name(n) == "die"
                   and n.words_[1].text == "2" and n.words_[2].static_value() == f"{name} must be set"
                   for n in checker.walk())
        return tested and died


class Cfg008(TreeRule):
    """A configuration file is read by the two canonical lines, before the other imports."""

    id = "BSH-CFG-008"
    DECLARATION = ["readonly", 'CONFIG_FILE="${CONFIG_FILE:-}"']

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        body = tree.script.body
        readers = [n for n in tree.walk() if n.kind == "simple" and command_name(n) in ("source", ".")
                   and not is_import(n)]  # a correct library import is LIB-001's
        declared = next((i for i, n in enumerate(body) if n.kind == "simple" and "CONFIG_FILE" in " ".join(
            assigned_name(w) or "" for w in assignment_words(n))), None)
        if not readers and declared is None:
            return Outcome()
        findings = []
        if declared is None:
            r = readers[0]
            findings.append(Finding(r.line, r.col, "a configuration file is read but CONFIG_FILE is not declared"))
        else:
            findings += self._declaration_findings(source, body, declared)
        findings += self._stray_readers(body, declared, readers)
        return Outcome(True, findings)

    def _declaration_findings(self, source: SourceFile, body, declared: int) -> list[Finding]:
        """What is wrong with the `CONFIG_FILE` declaration, the line after it, and where it sits among the imports."""
        findings = []
        node = body[declared]
        if words_of(node) != self.DECLARATION or node.assigns:
            findings.append(Finding(node.line, node.col, 'CONFIG_FILE is not declared as `readonly CONFIG_FILE="${CONFIG_FILE:-}"`'))
        following = body[declared + 1] if declared + 1 < len(body) else None
        if following is None or not is_config_load(source, following):
            where = following or node
            findings.append(Finding(where.line, where.col, "the configuration file line does not follow CONFIG_FILE"))
        if [n for n, name, _ in imports(source) if name != "CONFIG_FILE" and n.line < node.line]:
            findings.append(Finding(node.line, node.col, "CONFIG_FILE comes after other imported values"))
        return findings

    @staticmethod
    def _stray_readers(body, declared: Optional[int], readers) -> list[Finding]:
        """A `source` of the configuration file anywhere but the canonical line."""
        canonical = {id(n) for n in body[declared + 1].walk()} if declared is not None and declared + 1 < len(body) else set()
        return [Finding(r.line, r.col, "a configuration file is read outside the canonical line")
                for r in readers if id(r) not in canonical]
