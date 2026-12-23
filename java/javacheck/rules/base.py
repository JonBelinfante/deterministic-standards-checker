# python-kind: library
"""What a rule is.

A rule is a class with an identifier, the profiles it applies to, the
states of a file it judges and one hook, on one of six bases (Java
decision 003). The base owns `check`, so a rule cannot override it, and
it holds the two guards: the kind guard and the state guard. A rule says
where one file breaks it. It never reads files, sees other rules, or
knows the reason or fix: those come from `javacheck/data/rules.json`
(PRD F10).

| Base | A rule writes |
| --- | --- |
| `Rule` | `check_source(source)` |
| `TokenRule` | `check_tokens(found, source)` |
| `TreeRule` | `check_tree(unit, source)` |
| `NodeRule` | `check_node(node, parents, source)` |
| `TypeRule` | `check_type(declaration, enclosing, source)` |
| `MemberRule` | `check_member(member, enclosing, source)` |

The walks are iterative, so no rule recurses over the depth of a tree
(Java decisions 001 and 008).
"""

__all__ = [
    "ALL_PROFILES",
    "Finding",
    "MemberRule",
    "NodeRule",
    "Outcome",
    "Rule",
    "TokenRule",
    "TreeRule",
    "TypeRule",
    "at_node",
    "at_token",
    "combine",
    "report",
]

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from typing import final

from javacheck import config, nodes
from javacheck.sources import Source
from javacheck.syntax.parse import PARSED
from javacheck.syntax.tokens import Lexed, Token
from javacheck.syntax.tree import (
    CompactConstructorDecl,
    CompilationUnit,
    ConstructorDecl,
    Initializer,
    MethodDecl,
    Node,
    TypeDecl,
)

APPLICATION = "A"
LIBRARY = "L"
TEST = "T"
ALL_PROFILES = (APPLICATION, LIBRARY, TEST)
LETTERS = {"application": APPLICATION, "library": LIBRARY, "test": TEST}
MEMBER_TYPES = (
    MethodDecl, ConstructorDecl, CompactConstructorDecl, Initializer,
)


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


def report(findings: Iterable[Finding]) -> Outcome:
    """Make the outcome of a rule that judged a file.

    Args:
        findings: The places where the file breaks the rule, perhaps
            none.

    Returns:
        An applicable outcome with the findings.
    """
    return Outcome(True, tuple(findings))


def combine(outcomes: Iterable[Outcome]) -> Outcome:
    """Join the outcomes of the parts of a file.

    Args:
        outcomes: The outcomes, in order.

    Returns:
        Applicable when any part was, with every finding in order.
    """
    applicable = False
    findings: list[Finding] = []
    for outcome in outcomes:
        applicable = applicable or outcome.applicable
        findings.extend(outcome.findings)
    return Outcome(applicable, tuple(findings))


def _at(source: Source, offset: int, detail: str) -> Finding:
    line, column = source.parsed.decoded.lines.position(offset)
    return Finding(line, column, detail)


def at_token(source: Source, token: Token, detail: str) -> Finding:
    """Make a finding at the first character of a token.

    Args:
        source: The file.
        token: A token of the file.
        detail: What is wrong, naming things and quoting no value.

    Returns:
        The finding.
    """
    return _at(source, token.start, detail)


def at_node(source: Source, node: Node, detail: str) -> Finding:
    """Make a finding at the first token of a node.

    A node with no token, which is the unit of an empty file, is at line
    1, column 1.

    Args:
        source: The file.
        node: A node of the file.
        detail: What is wrong, naming things and quoting no value.

    Returns:
        The finding.
    """
    tokens = source.parsed.tokens
    offset = tokens[node.first].start if node.first < len(tokens) else 0
    return _at(source, offset, detail)


class Rule(ABC):
    """The base of every rule.

    Set `rule_id` and write `check_source`.

    Attributes:
        rule_id: The full identifier, such as `JAV-LAY-001`.
        profiles: The profile letters the rule applies to.
        states: The states of a file the rule judges (Java decision
            005): "parsed", "newer", "not-parsed" or "not-utf8". The
            default is "parsed".
        judges_unparsed: Older shorthand for "every state". A rule that
            sets it is judged on a file in any state. New rules set
            `states`.
        limits: The three tunable limits in force (Java decision 010).
    """

    rule_id: str = ""
    profiles: tuple[str, ...] = ALL_PROFILES
    states: tuple[str, ...] = (PARSED,)
    judges_unparsed: bool = False

    def __init__(self, limits: config.Thresholds | None = None) -> None:
        """Make the rule with the limits in force.

        Args:
            limits: The three tunable limits; the defaults when None.
                Only the three rules that use them read them.
        """
        self.limits = limits if limits is not None else config.Thresholds()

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
            profile: The declared profile, or None.

        Returns:
            True when the profile is one of the rule's. A file with no
            profile is judged by the rules for all profiles only.
        """
        if profile is None:
            return set(self.profiles) == set(ALL_PROFILES)
        return LETTERS[profile] in self.profiles

    def judges(self, state: str) -> bool:
        """Say whether the rule judges a file in this state.

        Args:
            state: The state of the file.

        Returns:
            True when the state is one of the rule's.
        """
        return self.judges_unparsed or state in self.states

    @final
    def check(self, source: Source) -> Outcome:
        """Judge one file.

        Rules do not override this.

        Args:
            source: The file.

        Returns:
            Not applicable for a kind the rule is not for, and for a
            state the rule does not judge, or else what the hook gave.
        """
        if not self.applies_to(source.profile):
            return Outcome()
        if not self.judges(source.parsed.state):
            return Outcome()
        return self.check_source(source)

    @abstractmethod
    def check_source(self, source: Source) -> Outcome:
        """Judge one file.

        A rule writes this, or the hook of one of the other bases.

        Args:
            source: The file being judged.
        """


class TokenRule(Rule):
    """A rule about the tokens and the comments.

    Write `check_tokens`. A file that is not "parsed" has no tokens, so
    the rule is not applicable to it.
    """

    @final
    def check_source(self, source: Source) -> Outcome:
        """Give the hook the tokens and the comments.

        Args:
            source: The file being judged.

        Returns:
            What the hook gave, or not applicable when there are no
            tokens.
        """
        parsed = source.parsed
        if parsed.unit is None:
            return Outcome()
        found = Lexed(parsed.tokens, parsed.comments, None, None)
        return self.check_tokens(found, source)

    @abstractmethod
    def check_tokens(self, found: Lexed, source: Source) -> Outcome:
        """Judge the tokens of one file.

        Args:
            found: The tokens and the comments, with no error.
            source: The file being judged.
        """


class TreeRule(Rule):
    """A rule about the compilation unit.

    Write `check_tree`. A file that is not "parsed" has no tree, so the
    rule is not applicable to it.
    """

    @final
    def check_source(self, source: Source) -> Outcome:
        """Give the hook the compilation unit.

        Args:
            source: The file being judged.

        Returns:
            What the hook gave, or not applicable when there is no tree.
        """
        unit = source.parsed.unit
        if unit is None:
            return Outcome()
        return self.check_tree(unit, source)

    @abstractmethod
    def check_tree(self, unit: CompilationUnit, source: Source) -> Outcome:
        """Judge the tree of one file.

        Args:
            unit: The compilation unit.
            source: The file being judged.
        """


def _matches(
    unit: CompilationUnit, kinds: tuple[type[Node], ...]
) -> Iterator[tuple[Node, tuple[Node, ...]]]:
    """Walk the unit and keep the nodes of the kinds, with their parents."""
    for found, parents in nodes.walk(unit):
        if isinstance(found, kinds):
            yield found, parents


def _types_of(parents: tuple[Node, ...]) -> tuple[TypeDecl, ...]:
    """The type declarations among the parents, outermost first."""
    return tuple(item for item in parents if isinstance(item, TypeDecl))


def _judged(
    unit: CompilationUnit,
    kinds: tuple[type[Node], ...],
    judge: Callable[[Node, tuple[Node, ...]], Outcome],
) -> Outcome:
    """Give each matching node to the judge and combine what it says."""
    return combine(
        judge(found, parents) for found, parents in _matches(unit, kinds)
    )


class NodeRule(TreeRule):
    """A rule about the nodes of some kinds.

    Write `check_node`. Set `node_types` to the kinds to judge.

    Attributes:
        node_types: The node classes the hook is called for. A node of a
            subclass is included.
    """

    node_types: tuple[type[Node], ...] = ()

    @final
    def check_tree(self, unit: CompilationUnit, source: Source) -> Outcome:
        """Call the hook on each node of the kinds, in document order.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The combined outcome, not applicable when no node is of the
            kinds.
        """
        return _judged(
            unit,
            self.node_types,
            lambda found, parents: self.check_node(found, parents, source),
        )

    @abstractmethod
    def check_node(
        self, node: Node, parents: tuple[Node, ...], source: Source
    ) -> Outcome:
        """Judge one node.

        Args:
            node: The node.
            parents: The nodes around it, from the compilation unit to
                its direct parent.
            source: The file being judged.
        """


class TypeRule(TreeRule):
    """A rule about each type declaration.

    Write `check_type`. Every class, interface, enum, record and annotation
    declaration in the tree is visited, nested and local ones included.
    """

    @final
    def check_tree(self, unit: CompilationUnit, source: Source) -> Outcome:
        """Call the hook on each type declaration, in document order.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The combined outcome, not applicable when there is no type.
        """
        return _judged(
            unit,
            (TypeDecl,),
            lambda found, parents: self.check_type(
                found, _types_of(parents), source
            ),
        )

    @abstractmethod
    def check_type(
        self,
        declaration: TypeDecl,
        enclosing: tuple[TypeDecl, ...],
        source: Source,
    ) -> Outcome:
        """Judge one type declaration.

        Args:
            declaration: The type.
            enclosing: The type declarations around it, outermost
                first. The body of an anonymous class is not a type
                declaration and is left out.
            source: The file being judged.
        """


class MemberRule(TreeRule):
    """A rule about each method, constructor and initialiser.

    Write `check_member`. A compact constructor counts as a constructor.
    """

    @final
    def check_tree(self, unit: CompilationUnit, source: Source) -> Outcome:
        """Call the hook on each member, in document order.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            The combined outcome, not applicable when there is no
            member.
        """
        return _judged(
            unit,
            MEMBER_TYPES,
            lambda found, parents: self.check_member(
                found, _types_of(parents), source
            ),
        )

    @abstractmethod
    def check_member(
        self,
        member: Node,
        enclosing: tuple[TypeDecl, ...],
        source: Source,
    ) -> Outcome:
        """Judge one method, constructor or initialiser.

        Args:
            member: The member.
            enclosing: The type declarations around it, outermost
                first. The body of an anonymous class is not a type
                declaration and is left out.
            source: The file being judged.
        """
