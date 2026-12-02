# python-kind: library
"""What a rule is (design 4.2).

A rule is a class with an identifier, the profiles it applies to and one
hook. The base class owns `check`, so a rule cannot override it, and the
guards live here, so a rule author cannot forget them. A rule says where
one file breaks it. It never reads files, sees other rules, or knows the
reason or fix: those come from `pythoncheck/data/rules.json` (PRD F10).

Lines and columns in a finding are counted from 1, and a column is a
character column, not a byte offset.
"""

__all__ = [
    "ALL_PROFILES",
    "Finding",
    "NOT_TESTS",
    "NodeRule",
    "ONLY_LIBRARIES",
    "ONLY_SCRIPTS",
    "ONLY_TESTS",
    "Outcome",
    "Rule",
    "TokenRule",
    "TreeRule",
    "at_node",
    "at_token",
    "combine",
    "find",
    "report",
    "walk",
]

from abc import ABC, abstractmethod
import ast
from collections.abc import Iterator
from dataclasses import dataclass
import itertools
from typing import final

from pythoncheck.sources import Source
from pythoncheck.syntax import tokens as token_module

SCRIPT = "S"
LIBRARY = "L"
TEST = "T"
ALL_PROFILES = (SCRIPT, LIBRARY, TEST)
NOT_TESTS = (SCRIPT, LIBRARY)
ONLY_SCRIPTS = (SCRIPT,)
ONLY_LIBRARIES = (LIBRARY,)
ONLY_TESTS = (TEST,)
LETTERS = {"script": SCRIPT, "library": LIBRARY, "test": TEST}


@dataclass(frozen=True)
class Finding:
    """One place where a file breaks a rule.

    Attributes:
        line: The line, counted from 1.
        column: The character column, counted from 1.
        detail: What is wrong here, in plain words. It names things and
            never quotes a value (design 7).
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


def combine(outcomes: list[Outcome]) -> Outcome:
    """Join the outcomes of several parts of a file into one.

    Args:
        outcomes: One outcome for each node, token or part.

    Returns:
        An outcome that is applicable when any part was, with every
        finding in order.
    """
    found = tuple(itertools.chain.from_iterable(
        outcome.findings for outcome in outcomes
    ))
    return Outcome(any(outcome.applicable for outcome in outcomes), found)


def at_node(source: Source, node: ast.AST, detail: str) -> Finding:
    """Make a finding at the start of a syntax node.

    Args:
        source: The file. Its text turns a byte offset into a column.
        node: A node with a position.
        detail: What is wrong here.

    Returns:
        The finding.
    """
    text = "".join(source.lines[node.lineno - 1:node.lineno])
    before = text.encode("utf-8")[:node.col_offset]
    column = len(before.decode("utf-8", "ignore")) + 1
    return Finding(node.lineno, column, detail)


def find(
    tree: ast.AST, kinds: tuple[type[ast.AST], ...]
) -> list[ast.AST]:
    """List the nodes of the given kinds, in the order of the file.

    Args:
        tree: The syntax tree of a file.
        kinds: The node classes to look for.

    Returns:
        The nodes, sorted by line and then by column.
    """
    found = [node for node in ast.walk(tree) if isinstance(node, kinds)]
    return sorted(found, key=lambda node: (node.lineno, node.col_offset))


def report(
    items: list[ast.AST], source: Source, detail: str
) -> Outcome:
    """Make an outcome that has a finding at each node.

    Args:
        items: The nodes at fault.
        source: The file. Its text turns a byte offset into a column.
        detail: What is wrong at each node.

    Returns:
        An outcome for a file that was judged, with the findings in the
        order of the file.
    """
    ordered = sorted(items, key=lambda node: (node.lineno, node.col_offset))
    return Outcome(True, tuple(at_node(source, node, detail)
                               for node in ordered))


def at_token(token: token_module.Token, detail: str) -> Finding:
    """Make a finding at the start of a token.

    Args:
        token: A token, whose column is already a character column.
        detail: What is wrong here.

    Returns:
        The finding.
    """
    return Finding(token.start[0], token.start[1] + 1, detail)


class Rule(ABC):
    """The base of every rule.

    Set `id` and `profiles`, write `check_source`.

    Attributes:
        rule_id: The full identifier, such as `PYT-LAY-001`.
        profiles: The profile letters the rule applies to.
        judges_unparsed: Whether the rule judges a file that does not
            parse. Only STRUCT-001 does (the standard: such a file
            "gets no other findings").
    """

    rule_id: str = ""
    profiles: tuple[str, ...] = ALL_PROFILES
    judges_unparsed: bool = False

    @property
    def short_id(self) -> str:
        """The identifier without the prefix, such as `LAY-001`.

        Returns:
            The identifier without its prefix.
        """
        return self.rule_id.split("-", 1)[-1]

    def applies_to(self, profile: str | None) -> bool:
        """Say whether the rule is judged on a file of this profile.

        Args:
            profile: `script`, `library` or `test`, or None for a file
                with no valid declaration.

        Returns:
            True when the profile is one of the rule's. A file with no
            profile is judged by the rules for all profiles only.
        """
        if profile is None:
            return set(self.profiles) == set(ALL_PROFILES)
        return LETTERS[profile] in self.profiles

    @final
    def check(self, source: Source) -> Outcome:
        """Judge one file.

        Rules do not override this.

        Args:
            source: The file.

        Returns:
            Not applicable for another profile or for a file that does
            not parse, or else what the hook gave.
        """
        if not self.applies_to(source.profile):
            return Outcome()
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

    def __repr__(self) -> str:
        """Name the class and the rule.

        Returns:
            The class and the rule.
        """
        return f"<{type(self).__name__} {self.rule_id}>"


class TokenRule(Rule):
    """A rule that reads the tokens.

    Write `check_tokens`.

    It is not applicable to a file that has no tokens, which is one that
    is not valid UTF-8 or that uses a form newer than Python 3.12.
    """

    def check_source(self, source: Source) -> Outcome:
        """Give the tokens to the hook, when there are any.

        Args:
            source: The file being judged.

        Returns:
            The tokens to the hook, when there are any.
        """
        split = source.parsed.tokens
        if split is None:
            return Outcome()
        return self.check_tokens(split.tokens, source)

    @abstractmethod
    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> Outcome:
        """Judge the tokens of a file.

        A rule writes this.

        Args:
            found: The tokens of the file.
            source: The file being judged.
        """


class TreeRule(Rule):
    """A rule that reads the syntax tree.

    Write `check_tree`.

    It is not applicable to a file that does not parse (STRUCT-001).
    """

    def check_source(self, source: Source) -> Outcome:
        """Give the tree to the hook, when the file parses.

        Args:
            source: The file being judged.

        Returns:
            The tree to the hook, when the file parses.
        """
        module = source.parsed.module
        if module is None:
            return Outcome()
        return self.check_tree(module, source)

    @abstractmethod
    def check_tree(self, tree: ast.Module, source: Source) -> Outcome:
        """Judge the whole tree of a file.

        A rule writes this.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.
        """


class NodeRule(TreeRule):
    """A rule about some kinds of node.

    Set `node_types`, write `check_node`.

    It is applicable when the file has at least one node of those types.
    """

    node_types: tuple[type[object], ...] = ()

    def check_tree(self, tree: ast.Module, source: Source) -> Outcome:
        """Judge each node of the wanted types, with its parents.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each node of the wanted types, with its parents.
        """
        return combine(
            [
                self.check_node(node, parents, source)
                for node, parents in walk(tree)
                if isinstance(node, self.node_types)
            ]
        )

    @abstractmethod
    def check_node(
        self, node: ast.AST, parents: tuple[object, ...], source: Source
    ) -> Outcome:
        """Judge one node.

        `parents` runs from the module to its parent.

        Args:
            node: The syntax node.
            parents: The parents.
            source: The file being judged.
        """


def walk(tree: ast.AST) -> Iterator[tuple[ast.AST, tuple[object, ...]]]:
    """Visit every node before its children, in the order of the source.

    Args:
        tree: The root.

    Yields:
        Each node with the tuple of its parents, the root first.
    """
    stack = [(tree, ())]
    while stack:
        node, parents = stack.pop()
        yield node, parents
        below = parents + (node,)
        children = list(ast.iter_child_nodes(node))
        stack.extend((child, below) for child in reversed(children))
