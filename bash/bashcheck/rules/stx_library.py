# python-kind: library
"""STX: library files (STX-101 to STX-103)."""
from __future__ import annotations

__all__ = ["Stx101", "Stx102", "Stx103"]

from bashcheck.commands import effective_command
from bashcheck.config import Thresholds
from bashcheck.header import header_of
from bashcheck.libraries import is_reserved_path
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.stx_shared import _FUNCTION, _SIMPLE
from bashcheck.sources import SourceFile
from bashcheck.statements import words_of


def _library_tree(source: SourceFile):
    tree = source.outline
    return (
        tree
        if tree is not None and header_of(source).kind == "library"
        else None
    )


class Stx101(Rule):
    """The top level of a library is only functions and constants.

    The constants are `readonly`.
    """

    rule_id = "BSH-STX-101"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-101.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = _library_tree(source)
        if tree is None or is_reserved_path(
            source.path
        ):  # runtime.sh and interactive.sh are judged by LIB-004 and LIB-006
            return Outcome()
        findings = [
            Finding(
                node.line,
                node.col,
                "a library's top level is only functions and "
                "`readonly` constants",
            )
            for node in tree.script.body
            if not (
                node.kind == _FUNCTION
                or (
                    node.kind == _SIMPLE and words_of(node)[:1] == ["readonly"]
                )
            )
        ]
        return Outcome(True, findings)


class Stx102(Rule):
    """A library never calls `set`, `exit` or `trap` at top level."""

    rule_id = "BSH-STX-102"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-102.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = _library_tree(source)
        if tree is None:
            return Outcome()
        findings = []
        for top in tree.script.body:
            if top.kind == _FUNCTION:
                continue
            for node in top.walk_outside_functions():
                if node.kind == _FUNCTION:
                    continue
                if node.kind == _SIMPLE and effective_command(node)[0] in (
                    "set",
                    "exit",
                    "trap",
                ):
                    findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "a library must not call "
                            f"`{effective_command(node)[0]}` when "
                            "it is sourced",
                        )
                    )
        return Outcome(True, findings)


class Stx103(Rule):
    """Library functions carry a namespace prefix: `lib_name::func`."""

    rule_id = "BSH-STX-103"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-103.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = _library_tree(source)
        if tree is None or is_reserved_path(
            source.path
        ):  # runtime.sh and interactive.sh are judged by LIB-004 and LIB-006
            return Outcome()
        stem = source.path.rsplit("/", 1)[-1]
        stem = (
            stem[: -len(".sh")]
            if stem.endswith(".sh")
            else stem.rsplit(".", 1)[0]
        )
        prefixes = (stem, stem.replace("-", "_"))
        findings = [
            Finding(
                node.line,
                node.col,
                f"`{node.name}` needs the prefix `{prefixes[1]}::`",
            )
            for node in tree.script.body
            if node.kind == _FUNCTION
            and (
                "::" not in node.name
                or node.name.split("::", 1)[0] not in prefixes
            )
        ]
        return Outcome(True, findings)
