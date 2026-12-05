# python-kind: library
"""CFG: configuration (CFG-001 to CFG-003)."""
from __future__ import annotations

__all__ = [
    "ALLOWED_HOSTS",
    "Cfg001",
    "Cfg002",
    "Cfg003",
    "HOST_ADDRESS",
    "IPV4",
    "TLDS",
    "URL",
]

import re

from bashcheck.config import Thresholds
from bashcheck.environment import IMPORT, imports
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Word
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.cfg_shared import (
    _FUNCTION,
    _LOCAL,
    _SIMPLE,
    _TEST,
    literal_defaults,
    targets_in,
)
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

_PLAIN_DEFAULT = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*(:-[^$`]*)?\}")

ALLOWED_HOSTS = ("localhost", "127.0.0.1", "::1")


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

HOST_ADDRESS = re.compile(
    r"""
    ^(?:[\w.\-]+@)?        # a user
    ([a-z0-9.\-]+)         # the host
    (?::\d+)?(?:/.*)?$     # a port and a path
    """,
    re.IGNORECASE | re.VERBOSE,
)
# The letters outside ASCII that match an ASCII letter when case is
# ignored.
_AS_ASCII = str.maketrans("\u0130\u0131\u017f\u212a", "iisk")


def _is_domain(host: str) -> bool:
    """Say whether a host is a name under a known top-level domain.

    Args:
        host: Letters, digits, `-` and `.`.

    Returns:
        True for two or more labels, none empty, the last a domain of
        `TLDS` in any case.
    """
    labels = host.split(".")
    return (
        len(labels) > 1
        and all(labels)
        and labels[-1].translate(_AS_ASCII).lower() in TLDS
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
        match = HOST_ADDRESS.match(static)
        host = match.group(1) if match else ""
        if _is_domain(host) and host.lower() not in ALLOWED_HOSTS:
            return host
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
