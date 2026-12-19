# python-kind: library
"""What a rule is (design 4.2, Markdown decision 003).

A rule is a class with an identifier and one hook, on one of three
bases: `Rule` reads the file, `TreeRule` reads the whole document and
`NodeRule` reads each node of some kinds. The base owns `check`, so a
rule cannot override it, and the guard for a file that is not UTF-8
lives here, so a rule author cannot forget it. A rule says where one
file breaks it. It never reads files, sees other rules, or knows the
reason or fix: those come from `markdowncheck/data/rules.json` (PRD
F10).

Lines and columns in a finding are counted from 1, as a node of the tree
has them. No walk recurses, because a tree can be as deep as its file is
long (Markdown decision 010).
"""

__all__ = [
    "Finding",
    "NodeRule",
    "Outcome",
    "Rule",
    "TreeRule",
    "at_node",
    "combine",
    "report",
    "walk",
]

from abc import ABC, abstractmethod
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
import itertools
from typing import final

from markdowncheck.sources import Source
from markdowncheck.syntax import tree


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
            check. The rule then gives no finding and cannot fail the
            file.
        findings: The places where the file breaks the rule.
    """

    applicable: bool = False
    findings: tuple[Finding, ...] = ()


def combine(outcomes: Sequence[Outcome]) -> Outcome:
    """Join the outcomes of several parts of a file into one.

    Args:
        outcomes: One outcome for each node or part.

    Returns:
        An outcome that is applicable when any part was, with the
        findings of the parts in the order of the parts.
    """
    found = tuple(itertools.chain.from_iterable(
        outcome.findings for outcome in outcomes
    ))
    return Outcome(any(outcome.applicable for outcome in outcomes), found)


def at_node(node: tree.Node, detail: str) -> Finding:
    """Make a finding at the first character of a node.

    Args:
        node: A block or an inline, whose position is already a line and
            a character column of the file.
        detail: What is wrong here.

    Returns:
        The finding.
    """
    return Finding(node.line, node.column, detail)


def report(nodes: Sequence[tree.Node], detail: str) -> Outcome:
    """Make an outcome that has a finding at each node.

    Args:
        nodes: The nodes at fault. With none, the outcome says that the
            rule judged something and found nothing.
        detail: What is wrong at each node.

    Returns:
        An applicable outcome, with the findings in the order of their
        lines and columns.
    """
    ordered = sorted(nodes, key=lambda node: (node.line, node.column))
    return Outcome(True, tuple(at_node(node, detail) for node in ordered))


def walk(
    root: tree.Node, kinds: tuple[type[tree.Node], ...]
) -> Iterator[tuple[tree.Node, tuple[tree.Node, ...]]]:
    """Visit the nodes of the given kinds, in document order.

    A node comes before the nodes inside it, and blocks and inlines are
    visited alike.

    Args:
        root: The node to start at, which is visited too.
        kinds: The node classes to give.

    Yields:
        Each node of those kinds with the tuple of its parents, the root
        first and the node's own parent last.
    """
    # One path is kept for the whole walk, and a tuple of it is made
    # only for a node that is given, so memory grows with the depth
    # alone.
    path: list[tree.Node] = []
    waiting = [(root, 0)]
    while waiting:
        node, depth = waiting.pop()
        del path[depth:]
        if isinstance(node, kinds):
            yield node, tuple(path)
        path.append(node)
        waiting += [(child, depth + 1) for child in reversed(node.children)]


class Rule(ABC):
    """The base of every rule.

    Set `rule_id` and write `check_source`.

    Attributes:
        rule_id: The full identifier, such as `MKD-FILE-001`.
        judges_unparsed: Whether the rule judges a file that is not
            UTF-8. Only FILE-001 and FILE-002 do (standard decision A7,
            Markdown decision 005).
    """

    rule_id: str = ""
    judges_unparsed: bool = False

    @property
    def short_id(self) -> str:
        """The identifier without the prefix, such as `FILE-001`.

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
            Not applicable for a file that is not UTF-8, unless the rule
            judges such a file, or else what the hook gave.
        """
        if source.parsed.error and not self.judges_unparsed:
            return Outcome()
        return self.check_source(source)

    @abstractmethod
    def check_source(self, source: Source) -> Outcome:
        """Judge the bytes and text of a file.

        A rule writes this.

        Args:
            source: The file being judged.
        """


class TreeRule(Rule):
    """A rule that reads the whole document.

    Write `check_tree`.

    It is not applicable to a file that is not UTF-8, which has no
    document, whatever `judges_unparsed` says.
    """

    @final
    def check_source(self, source: Source) -> Outcome:
        """Give the document to the hook, when the file has one.

        Args:
            source: The file being judged.

        Returns:
            What the hook gave, or not applicable when there is no
            document.
        """
        document = source.parsed.document
        if document is None:
            return Outcome()
        return self.check_tree(document, source)

    @abstractmethod
    def check_tree(self, document: tree.Document, source: Source) -> Outcome:
        """Judge the whole document of a file.

        A rule writes this.

        Args:
            document: The tree of the file.
            source: The file being judged.
        """


class NodeRule(TreeRule):
    """A rule about some kinds of node.

    Set `node_types`, write `check_node`.

    It is applicable when its outcome for at least one node is, so never
    for a file with no node of those kinds.

    Attributes:
        node_types: The classes of the blocks and inlines to judge.
    """

    node_types: tuple[type[tree.Node], ...] = ()

    @final
    def check_tree(self, document: tree.Document, source: Source) -> Outcome:
        """Give each node of the wanted kinds to the hook.

        Args:
            document: The tree of the file.
            source: The file being judged.

        Returns:
            The outcomes of the nodes, combined.
        """
        return combine([
            self.check_node(node, parents, source)
            for node, parents in walk(document, self.node_types)
        ])

    @abstractmethod
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> Outcome:
        """Judge one node.

        A rule writes this.

        Args:
            node: A block or an inline of one of the wanted kinds.
            parents: The nodes it is inside, the document first and its
                own parent last.
            source: The file being judged.
        """
