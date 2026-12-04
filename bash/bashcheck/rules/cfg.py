# python-kind: library
"""CFG: configuration (CFG-001 to CFG-008)."""
from __future__ import annotations

__all__ = [
    "ALLOWED_HOSTS",
    "ALLOWED_PATHS",
    "Cfg001",
    "Cfg002",
    "Cfg003",
    "Cfg004",
    "Cfg005",
    "Cfg006",
    "Cfg007",
    "Cfg008",
    "DECLARERS",
    "DEFAULT_OF",
    "HOSTNAME",
    "INTEGER_SUFFIXES",
    "IPV4",
    "NAME",
    "READERS",
    "TLDS",
    "URL",
    "literal_defaults",
    "targets_in",
    "targets_in_top_level",
    "top_level_declared",
]

import re
from typing import NamedTuple

from bashcheck.blocks import functions, is_config_load
from bashcheck.commands import calls, command_name, literal
from bashcheck.config import Thresholds
from bashcheck.environment import IMPORT, imports
from bashcheck.libraries import is_import, is_runtime_path
from bashcheck.outline import CaseBranch, Node, Outline, Part, Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    expansions,
    iter_parts,
    param_name,
    words_of,
)
from bashcheck.tables import bash_provided, secret_like

_DEFAULT_GROUP = 3
_DIE_WORDS = 3

_PLAIN_DEFAULT = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*(:-[^$`]*)?\}")

_SECOND_PARAMETER = re.compile(r"\$\{?2\b")

_EQUALS = "="
_DASH = "-"
_LOCAL = "local"
_DECLARE = "declare"
_TYPESET = "typeset"
_NEWLINE = "\n"
_TEST = "test"
_CHECKER = "check_environment"
_CONFIG_FILE = "CONFIG_FILE"

_ARITH = "arith"
_FUNCTION = "function"
_READONLY = "readonly"
_SIMPLE = "simple"

DEFAULT_OF = re.compile(
    r"""
    ^\$\{[A-Za-z_][A-Za-z0-9_]*    # `${name`
    :?[-=+?]                       # the operator that takes a default
    (.*)                           # the default
    \}$
    """,
    re.VERBOSE | re.S,
)
ALLOWED_HOSTS = ("localhost", "127.0.0.1", "::1")
ALLOWED_PATHS = (
    "/dev/null",
    "/dev/stdin",
    "/dev/stdout",
    "/dev/stderr",
    "/tmp",
)
INTEGER_SUFFIXES = (
    "_days",
    "_count",
    "_seconds",
    "_port",
    "_size",
    "_limit",
    "_max",
    "_min",
    "_percent",
)


def literal_defaults(word: Word) -> list[str]:
    """The fixed text a value can take.

    The fixed text a value can take: the whole value when it has no
    expansion, and the default of each `${name:-default}` that is plain
    text.

    Args:
        word: The word.

    Returns:
        The whole value when it has no expansion, and each plain
        default.
    """
    out = []
    static = word.static_value()
    if static is not None:
        out.append(
            static.split(_EQUALS, 1)[1] if _EQUALS in static else static
        )
    for part in iter_parts(word.parts):
        if part.kind == "param":
            match = DEFAULT_OF.match(part.text)
            if (
                match
                and "$" not in match.group(1)
                and "`" not in match.group(1)
            ):
                out.append(match.group(1))
    return out


def targets_in(node: Node) -> set[str]:
    """Names a statement sets other than by `name=value`.

    Names a statement sets other than by `name=value`: loop variables,
    `local`/`declare` names and the targets of `read`, `mapfile` and
    `getopts`.

    Args:
        node: The statement.

    Returns:
        Loop variables, declared names and the targets of reads.
    """
    names: set[str] = set()
    for sub in node.walk():
        if sub.kind in ("for", "select") and sub.var:
            names.add(sub.var)
        if sub.kind == _SIMPLE:
            names |= _command_targets(sub)
    return names


DECLARERS = (_LOCAL, _DECLARE, _TYPESET, _READONLY)
READERS = ("read", "mapfile", "readarray", "getopts")
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _command_targets(sub: Node) -> set[str]:
    """The names one simple command sets.

    The names one simple command sets: what `local`/`declare` declare,
    or what `read`/`mapfile`/`getopts` fill.

    Args:
        sub: The simple command.

    Returns:
        The names it declares or fills.
    """
    cmd = command_name(sub)
    if cmd in DECLARERS:
        return _declared_names(sub)
    if cmd in READERS:
        return _read_names(sub)
    return set()


def _declared_names(sub: Node) -> set[str]:
    texts = [literal(word) for word in sub.words_[1:]]
    return {
        text.split(_EQUALS, 1)[0]
        for text in texts
        if text and not text.startswith(_DASH)
    }


def _read_names(sub: Node) -> set[str]:
    texts = [literal(word) for word in sub.words_[1:]]
    return {text for text in texts if text and NAME.fullmatch(text)}


def top_level_declared(source: SourceFile) -> set[str]:
    """Names assigned or declared outside every function.

    Names assigned or declared outside every function.

    Args:
        source: The file being judged.

    Returns:
        The names.
    """
    names: set[str] = set()

    def visit(node: Node) -> None:
        if node.kind == _FUNCTION:
            return
        for word in assignment_words(node):
            names.add(assigned_name(word))
        for child in node.children():
            visit(child)
        for statements in node.substitutions():
            for inner in statements:
                visit(inner)

    for node in source.outline.script.body:
        visit(node)
    return names | targets_in_top_level(source)


def targets_in_top_level(source: SourceFile) -> set[str]:
    """Names the top-level statements set other than by `name=value`.

    Args:
        source: The file being judged.

    Returns:
        The names.
    """
    names: set[str] = set()
    for node in source.outline.script.body:
        if node.kind != _FUNCTION:
            names |= targets_in(node)
    return names


class Cfg001(TreeRule):
    """No literal value assigned to a secret-like name."""

    rule_id = "BSH-CFG-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            for word in assignment_words(node):
                name = assigned_name(word)
                if not secret_like(name):
                    continue
                outcome.applicable = True
                if any(value != "" for value in literal_defaults(word)):
                    outcome.findings.append(
                        Finding(
                            word.line,
                            word.col,
                            f"`{name}` is given a literal value",
                        )
                    )
        return outcome


def _is_import(source: SourceFile, node: Node) -> bool:
    return any(imported is node for imported, _, _ in imports(source))


def _assigned_under(node: Node) -> set[str]:
    names: set[str] = set()
    for sub in node.walk():
        names |= {assigned_name(word) for word in assignment_words(sub)}
    return names


def _default_findings(node: Node) -> list[Finding]:
    """An import whose default is not allowed.

    An import whose default is neither a literal nor another environment
    value.

    Args:
        node: The import statement.

    Returns:
        The findings for this statement.
    """
    default = IMPORT.match(node.words_[1].text).group(_DEFAULT_GROUP)
    if "$" in default and not _PLAIN_DEFAULT.fullmatch(default):
        return [
            Finding(
                node.words_[1].line,
                node.words_[1].col,
                "the default of an imported value is a literal or "
                "another environment value",
            )
        ]
    return []


def _config_line(node: Node) -> bool:
    return (
        node.kind == _SIMPLE
        and words_of(node)
        in (["source", '"${CONFIG_FILE}"'], [".", '"${CONFIG_FILE}"'])
        or node.kind == _TEST
    )


class Cfg002(Rule):
    """Environment values are imported in one block at the top.

    Environment values are imported in one block at the top as `readonly
    NAME="${NAME:-default}"`.
    """

    rule_id = "BSH-CFG-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-CFG-002.

        Walk the top-level statements in order and report any read of an
        environment value that is not declared earlier or imported by
        this statement. Also reports an import whose default is not a
        literal or another environment value.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        declared: set[str] = set()
        for node in tree.script.body:
            if node.kind == _FUNCTION:
                declared.add(node.name)
                continue
            allowed = set(targets_in(node))
            if _is_import(source, node):
                allowed |= {
                    param_name(part) for part in expansions(node.words_[1])
                }
                findings += _default_findings(node)
            findings += self._environment_reads(node, declared | allowed)
            declared |= _assigned_under(node) | allowed
        return Outcome(True, findings)

    def _environment_reads(self, node: Node, known: set[str]) -> list[Finding]:
        """Report unknown environment reads under a statement.

        Each read, under one top-level statement, of a value that is not
        known and that Bash does not provide.

        Args:
            node: The top-level statement.
            known: The names that are declared or provided so far.

        Returns:
            A finding for each such read.
        """

        findings = []
        for sub in node.walk():
            if not _config_line(sub):
                findings += _unknown_reads(sub, known)
        return findings


def _unknown_reads(node: Node, known: set[str]) -> list[Finding]:
    """The reads in one statement's words of values nothing supplies.

    Args:
        node: The statement.
        known: The names that are declared or provided.

    Returns:
        The findings.
    """
    findings = []
    for word in node.words():
        for part in expansions(word):
            name = param_name(part)
            if name and name not in known and not bash_provided(name):
                findings.append(
                    Finding(
                        part.line,
                        part.col,
                        f"`{name}` is read from the environment outside "
                        "the import block",
                    )
                )
    return findings


URL = re.compile(
    r"""
    [A-Za-z][A-Za-z0-9+.\-]*://             # the scheme
    ([^\s/:@"']*@)?                         # the user
    (\[[0-9a-fA-F:]+\]|[^\s/:"']*)          # the host
    """,
    re.VERBOSE,
)
IPV4 = re.compile(
    r"""
    (?<![\w.])
    (
        (?:25[0-5]|2[0-4]\d|1?\d?\d)                # the first number
        (?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}       # and three more
    )
    (?![\w.])
    """,
    re.VERBOSE,
)
TLDS = (
    "com",
    "net",
    "org",
    "io",
    "dev",
    "app",
    "cloud",
    "co",
    "uk",
    "de",
    "fr",
    "eu",
    "us",
    "gov",
    "edu",
    "int",
    _LOCAL,
    "internal",
    "lan",
    "corp",
    "info",
    "biz",
    "ai",
    "me",
)
HOSTNAME = re.compile(
    r"^(?:[\w.\-]+@)?((?:[a-z0-9\-]+\.)+(?:"
    rf"{'|'.join(TLDS)}"
    r"))(?::\d+)?(?:/.*)?$",
    re.I,
)


def _address_in_text(text: str) -> str | None:
    """The first non-local URL or IPv4 address in literal text.

    The first URL or IPv4 address in a piece of literal text whose host
    is not a local one.

    Args:
        text: The text.

    Returns:
        The address, or None.
    """
    for match in URL.finditer(text):
        if match.group(2).strip("[]") not in ALLOWED_HOSTS:
            return match.group(0)
    for match in IPV4.finditer(text):
        if match.group(1) not in ALLOWED_HOSTS:
            return match.group(1)
    return None


def _hostname(word: Word) -> str | None:
    """The non-local hostname that a literal word is.

    The hostname that a wholly literal word is, unless it is a local
    one.

    Args:
        word: The word.

    Returns:
        The hostname, or None.
    """
    static = word.static_value()
    if static is not None:
        match = HOSTNAME.match(static)
        if match and match.group(1).lower() not in ALLOWED_HOSTS:
            return match.group(1)
    return None


class Cfg003(TreeRule):
    """No literal URL, IP address or hostname (a risky rule).

    No literal URL, IP address or hostname in a constant or an argument
    (a risky rule).
    """

    rule_id = "BSH-CFG-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == _FUNCTION:
                continue
            for word in node.words():
                outcome.applicable = True
                what = _address_in_word(word)
                if what:
                    outcome.findings.append(
                        Finding(
                            word.line,
                            word.col,
                            f"`{what}` is written into the script; pass it in",
                        )
                    )
        return outcome


def _address_in_word(word: Word) -> str | None:
    """The first non-local address that a word holds.

    Args:
        word: The word.

    Returns:
        The address or hostname, or None.
    """
    texts = [
        part.text
        for part in iter_parts(word.parts)
        if part.kind in ("lit", "sq")
    ]
    for text in texts:
        found = _address_in_text(text)
        if found:
            return found
    return _hostname(word)


def _constant_values(
    node: Node, words: list[str], assigned: dict[str, Word]
) -> list[Word]:
    """The words that hold a constant's value.

    The words that hold a constant's value: its own assignments, then
    for `readonly name` the earlier `name=value`.

    Args:
        node: The statement that makes the constant.
        words: Its assignment words.
        assigned: The earlier plain assignments, by name.

    Returns:
        The words that hold the value.
    """
    return list(assignment_words(node)) + [
        assigned[word.text]
        for word in node.words_[1:]
        if words[0] == _READONLY
        and not assigned_name(word)
        and word.text in assigned
    ]


def _declares_constant(words: list[str]) -> bool:
    if not words:
        return False
    if words[0] == _READONLY:
        return True
    return words[0] in (_DECLARE, _TYPESET) and any(
        word.startswith(_DASH) and not word.startswith("--") and "r" in word
        for word in words[1:]
    )


def _check_word(word: Word, outcome: Outcome) -> None:
    for text in literal_defaults(word):
        if text.startswith("/") and text not in ALLOWED_PATHS:
            outcome.findings.append(
                Finding(
                    word.line,
                    word.col,
                    f"`{assigned_name(word)}` is the fixed path `{text}`",
                )
            )
            break


class Cfg004(TreeRule):
    """No absolute path literal assigned to a constant (a risky rule).

    No absolute path literal assigned to a constant (a risky rule). A
    constant is made by `readonly`, by `declare -r` or `typeset -r`, or
    by `name=value` followed later by `readonly name`.
    """

    rule_id = "BSH-CFG-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-004.

        Check the value of every constant: a `readonly`, `declare -r` or
        `typeset -r` assignment, or a plain assignment that a later
        `readonly name` makes constant. Each value must be wholly
        literal.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        # name -> its plain assignment word so far, for `name=value`
        # then `readonly name`
        assigned = {}
        for node in tree.walk():
            if node.kind != _SIMPLE:
                continue
            words = words_of(node)
            if not _declares_constant(words):
                for word in node.assigns:
                    assigned[assigned_name(word)] = word
                continue
            for word in _constant_values(node, words, assigned):
                outcome.applicable = True
                _check_word(word, outcome)
        return outcome


def _reads_in(fn: Node, mine: set[str], top: set[str]) -> list[Finding]:
    """Report reads in a function of values nothing supplies.

    Each read, in one function, of a value it does not set, the top
    level does not declare, and Bash does not provide.

    Args:
        fn: The function statement.
        mine: The names the function sets itself.
        top: The names the top level declares.

    Returns:
        A finding for each such read.
    """

    findings = []
    for node in fn.walk():
        for word in _words_with_heredocs(node):
            findings += _reads_in_word(fn.name, word, mine | top)
    return findings


def _reads_in_word(
    function: str, word: Word, known: set[str]
) -> list[Finding]:
    """The reads in one word of a value that is not known.

    Args:
        function: The function's name.
        word: The word.
        known: The names the function or the top level supplies.

    Returns:
        The findings.
    """
    findings = []
    for part in expansions(word):
        name = param_name(part)
        if name and name not in known and not bash_provided(name):
            findings.append(
                Finding(
                    part.line,
                    part.col,
                    f"`{name}` is read from the environment inside "
                    f"`{function}`",
                )
            )
    return findings


def _words_with_heredocs(node: Node) -> list[Word]:
    """A node's words, with each here-document body as one more word.

    A node's words, and the body of each of its here-documents as one
    more word.

    Args:
        node: The statement.

    Returns:
        The words.
    """
    return list(node.words()) + [
        Word(
            redirect.heredoc["parts"],
            0,
            0,
            "",
            line=redirect.line,
            col=redirect.col,
        )
        for redirect in node.redirs
        if redirect.heredoc is not None and redirect.heredoc.get("parts")
    ]


class Cfg005(TreeRule):
    """Functions do not read environment variables directly.

    Inside functions, environment variables are not read directly
    (definition 13).
    """

    rule_id = "BSH-CFG-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-005.

        In each function, report a read of a variable that the function
        does not set, that is not declared at the top level, and that
        Bash does not provide. Duplicate findings are removed.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        top = top_level_declared(source)
        if is_runtime_path(source.path):
            top = top | {
                "SCRIPT_NAME"
            }  # the importing script declares it (decision 023)
        outcome = Outcome()
        for fn in (node for node in tree.walk() if node.kind == _FUNCTION):
            outcome.applicable = True
            outcome.findings += _reads_in(fn, _names_set_by(fn), top)
        outcome.findings = sorted(
            set(
                (finding.line, finding.column, finding.detail)
                for finding in outcome.findings
            )
        )
        outcome.findings = [Finding(*values) for values in outcome.findings]
        return outcome


def _names_set_by(fn: Node) -> set[str]:
    """Names a function sets itself.

    Names a function sets itself: declared, assigned, or loop and
    read targets.

    Args:
        fn: The function statement.

    Returns:
        The names it declares, assigns, loops over or reads.
    """
    names = set(targets_in(fn))
    for node in fn.walk():
        for word in assignment_words(node):
            names.add(assigned_name(word))
    return names


def _under(scope: Node, under: dict[int, list[Node]]) -> list[Node]:
    if id(scope) not in under:
        under[id(scope)] = list(scope.walk())
    return under[id(scope)]


def _option_values(fn: Node):
    """Find options that store `$2` under a numeric-looking name.

    The (name, statement) pairs where an option branch of an argument
    `case` assigns `$2` to a variable whose name ends like a number
    (`DAYS`, `COUNT`...).

    Args:
        fn: The function statement.

    Returns:
        The (name, statement) pairs.
    """
    out = []
    for node in fn.walk():
        if node.kind != "case":
            continue
        for branch in node.branches:
            if any(
                pattern.text.startswith(_DASH) for pattern in branch.patterns
            ):
                out += _numeric_assignments(branch)
    return out


def _numeric_assignments(branch: CaseBranch) -> list[tuple[str, Node]]:
    """The assignments in one case branch of `$2` to a numeric name.

    The (name, statement) pairs in one case branch that assign `$2` to a
    name that ends like a number.

    Args:
        branch: The case branch.

    Returns:
        The (name, statement) pairs.
    """

    out = []
    for stmt in branch.body:
        for sub in stmt.walk():
            out += [
                (assigned_name(word), sub)
                for word in assignment_words(sub)
                if _stores_a_number(word)
            ]
    return out


def _stores_a_number(word: Word) -> bool:
    """Whether an assignment stores `$2` under a numeric-looking name.

    Args:
        word: The assignment word.

    Returns:
        True when it does.
    """
    name = assigned_name(word).lower()
    return name.endswith(INTEGER_SUFFIXES) and bool(
        _SECOND_PARAMETER.search(word.text)
    )


def _requires_integer(node: Node, name: str) -> bool:
    return (
        node.kind == _SIMPLE
        and command_name(node) == "require_integer"
        and len(node.words_) > 2
        and any(
            param_name(part) == name for part in expansions(node.words_[2])
        )
    )


def _tested_as_integer(node: Node, name: str) -> bool:
    if node.kind != _TEST:
        return False
    text = " ".join(getattr(item, "text", "") for item in node.items)
    return (
        "=~" in text
        and bool(re.search(rf"\$\{{?{re.escape(name)}\b", text))
        and "INTEGER_PATTERN" in text
    )


def _uses(nodes: list[Node], name: str, skip: Node) -> list[tuple[int, int]]:
    """Where a value is passed to a command or used in arithmetic.

    Positions, in order, where the value is passed to a command or used
    in arithmetic, among the nodes under the place it is used.

    Args:
        nodes: The nodes under the place the value is used.
        name: The variable's name.
        skip: A statement to leave out.

    Returns:
        The positions, in order.
    """
    found = []
    for node in nodes:
        if node is skip or (
            node.kind == _SIMPLE
            and command_name(node)
            in (
                "require_integer",
                _LOCAL,
                _DECLARE,
                _TYPESET,
                _READONLY,
                "export",
            )
        ):
            continue
        if node.kind == _SIMPLE:
            found += _arithmetic_assignment_uses(node, name)
        for word in _words_to_search(node):
            found += _uses_in_word(node, word, name)
    return sorted(found)


def _words_to_search(node: Node):
    """The words of a command's arguments, or the text of an `(( ))`.

    The words of a command's arguments, or the text of an `(( ))`, as
    one word.

    Args:
        node: The statement.

    Returns:
        The words.
    """
    if node.kind == _SIMPLE:
        return node.words_[1:]
    if node.kind == _ARITH:
        return [
            Word(node.parts, 0, 0, node.text, line=node.line, col=node.col)
        ]
    return []


def _arithmetic_assignment_uses(node: Node, name: str):
    """Uses made by arithmetic in an assignment, not by a plain copy.

    `x=$(( n + 1 ))` is arithmetic and a use; `x="${n}"` is a copy and
    is not.

    Args:
        node: The statement.
        name: The variable's name.

    Returns:
        The positions of the uses.
    """
    found = []
    for word in node.assigns:
        for part in word.parts:
            match = part.kind == _ARITH and re.search(
                rf"(?<![\w]){re.escape(name)}\b", part.text
            )
            if match:
                found.append(
                    (
                        part.line or node.line,
                        (part.col or node.col)
                        + len(part.text[: match.start()].encode("utf-8")),
                    )
                )
    return found


def _uses_in_word(node: Node, word: Word, name: str):
    """Positions of a variable within one word.

    Positions of `$name`, `${name}` and a bare `name` inside arithmetic,
    within one word.

    Args:
        node: The statement.
        word: The word.
        name: The variable's name.

    Returns:
        The positions.
    """
    found = []
    for part in iter_parts(word.parts):
        found += _uses_in_part(node, part, name)
    return found


def _uses_in_part(node: Node, part: Part, name: str) -> list[tuple[int, int]]:
    """The position of a variable in one part of a word.

    The position of `name` in one part of a word: the part is `${name}`,
    or `name` sits bare in arithmetic.

    Args:
        node: The statement.
        part: The part of a word.
        name: The variable's name.

    Returns:
        The position in a list, or an empty list.
    """
    if part.kind == "param" and param_name(part) == name:
        return [(part.line or node.line, part.col or node.col)]
    bare = _in_arithmetic(node, part) and re.search(
        rf"(?<![\w${{]){re.escape(name)}\b", part.text
    )
    return (
        [_bare_position(node, part, part.text[: bare.start()])] if bare else []
    )


def _in_arithmetic(node: Node, part) -> bool:
    """Whether the part is arithmetic text.

    The part is arithmetic text: an `$(( ))`, or a literal inside an `((
    ))` command.

    Args:
        node: The statement holding the part.
        part: The part of a word.

    Returns:
        True when the part is arithmetic text.
    """
    return (node.kind == _ARITH and part.kind == "lit") or part.kind == _ARITH


def _bare_position(node: Node, part: Part, before: str) -> tuple[int, int]:
    """The position of the text after a marker inside a part.

    The line and column of the text that follows `before` inside a part.

    Args:
        node: The statement holding the part.
        part: The part of a word.
        before: The text just before the position.

    Returns:
        The (line, column).
    """
    line = (part.line or node.line) + before.count("\n")
    col = len(before.rsplit(_NEWLINE, 1)[-1].encode("utf-8")) + (
        (part.col or node.col) if _NEWLINE not in before else 1
    )
    return line, col


class _Obligation(NamedTuple):
    """A value that must be checked as a number.

    Attributes:
        name: The variable's name.
        home: The function that must check it, or None if it is missing.
        uses_in: The node under which it is used.
        where: The statement that supplies the value.
    """

    name: str
    home: Node | None
    uses_in: Node
    where: Node


def _obligations(source: SourceFile, tree: Outline) -> list[_Obligation]:
    """Each numeric value of the file: the imports, then the options.

    Args:
        source: The file being judged.
        tree: The parsed script.

    Returns:
        The values that must be checked.
    """
    fns = functions(source)
    owed = [
        _Obligation(name, fns.get(_CHECKER), tree.script, node)
        for node, name, _ in imports(source)
        if name.lower().endswith(INTEGER_SUFFIXES)
    ]
    for fn in fns.values():
        owed += [
            _Obligation(name, fn, fn, assignment)
            for name, assignment in _option_values(fn)
        ]
    return owed


def _unchecked_use(
    owed: _Obligation, uses: list[tuple[int, int]], check: int | None
) -> Finding | None:
    """What is wrong with the uses of a value, given its check.

    Args:
        owed: The value.
        uses: The positions of its uses, in order.
        check: The line of the first check, or None.

    Returns:
        The finding, or None.
    """
    if check is None:
        return Finding(
            uses[0][0],
            uses[0][1],
            f"`{owed.name}` is used but never checked to be a whole number",
        )
    early = [
        use
        for use in uses
        if owed.home.line <= use[0] <= owed.home.end_line and use[0] < check
    ]
    if not early:
        return None
    return Finding(
        early[0][0],
        early[0][1],
        f"`{owed.name}` is used before it is checked to be a whole number",
    )


class Cfg006(TreeRule):
    """A numeric value is checked as an integer before first use.

    A numeric value is checked against an integer pattern before first
    use (definition 14; a risky rule).
    """

    rule_id = "BSH-CFG-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        # the nodes under a scope, listed once for all the names checked
        # against it
        under: dict[int, list[Node]] = {}
        for owed in _obligations(source, tree):
            outcome.applicable = True
            uses = _uses(_under(owed.uses_in, under), owed.name, owed.where)
            if not uses:
                continue
            check = None
            if owed.home is not None:
                check = self._first_check(_under(owed.home, under), owed.name)
            finding = _unchecked_use(owed, uses, check)
            if finding is not None:
                outcome.findings.append(finding)
        return outcome

    @staticmethod
    def _first_check(nodes: list[Node], name: str) -> int | None:
        """The first line where a name is checked as an integer.

        The first line where `name` is checked as an integer, by
        `require_integer` or by `[[ ... =~ ${INTEGER_PATTERN} ]]`, or
        None if it never is. `nodes` are the nodes under the place it
        must be checked.

        Args:
            nodes: The nodes under the place it must be checked.
            name: The variable's name.

        Returns:
            The line, or None if it never is.
        """
        lines = [
            node.line
            for node in nodes
            if _requires_integer(node, name) or _tested_as_integer(node, name)
        ]
        return min(lines) if lines else None


def _required(source: SourceFile) -> list[tuple[Node, str]]:
    """The imports with no default, apart from CONFIG_FILE.

    The (statement, name) of each import with no default, apart from
    CONFIG_FILE.

    Args:
        source: The file being judged.

    Returns:
        The (statement, name) pairs.
    """
    return [
        (statement, name)
        for statement, name, default in imports(source)
        if default == "" and name != _CONFIG_FILE
    ]


def _unchecked(
    required: list[tuple[Node, str]], checker: Node | None
) -> list[Finding]:
    return [
        Finding(
            node.line,
            node.col,
            f"`{name}` is required but `check_environment` does not check it",
        )
        for node, name in required
        if checker is None or not _checks(checker, name)
    ]


def _main_findings(main: Node) -> list[Finding]:
    """Check how `main` calls `check_environment`.

    `main` must call `check_environment`, and not before its argument
    loop.

    Args:
        main: The `main` function.

    Returns:
        The findings about `main`.
    """
    calls_at = [node for node in calls(main) if command_name(node) == _CHECKER]
    loop = next(
        (node for node in main.walk() if node.kind in ("while", "until")), None
    )
    if not calls_at:
        return [
            Finding(
                main.line, main.col, "`main` does not call `check_environment`"
            )
        ]
    if loop is not None and (calls_at[0].line, calls_at[0].col) < (
        loop.line,
        loop.col,
    ):
        return [
            Finding(
                calls_at[0].line,
                calls_at[0].col,
                "`check_environment` is called before the arguments are read",
            )
        ]
    return []


def _checks(checker: Node, name: str) -> bool:
    return _tested(checker, name) and _dies(checker, name)


def _tested(checker: Node, name: str) -> bool:
    return any(
        node.kind == _TEST
        and [getattr(item, "text", "") for item in node.items]
        == ["-z", f'"${{{name}}}"']
        for node in checker.walk()
    )


def _dies(checker: Node, name: str) -> bool:
    return any(
        node.kind == _SIMPLE
        and len(node.words_) == _DIE_WORDS
        and command_name(node) == "die"
        and node.words_[1].text == "2"
        and node.words_[2].static_value() == f"{name} must be set"
        for node in checker.walk()
    )


class Cfg007(TreeRule):
    """Every required environment value is checked.

    Every required environment value is checked in `check_environment`,
    which `main` calls.
    """

    rule_id = "BSH-CFG-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-007.

        Every required import (one with no default) must be checked by
        `check_environment`, and `main` must call it, after the
        arguments are read.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        fns = functions(source)
        required = _required(source)
        checker = fns.get(_CHECKER)
        if not required and checker is None:
            return Outcome()
        findings = _unchecked(required, checker)
        main = fns.get("main")
        if main is not None and (required or checker is not None):
            findings += _main_findings(main)
        return Outcome(True, findings)


def _readers(tree: Outline) -> list[Node]:
    """Every `source` or `.` that is not a correct library import.

    Every `source` or `.` that is not a correct library import (that is
    LIB-001's).

    Args:
        tree: The parsed script.

    Returns:
        The statements.
    """
    return [
        node
        for node in tree.walk()
        if node.kind == _SIMPLE
        and command_name(node) in ("source", ".")
        and not is_import(node)
    ]


def _declared_at(body) -> int | None:
    """The first top-level statement that assigns CONFIG_FILE.

    The index of the first top-level statement that assigns CONFIG_FILE,
    or None.

    Args:
        body: The top-level statements.

    Returns:
        The index, or None.
    """
    return next(
        (
            index
            for index, node in enumerate(body)
            if node.kind == _SIMPLE
            and _CONFIG_FILE
            in " ".join(
                assigned_name(word) or "" for word in assignment_words(node)
            )
        ),
        None,
    )


def _load_follows(source: SourceFile, body, declared: int) -> list[Finding]:
    following = body[declared + 1] if declared + 1 < len(body) else None
    if following is None or not is_config_load(source, following):
        where = following or body[declared]
        return [
            Finding(
                where.line,
                where.col,
                "the configuration file line does not follow CONFIG_FILE",
            )
        ]
    return []


def _after_imports(source: SourceFile, node: Node) -> list[Finding]:
    if [
        statement
        for statement, name, _ in imports(source)
        if name != _CONFIG_FILE and statement.line < node.line
    ]:
        return [
            Finding(
                node.line,
                node.col,
                "CONFIG_FILE comes after other imported values",
            )
        ]
    return []


def _stray_readers(body, declared: int | None, readers) -> list[Finding]:
    """Each `source` of the configuration file in the wrong place.

    A `source` of the configuration file anywhere but the canonical
    line.

    Args:
        body: The top-level statements.
        declared: The index of the CONFIG_FILE declaration, or None.
        readers: The statements that source a file.

    Returns:
        A finding for each one.
    """
    canonical = (
        {id(node) for node in body[declared + 1].walk()}
        if declared is not None and declared + 1 < len(body)
        else set()
    )
    return [
        Finding(
            reader.line,
            reader.col,
            "a configuration file is read outside the canonical line",
        )
        for reader in readers
        if id(reader) not in canonical
    ]


class Cfg008(TreeRule):
    """A configuration file is read by the two canonical lines.

    A configuration file is read by the two canonical lines, before the
    other imports.
    """

    rule_id = "BSH-CFG-008"
    DECLARATION = (_READONLY, 'CONFIG_FILE="${CONFIG_FILE:-}"')

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-CFG-008.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        body = tree.script.body
        readers = _readers(tree)
        declared = _declared_at(body)
        if not readers and declared is None:
            return Outcome()
        findings = []
        if declared is None:
            reader = readers[0]
            findings.append(
                Finding(
                    reader.line,
                    reader.col,
                    "a configuration file is read but CONFIG_FILE "
                    "is not declared",
                )
            )
        else:
            findings += self._declaration_findings(source, body, declared)
        findings += _stray_readers(body, declared, readers)
        return Outcome(True, findings)

    def _declaration_findings(
        self, source: SourceFile, body, declared: int
    ) -> list[Finding]:
        """What is wrong with the `CONFIG_FILE` declaration.

        What is wrong with the `CONFIG_FILE` declaration, the line after
        it, and where it sits among the imports.

        Args:
            source: The file being judged.
            body: The top-level statements.
            declared: The index of the declaration.

        Returns:
            The findings.
        """
        node = body[declared]
        return (
            self._shape(node)
            + _load_follows(source, body, declared)
            + _after_imports(source, node)
        )

    def _shape(self, node: Node) -> list[Finding]:
        if words_of(node) != list(self.DECLARATION) or node.assigns:
            return [
                Finding(
                    node.line,
                    node.col,
                    "CONFIG_FILE is not declared as `readonly "
                    'CONFIG_FILE="${CONFIG_FILE:-}"`',
                )
            ]
        return []
