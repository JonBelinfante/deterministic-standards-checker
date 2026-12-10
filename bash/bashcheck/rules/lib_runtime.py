# python-kind: library
"""LIB: the runtime library and its import (LIB-004 and LIB-005)."""
from __future__ import annotations

__all__ = ["Lib004", "Lib005"]

from bashcheck.config import Thresholds
from bashcheck.header import executable_tree, header_of
from bashcheck.libraries import (
    RUNTIME_FUNCTIONS,
    RUNTIME_IMPORT,
    import_attempts,
    is_runtime_path,
    runtime_imports,
)
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.lib_shared import _at, import_findings, text_difference
from bashcheck.sources import SourceFile
from bashcheck.statements import assigned_name, assignment_words


class Lib004(Rule):
    """`runtime.sh` is the standard's runtime library, word for word."""

    rule_id = "BSH-LIB-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge `runtime.sh` against the standard's text.

        Comments and blank lines are ignored; the first line of code
        that differs is reported.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not is_runtime_path(source.path) or source.outline is None:
            return Outcome()
        if header_of(source).kind != "library":
            return Outcome(
                True,
                [
                    Finding(
                        1,
                        1,
                        "`runtime.sh` is a library: its header "
                        "says `# script-kind: library`",
                    )
                ],
            )
        finding = text_difference(source, "runtime", "runtime.sh")
        return Outcome(True, [finding] if finding is not None else [])


def _redeclarations(node: Node) -> list[Finding]:
    """A declaration of a name that `runtime.sh` makes read-only.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    return [
        _at(
            node,
            f"`{assigned_name(word)}` is set by "
            "runtime.sh; do not declare it again",
        )
        for word in assignment_words(node)
        if assigned_name(word) in ("RUN_LOG_DIR", "INTEGER_PATTERN")
    ]


def _carried(tree: Outline) -> list[Finding]:
    """What the import supplies must not be defined again.

    That is a function, or `RUN_LOG_DIR` and `INTEGER_PATTERN`, which
    `runtime.sh` makes read-only (a second `readonly` would stop the
    script). OBS-002 and ERR-007 judge the rest.

    Args:
        tree: The parsed file.

    Returns:
        The findings.
    """
    findings = []
    for node in tree.script.body:
        if node.kind == "function" and node.name in RUNTIME_FUNCTIONS:
            findings.append(
                _at(
                    node,
                    f"`{node.name}` comes from runtime.sh; do not "
                    "define it again",
                )
            )
        elif node.kind == "simple":
            findings += _redeclarations(node)
    return findings


class Lib005(Rule):
    """`runtime.sh` is imported only in one way, once and first.

    The line is `source "${SCRIPT_DIR}runtime.sh"`.
    """

    rule_id = "BSH-LIB-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LIB-005.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        runtime = runtime_imports(tree)
        if not runtime:
            return Outcome()
        findings = import_findings(runtime, RUNTIME_IMPORT, "runtime.sh")
        first = import_attempts(tree)[0]
        if first is not runtime[0]:
            findings.append(
                Finding(
                    first.line,
                    first.col,
                    "runtime.sh is the first library imported",
                )
            )
        findings += _carried(tree)
        return Outcome(True, findings)
