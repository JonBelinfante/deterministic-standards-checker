# python-kind: library
"""LIB: the runtime library and its import (LIB-004 and LIB-005)."""
from __future__ import annotations

__all__ = ["Lib004", "Lib005"]

from bashcheck.blocks import canonical_lines, numbered_code_lines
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
from bashcheck.rules.lib_shared import _at
from bashcheck.sources import SourceFile
from bashcheck.statements import assigned_name, assignment_words


def _difference(source: SourceFile):
    have = numbered_code_lines(source, 1, len(source.lines))
    want = canonical_lines("runtime")
    for index, expected in enumerate(want):
        if index >= len(have) or have[index][1] != expected:
            line = have[index][0] if index < len(have) else len(source.lines)
            return Finding(
                line,
                1,
                "`runtime.sh` differs from the standard's text; "
                f"expected: {expected}",
            )
    if len(have) > len(want):
        return Finding(
            have[len(want)][0],
            1,
            "`runtime.sh` has code the standard's text does not have",
        )
    return None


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
        finding = _difference(source)
        return Outcome(True, [finding] if finding is not None else [])


def _import_findings(runtime: list[Node]) -> list[Finding]:
    """Each import of runtime.sh must be the one canonical line, once.

    Args:
        runtime: The imports of runtime.sh.

    Returns:
        The findings.
    """
    findings = []
    for position, node in enumerate(runtime):
        if (
            [word.text for word in node.words_] != RUNTIME_IMPORT
            or node.redirs
            or node.assigns
        ):
            findings.append(
                Finding(
                    node.line,
                    node.col,
                    "runtime.sh is imported only as `source "
                    '"${SCRIPT_DIR}runtime.sh"`',
                )
            )
        elif position > 0:
            findings.append(
                Finding(node.line, node.col, "runtime.sh is imported once")
            )
    return findings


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
        findings = _import_findings(runtime)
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
