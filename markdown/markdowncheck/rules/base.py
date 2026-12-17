# python-kind: library
"""What a rule is.

A rule is a class with an identifier and one hook. The base class owns
`check`, so a rule cannot override it. A rule says where one file breaks
it. It never reads files, sees other rules, or knows the reason or fix:
those come from `markdowncheck/data/rules.json` (PRD F10).

The skeleton has the one base class `Rule`. A core task adds the bases
that read the parser's tree, and names them to `rule_skeleton`.
"""

__all__ = ["Finding", "Outcome", "Rule"]

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import final

from markdowncheck.sources import Source

@dataclass(frozen=True)
class Finding:
    """One place where a file breaks a rule.

    Attributes:
        line: The line, counted from 1.
        column: The column, counted from 1.
        detail: What is wrong here, in plain words. It names things and
            never quotes a value.
    """

    line: int
    column: int
    detail: str


@dataclass(frozen=True)
class Outcome:
    """What a rule found in one file.

    Attributes:
        applicable: False when the file has nothing for the rule to
            check.
        findings: The places where the file breaks the rule.
    """

    applicable: bool = False
    findings: tuple[Finding, ...] = ()


class Rule(ABC):
    """The base of every rule.

    Set `rule_id` and write `check_source`.

    Attributes:
        rule_id: The full identifier, such as `MKD-LAY-001`.
        judges_unparsed: Whether the rule judges a file that does not
            parse. Only the parse rule does.
    """

    rule_id: str = ""
    judges_unparsed: bool = False

    @property
    def short_id(self) -> str:
        """The identifier without the prefix, such as `LAY-001`.

        Returns:
            The identifier without its prefix.
        """
        return self.rule_id.split("-", 1)[-1]

    @final
    def check(self, source: Source) -> Outcome:
        """Judge one file.

        Rules do not override this.

        Args:
            source: The file.

        Returns:
            Not applicable for a file that does not parse, or else what
            the hook gave.
        """
        if source.parsed.error and not self.judges_unparsed:
            return Outcome()
        return self.check_source(source)

    @abstractmethod
    def check_source(self, source: Source) -> Outcome:
        """Judge one file.

        A rule writes this.

        Args:
            source: The file being judged.
        """
