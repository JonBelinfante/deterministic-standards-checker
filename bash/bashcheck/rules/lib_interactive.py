# python-kind: library
"""LIB: the interactive library and its import (LIB-006 and LIB-007)."""
from __future__ import annotations

__all__ = ["Lib006", "Lib007"]

from bashcheck.config import Thresholds
from bashcheck.header import executable_tree, header_of
from bashcheck.libraries import (
    INTERACTIVE_FILE,
    INTERACTIVE_FUNCTIONS,
    INTERACTIVE_IMPORT,
    INTERACTIVE_STATE,
    import_attempts,
    interactive_imports,
    runtime_imports,
)
from bashcheck.outline.document import Outline
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.rules.lib_shared import _at, import_findings, text_difference
from bashcheck.sources import SourceFile
from bashcheck.statements import assigned_name, assignment_words


class Lib006(Rule):
    """`interactive.sh` is the standard's interactive library.

    It is the standard's text, word for word.
    """

    rule_id = "BSH-LIB-006"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge `interactive.sh` against the standard's text.

        Comments and blank lines are ignored; the first line of code
        that differs is reported.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        name = source.path.rsplit("/", 1)[-1]
        if name != INTERACTIVE_FILE or source.outline is None:
            return Outcome()
        if header_of(source).kind != "library":
            return Outcome(
                True,
                [
                    Finding(
                        1,
                        1,
                        "`interactive.sh` is a library: its header "
                        "says `# script-kind: library`",
                    )
                ],
            )
        finding = text_difference(source, "interactive", INTERACTIVE_FILE)
        return Outcome(True, [finding] if finding is not None else [])


def _order_findings(tree: Outline) -> list[Finding]:
    """The library comes straight after `runtime.sh`, which it needs.

    Args:
        tree: The parsed file.

    Returns:
        The findings.
    """
    attempts = import_attempts(tree)
    runtime = runtime_imports(tree)
    ours = interactive_imports(tree)[0]
    if not runtime:
        return [
            _at(ours, "interactive.sh needs runtime.sh imported before it")
        ]
    if attempts.index(ours) != attempts.index(runtime[0]) + 1:
        return [
            _at(
                ours,
                "interactive.sh is imported straight after runtime.sh",
            )
        ]
    return []


def _carried(tree: Outline) -> list[Finding]:
    """What the import supplies must not be defined again.

    That is a function, or `TERM`, which `interactive.sh` makes
    read-only (a second `readonly` would stop the script).

    Args:
        tree: The parsed file.

    Returns:
        The findings.
    """
    findings = []
    for node in tree.script.body:
        if node.kind == "function" and node.name in INTERACTIVE_FUNCTIONS:
            findings.append(
                _at(
                    node,
                    f"`{node.name}` comes from interactive.sh; do not "
                    "define it again",
                )
            )
        elif node.kind == "simple":
            findings += [
                _at(
                    node,
                    f"`{assigned_name(word)}` is set by interactive.sh; "
                    "do not declare it again",
                )
                for word in assignment_words(node)
                if assigned_name(word) in INTERACTIVE_STATE
            ]
    return findings


class Lib007(Rule):
    """The import of `interactive.sh`: one way, once, after runtime.

    The line is `source "${SCRIPT_DIR}interactive.sh"`.
    """

    rule_id = "BSH-LIB-007"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LIB-007.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        imports = interactive_imports(tree)
        if not imports:
            return Outcome()
        findings = import_findings(
            imports, INTERACTIVE_IMPORT, INTERACTIVE_FILE
        )
        findings += _order_findings(tree)
        findings += _carried(tree)
        return Outcome(True, findings)
