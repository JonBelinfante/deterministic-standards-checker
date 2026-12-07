# python-kind: library
"""LAY: chains, pipelines and case layout (LAY-008 to LAY-011)."""
from __future__ import annotations

__all__ = ["Lay008", "Lay009", "Lay010", "Lay011"]

from abc import abstractmethod

from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.rules.lay_shared import _CASE, _end_line
from bashcheck.sources import SourceFile


class _Chains(TreeRule):
    """A run of operands joined by one operator, over a threshold.

    A run of operands joined by one kind of operator, longer than a
    threshold.
    """

    kind = ""
    what = ""

    @abstractmethod
    def limit(self, config: Thresholds) -> int:
        """The most operands the rule allows.

        Args:
            config: The thresholds.

        Returns:
            The limit.
        """

    def operands(self, node: Node) -> list[Node]:
        """The operands of a chain.

        Args:
            node: The chain.

        Returns:
            The statements of the list or the stages of the pipeline.
        """
        return node.items if node.kind == "andor" else node.stages

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Report each chain with more operands than the limit.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        limit, outcome = self.limit(config), Outcome()
        for node in tree.walk():
            if node.kind == self.kind and len(self.operands(node)) >= 2:
                outcome.applicable = True
                count = len(self.operands(node))
                if count > limit:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"{count} {self.what}; the limit is {limit}",
                        )
                    )
        return outcome


class Lay008(_Chains):
    """Maximum `&&`/`||` list length: `max_list_chain`."""

    rule_id = "BSH-LAY-008"
    kind = "andor"
    what = "commands are chained with && or ||"

    def limit(self, config: Thresholds) -> int:
        """The most commands BSH-LAY-008 allows in a list.

        Args:
            config: The thresholds.

        Returns:
            The limit.
        """
        return config.layout.max_list_chain


class Lay009(_Chains):
    """Maximum pipeline stages: `max_pipeline_stages`."""

    rule_id = "BSH-LAY-009"
    kind = "pipeline"
    what = "stages are piped together"

    def limit(self, config: Thresholds) -> int:
        """The most stages BSH-LAY-009 allows in a pipeline.

        Args:
            config: The thresholds.

        Returns:
            The limit.
        """
        return config.layout.max_pipeline_stages


class Lay010(Rule):
    """Maximum file length: `max_file_lines`."""

    rule_id = "BSH-LAY-010"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-010.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        count = len(source.real_lines)
        if not count:
            return Outcome()
        outcome = Outcome(applicable=True)
        if count > config.layout.max_file_lines:
            outcome.findings.append(
                Finding(
                    config.layout.max_file_lines + 1,
                    1,
                    f"the file is {count} lines; the limit is "
                    f"{config.layout.max_file_lines}",
                )
            )
        return outcome


def _problem(branch) -> str:
    pattern_end = branch.patterns[-1].line + branch.patterns[-1].text.count(
        "\n"
    )
    last = pattern_end
    if branch.body:
        if branch.body[0].line <= pattern_end:
            return (
                "the body starts on the pattern's line; put it on the "
                "next line"
            )
        last = _end_line(branch.body[-1])
    if branch.term_pos is not None and branch.term_pos[0] <= last:
        return (
            "`;;` shares a line with the pattern or the body; put it "
            "on its own line"
        )
    return ""


class Lay011(TreeRule):
    """Each `case` pattern and `;;` has its own place.

    Each `case` pattern is on its own line, its body is indented two
    spaces, and `;;` is on its own line.
    """

    rule_id = "BSH-LAY-011"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-011.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _CASE:
                continue
            for branch in node.branches:
                outcome.applicable = True
                detail = _problem(branch)
                if detail:
                    first = branch.patterns[0]
                    outcome.findings.append(
                        Finding(first.line, first.col, detail)
                    )
        return outcome
