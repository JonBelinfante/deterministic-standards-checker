# python-kind: library
"""The rules on imports: wildcards, unused, redundant, order.

IMP-001 bans wildcard imports, IMP-002 unused ones, IMP-003 redundant
ones, IMP-004 wants two sorted blocks, and IMP-005 bans the internal
packages of the JDK. Each rule reads the facts of `javacheck/imports.py`
and reports at the `import` keyword of the import it names.
"""

__all__ = ["Imp001", "Imp002", "Imp003", "Imp004", "Imp005", "RULES"]

from collections.abc import Callable
from typing import override

from javacheck import imports as facts
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_decls

_SUN = "sun"
INTERNAL_PREFIXES = ((_SUN,), ("com", _SUN), ("jdk", "internal"))
HTTPSERVER = ("com", _SUN, "net", "httpserver")


def _read(
    unit: tree_decls.CompilationUnit, source: Source
) -> tuple[facts.ImportFact, ...]:
    parsed = source.parsed
    return facts.read(unit, parsed.tokens, parsed.comments, parsed.decoded)


def _judge(
    unit: tree_decls.CompilationUnit,
    source: Source,
    detail: Callable[[facts.ImportFact], str | None],
) -> base.Outcome:
    # Report each import for which `detail` gives a reason.
    #
    # Args:
    #     unit: The compilation unit.
    #     source: The file being judged.
    #     detail: Gives the finding's detail for an import, or None.
    #
    # Returns:
    #     The outcome, with a finding at each import named.
    found = []
    for fact in _read(unit, source):
        reason = detail(fact)
        if reason is not None:
            found.append(base.at_node(source, fact.node, reason))
    return base.report(found)


def _wildcard(fact: facts.ImportFact) -> str | None:
    if not fact.on_demand:
        return None
    if fact.is_static:
        return "A static wildcard import."
    return "A wildcard import."


def _unused(fact: facts.ImportFact) -> str | None:
    if fact.used is not None and not fact.used:
        return "An import whose name is not used."
    return None


def _redundant(fact: facts.ImportFact) -> str | None:
    if fact.redundant == facts.REPEATED:
        return "An import that repeats an earlier import."
    if fact.redundant == facts.JAVA_LANG:
        return "An import of a type of the package java.lang."
    if fact.redundant == facts.OWN_PACKAGE:
        return "An import of a type of the file's own package."
    return None


def _is_httpserver_type(parts: tuple[str, ...]) -> bool:
    # Say whether a name is a type of `com.sun.net.httpserver`, or a
    # member of one: the part after the package starts upper-case.
    size = len(HTTPSERVER)
    if len(parts) <= size or parts[:size] != HTTPSERVER:
        return False
    return "A" <= parts[size][:1] <= "Z"


def _internal(fact: facts.ImportFact) -> str | None:
    parts = tuple(fact.name.split("."))
    if _is_httpserver_type(parts):
        return None
    for prefix in INTERNAL_PREFIXES:
        if len(parts) > len(prefix) and parts[: len(prefix)] == prefix:
            return "An import from an internal package of the JDK."
    return None


class Imp001(base.TreeRule):
    """JAV-IMP-001: no wildcard import, static or not."""

    rule_id = "JAV-IMP-001"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Report each wildcard import.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The outcome.
        """
        return _judge(unit, source, _wildcard)


class Imp002(base.TreeRule):
    """JAV-IMP-002: no unused import."""

    rule_id = "JAV-IMP-002"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Report each import whose simple name is not used.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The outcome.
        """
        return _judge(unit, source, _unused)


class Imp003(base.TreeRule):
    """JAV-IMP-003: no redundant import."""

    rule_id = "JAV-IMP-003"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Report each repeated, java.lang and own-package import.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The outcome.
        """
        return _judge(unit, source, _redundant)


class Imp004(base.TreeRule):
    """JAV-IMP-004: two sorted blocks, one blank line between them."""

    rule_id = "JAV-IMP-004"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Report the first import that is out of place, once per file.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The outcome.
        """
        fact = facts.first_out_of_place(_read(unit, source))
        if fact is None:
            return base.report(())
        detail = "An import out of place in the two sorted blocks."
        return base.report((base.at_node(source, fact.node, detail),))


class Imp005(base.TreeRule):
    """JAV-IMP-005: no import from an internal package of the JDK."""

    rule_id = "JAV-IMP-005"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Report each import from an internal package of the JDK.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The outcome.
        """
        return _judge(unit, source, _internal)


RULES: tuple[type[base.Rule], ...] = (Imp001, Imp002, Imp003, Imp004, Imp005)
