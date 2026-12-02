# python-kind: library
"""What a rule is (design sections 4.2 and 4.9).

A rule is a class with an ID and one hook. The base class owns `check`,
so a rule cannot override it, and the guards live in the base, so a rule
author cannot forget them. A rule says where one file breaks it. It
never reads files, sees other rules, or knows the reason or fix: those
come from dockerfilecheck/data/rules.json (PRD F10). The target guard
(decision 006) is the orchestrator's, because only it holds the
catalogue.
"""

from __future__ import annotations

__all__ = [
    "Finding",
    "InstructionRule",
    "Outcome",
    "Rule",
    "RunRule",
    "Scope",
    "StageRule",
    "TreeRule",
    "judge_instructions",
    "merge",
    "override",
]

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from itertools import chain
from typing import NamedTuple, final

from dockerfilecheck.parser.tree import Dockerfile, Instruction, Stage
from dockerfilecheck.shellfacts import shell_kind
from dockerfilecheck.sources import SourceFile
from dockerfilecheck.stages import effective_shell

ID_PREFIX = "DKF-"
RUN = "RUN"
OTHER_SHELL = "other"


@dataclass(frozen=True)
class Finding:
    """One place where a file breaks a rule.

    Attributes:
        line: The line, counted from 1.
        column: The column, counted from 1.
        detail: What is wrong here, in plain words. It names a value
            and never quotes it.
    """

    line: int
    column: int
    detail: str


@dataclass
class Outcome:
    """What a rule found in one file.

    When the file has nothing for the rule to check, `applicable` is
    False, and the rule gives no finding and cannot fail the file
    (design 4.7).

    Attributes:
        applicable: Whether the file has something for the rule.
        findings: The places where the file breaks the rule.
    """

    applicable: bool = False
    findings: list[Finding] = field(default_factory=list)


def override(
    method: Callable[..., Outcome],
) -> Callable[..., Outcome]:
    """Mark a method that overrides a hook of a base class.

    This is `typing.override` for Python 3.9, which the checker still
    supports. The hook is documented once, in the base class.

    Args:
        method: The method.

    Returns:
        The method, unchanged.
    """
    return method


def merge(outcomes: list[Outcome]) -> Outcome:
    """Join the outcomes of the parts of a file.

    Args:
        outcomes: The outcomes.

    Returns:
        An outcome that is applicable when any of them is, with all
        their findings in order.
    """
    return Outcome(
        any(outcome.applicable for outcome in outcomes),
        list(chain.from_iterable(item.findings for item in outcomes)),
    )


class Rule(ABC):
    """Base class for rules that read the bytes.

    Set `id` to the full ID and write `check_source`.

    Attributes:
        rule_id: The full ID of the rule.
    """

    rule_id = ""

    @final
    def check(self, source: SourceFile) -> Outcome:
        """Judge a file.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        return self.check_source(source)

    @abstractmethod
    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the bytes of a file.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """

    @property
    def short_id(self) -> str:
        """Give the ID without its prefix.

        Returns:
            The ID without `DKF-`.
        """
        return self.rule_id.replace(ID_PREFIX, "", 1)

    def __repr__(self) -> str:
        """Name the rule.

        Returns:
            The class and the ID.
        """
        return f"<{type(self).__name__} {self.rule_id}>"


class TreeRule(Rule):
    """A rule that reads the parsed file.

    Write `check_tree`. It is not applicable to a file that does not
    parse.
    """

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the tree of a file that parses.

        Args:
            source: The file.

        Returns:
            What the rule found, or an outcome that is not applicable
            for a file that does not parse.
        """
        if source.tree is None:
            return Outcome()
        return self.check_tree(source.tree, source)

    @abstractmethod
    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge the tree.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """


class StageRule(TreeRule):
    """A rule that judges each stage on its own.

    Write `check_stage` and return `Outcome(True, findings)`, or
    `Outcome()` when the stage has nothing for the rule. With
    `final_only` it judges the final stage alone. It is applicable when
    any stage was judged.

    Attributes:
        final_only: Whether it judges the final stage alone.
    """

    final_only = False

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge each stage.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found in the stages.
        """
        stages = dockerfile.stages
        if self.final_only:
            stages = stages[-1:]
        return merge(
            [self.check_stage(stage, dockerfile, source) for stage in stages]
        )

    @abstractmethod
    def check_stage(
        self, stage: Stage, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge one stage.

        Args:
            stage: The stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found in the stage.
        """


class Scope(NamedTuple):
    """Which instructions a rule judges.

    Attributes:
        keywords: The keywords to judge, in upper case.
        include_preamble: Whether to judge the instructions before the
            first `FROM`, with no stage, first.
        final_only: Whether to judge the final stage alone.
    """

    keywords: tuple[str, ...]
    include_preamble: bool = False
    final_only: bool = False


def in_scope(
    dockerfile: Dockerfile, scope: Scope
) -> list[tuple[Stage | None, Instruction]]:
    """List the instructions in scope, each with its stage.

    Args:
        dockerfile: The parsed file.
        scope: Which instructions to list.

    Returns:
        The stage (None for the preamble) and the instruction of each.
    """
    pairs: list[tuple[Stage | None, Instruction]] = []
    if scope.include_preamble:
        pairs += [(None, item) for item in dockerfile.preamble]
    stages = dockerfile.stages
    if scope.final_only:
        stages = stages[-1:]
    for stage in stages:
        pairs += [(stage, item) for item in stage.instructions]
    return [pair for pair in pairs if pair[1].name in scope.keywords]


def judge_instructions(
    dockerfile: Dockerfile,
    source: SourceFile,
    scope: Scope,
    hook: Callable[
        [Instruction, Stage | None, Dockerfile, SourceFile], Outcome
    ],
) -> Outcome:
    """Judge each instruction in scope.

    The instructions of the stages are judged in order, after those
    before the first `FROM` when the scope has them.

    Args:
        dockerfile: The parsed file.
        source: The file.
        scope: Which instructions to judge.
        hook: Judges one instruction.

    Returns:
        What the rule found. It is applicable when the file has at least
        one such instruction in scope.
    """
    return merge(
        [
            hook(instruction, stage, dockerfile, source)
            for stage, instruction in in_scope(dockerfile, scope)
        ]
    )


class InstructionRule(TreeRule):
    """A rule that judges each instruction of one keyword.

    The keyword is `keyword = "RUN"`, or a tuple of keywords. Write
    `check_instruction` and return `Outcome(True, findings)`. It is
    applicable when the file has at least one such instruction in scope.
    With `include_preamble` the instructions before the first `FROM` are
    judged too, with no stage.

    With `final_only` it judges the final stage alone.

    Attributes:
        keyword: The keyword, or a tuple of keywords.
        include_preamble: Whether the preamble is judged too.
        final_only: Whether it judges the final stage alone.
    """

    keyword: str | tuple[str, ...] = ""
    include_preamble = False
    final_only = False

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge each instruction of the keyword.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        keywords = (
            (self.keyword,) if isinstance(self.keyword, str) else self.keyword
        )
        scope = Scope(keywords, self.include_preamble, self.final_only)
        return judge_instructions(
            dockerfile, source, scope, self.check_instruction
        )

    @abstractmethod
    def check_instruction(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one instruction.

        Args:
            instruction: The instruction.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found in the instruction.
        """


class RunRule(TreeRule):
    """A rule about the shell in a `RUN`.

    Write `check_run`. A `RUN` is judged only when its effective shell
    is `/bin/sh` or bash (decision 005). Under another shell it is not
    applicable.
    """

    def check_tree(
        self, dockerfile: Dockerfile, source: SourceFile
    ) -> Outcome:
        """Judge each `RUN`.

        Args:
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return judge_instructions(
            dockerfile, source, Scope((RUN,)), self.check_guarded
        )

    def check_guarded(
        self,
        instruction: Instruction,
        stage: Stage | None,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge a `RUN` that has a stage and a shell the rules judge.

        Args:
            instruction: The `RUN`.
            stage: Its stage, or None before the first `FROM`.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found, or an outcome that is not applicable.
        """
        if stage is None:
            return Outcome()
        shell = effective_shell(dockerfile, stage, instruction)
        if shell_kind(shell) == OTHER_SHELL:
            return Outcome()
        return self.check_run(instruction, stage, dockerfile, source)

    @abstractmethod
    def check_run(
        self,
        instruction: Instruction,
        stage: Stage,
        dockerfile: Dockerfile,
        source: SourceFile,
    ) -> Outcome:
        """Judge one `RUN`.

        Args:
            instruction: The `RUN`.
            stage: Its stage.
            dockerfile: The parsed file.
            source: The file.

        Returns:
            What the rule found in the instruction.
        """
