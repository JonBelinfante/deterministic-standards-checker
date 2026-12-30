# python-kind: library
"""More rules on the flow of control: stray `;`, `switch`, `=`.

A finding is at the first token of the thing it names, which each rule
says. The details name the shape and never print a value of the file.
"""

__all__ = ["Flow008", "Flow009", "Flow010", "Flow011", "RULES"]

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from functools import partial
import itertools
from typing import override

from javacheck import declared_types, jdk, nodes, shapes, switch_labels
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax.tokens import Token
from javacheck.syntax.tree_base import Node, child_nodes
from javacheck.syntax.tree_decls import (
    CommentRef,
    CompilationUnit,
    EnumConstant,
    EnumDecl,
    ImportDecl,
    PackageDecl,
    TypeDecl,
)
from javacheck.syntax.tree_exprs import (
    AndChain,
    Assignment,
    BinaryChain,
    ClassCreation,
    Conditional,
    EqualityChain,
    Lambda,
    Literal,
    Parenthesized,
    RelationalChain,
)
from javacheck.syntax.tree_stmts import (
    Block,
    DoStatement,
    EmptyStatement,
    ForStatement,
    IfChain,
    LabeledStatement,
    SwitchCase,
    SwitchStatement,
    WhileStatement,
)

_TEXTS = ("string", "textblock")
_COMPARISONS = (EqualityChain, RelationalChain)
_BOXED = frozenset(
    (
        "Integer",
        "Long",
        "Short",
        "Byte",
        "Character",
        "Boolean",
        "Float",
        "Double",
    )
)
type _Spelling = Callable[[int], str]


def _text(source: Source, index: int) -> str:
    # Give the text of a token.
    return source.parsed.tokens[index].text


def _outcome(
    *, judged: bool, findings: Iterable[base.Finding]
) -> base.Outcome:
    # Make the outcome of a rule that has nothing to judge in some
    # files.
    return base.Outcome(judged, tuple(findings))


def _inner(node: Node) -> Node:
    # Look through the brackets round an expression.
    while isinstance(node, Parenthesized):
        node = node.expression
    return node


# FLOW-008: a stray semicolon.

_STATEMENT_PARENTS = (Block, SwitchCase, LabeledStatement)


def _is_scope(node: Node) -> bool:
    # Say whether a node holds members or declarations between braces.
    if isinstance(node, EnumConstant):
        return node.members is not None
    if isinstance(node, ClassCreation):
        return node.body is not None
    return isinstance(node, (CompilationUnit, TypeDecl))


def _semicolons(tokens: Sequence[Token], start: int, stop: int) -> list[int]:
    return [
        index
        for index in range(start, stop)
        if tokens[index].kind == "sep" and tokens[index].text == ";"
    ]


def _uncovered(
    scope: Node, tokens: Sequence[Token]
) -> list[tuple[int, Node | None]]:
    # Give each `;` of a scope that no part of the scope holds.
    #
    # The tree has no node for a `;` between members, after an import or
    # after a top-level type, so the tokens that lie between the parts
    # of
    # the scope are read. Each comes with the part before it.
    first, last = scope.first, scope.last
    if isinstance(scope, CompilationUnit):
        first, last = 0, len(tokens) - 1
    parts = sorted(
        (
            part
            for part in child_nodes(scope)
            if not isinstance(part, CommentRef)
        ),
        key=lambda part: part.first,
    )
    found: list[tuple[int, Node | None]] = []
    start = first
    previous: Node | None = None
    for part in parts:
        found.extend(
            (index, previous)
            for index in _semicolons(tokens, start, part.first)
        )
        start = max(start, part.last + 1)
        previous = part
    found.extend(
        (index, previous) for index in _semicolons(tokens, start, last + 1)
    )
    return found


def _after_the_constants(
    scope: Node, found: list[tuple[int, Node | None]]
) -> list[tuple[int, Node | None]]:
    # Drop the `;` that ends the list of constants of an enum.
    if not isinstance(scope, EnumDecl) or not found:
        return found
    first_member = scope.members[0].first if scope.members else scope.last
    return found[1:] if found[0][0] < first_member else found


def _is_judged(scope: Node, index: int, previous: Node | None) -> bool:
    # Say whether a `;` of a scope is one of the forms the rule names.
    #
    # A `;` after the package declaration or between two imports is not.
    if not isinstance(scope, CompilationUnit):
        return True
    if previous is None or isinstance(previous, PackageDecl):
        return False
    return not (
        isinstance(previous, ImportDecl)
        and any(item.first > index for item in scope.imports)
    )


def _stray_detail(scope: Node, previous: Node | None) -> str:
    if not isinstance(scope, CompilationUnit):
        return "this semicolon stands between the members of a type"
    if isinstance(previous, TypeDecl):
        return "this semicolon follows a top-level type"
    return "this semicolon follows an import"


def _stray(scope: Node, tokens: Sequence[Token]) -> dict[int, str]:
    found = _after_the_constants(scope, _uncovered(scope, tokens))
    return {
        index: _stray_detail(scope, previous)
        for index, previous in found
        if _is_judged(scope, index, previous)
    }


class Flow008(base.TreeRule):
    """JAV-FLOW-008: no empty statement and no stray semicolon."""

    rule_id = "JAV-FLOW-008"

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        strays = _stray(unit, tokens)
        for item, parents in nodes.walk(unit):
            if _is_scope(item):
                strays.update(_stray(item, tokens))
            elif isinstance(item, EmptyStatement) and isinstance(
                parents[-1], _STATEMENT_PARENTS
            ):
                strays[item.first] = "this semicolon is a statement by itself"
        return base.report(
            base.at_token(source, tokens[index], strays[index])
            for index in sorted(strays)
        )


# FLOW-009: a `switch` statement over strings or enum constants has a
# default.


def _is_null(label: Node) -> bool:
    return isinstance(label, Literal) and label.kind == "null"


def _only_texts(switch: Node) -> bool:
    # Say whether the switch has labels and all of them are string
    # literals.
    #
    # A `case null` label is not counted.
    labels = itertools.chain.from_iterable(
        case.labels for case in switch.cases
    )
    found = [label for label in labels if not _is_null(label)]
    return bool(found) and all(
        isinstance(label, Literal) and label.kind in _TEXTS for label in found
    )


def _leaves_a_constant_out(
    switch: Node, enums: Sequence[EnumDecl], spelling: _Spelling
) -> bool:
    # Say whether the labels name constants of an enum, and not all of
    # them.
    fitting = [
        enum
        for enum in enums
        if switch_labels.all_constants_of(switch, enum, spelling)
    ]
    return bool(fitting) and not any(
        switch_labels.covers(switch, enum, spelling) for enum in fitting
    )


def _lacks_default(
    switch: Node, enums: Sequence[EnumDecl], spelling: _Spelling
) -> bool:
    # Say whether a switch over strings or enum constants has no
    # default.
    if switch_labels.has_default(switch):
        return False
    return _only_texts(switch) or _leaves_a_constant_out(
        switch, enums, spelling
    )


class Flow009(base.TreeRule):
    """JAV-FLOW-009: a `switch` on strings or enums has a `default`."""

    rule_id = "JAV-FLOW-009"

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        spelling = partial(_text, source)
        found = list(nodes.below(unit))
        enums = [item for item in found if isinstance(item, EnumDecl)]
        switches = [
            item for item in found if isinstance(item, SwitchStatement)
        ]
        detail = (
            "this switch statement over strings or enum constants has "
            "no default"
        )
        return _outcome(
            judged=bool(switches),
            findings=(
                base.at_node(source, switch, detail)
                for switch in switches
                if _lacks_default(switch, enums, spelling)
            ),
        )


# FLOW-010: no assignment in a condition.


def _conditions(node: Node) -> list[Node]:
    # Give the conditions that a statement or an expression owns.
    if isinstance(node, IfChain):
        return [branch.condition for branch in node.branches]
    if isinstance(node, (WhileStatement, DoStatement, Conditional)):
        return [node.condition]
    if isinstance(node, ForStatement) and node.condition is not None:
        return [node.condition]
    return []


def _inside(node: Node) -> list[Node]:
    # Give the parts of a node that are in the same condition.
    #
    # A lambda has none, and the body of an anonymous class is left out.
    if isinstance(node, Lambda):
        return []
    parts = child_nodes(node)
    if isinstance(node, ClassCreation) and node.body:
        return [
            part for part in parts if not any(part is one for one in node.body)
        ]
    return list(parts)


def _assignments(condition: Node) -> list[Assignment]:
    # Give the assignments in a condition, at any depth.
    found: list[Assignment] = []
    pending = [condition]
    while pending:
        item = pending.pop()
        if isinstance(item, Assignment):
            found.append(item)
        pending.extend(reversed(_inside(item)))
    return found


def _comparisons(condition: Node) -> list[BinaryChain]:
    # Give the comparisons a condition is made of, or none.
    #
    # The condition is a comparison, or comparisons joined by `&&`, with
    # brackets looked through; anything else gives no comparison.
    top = _inner(condition)
    parts = top.operands if isinstance(top, AndChain) else (top,)
    comparisons = [_inner(part) for part in parts]
    if all(isinstance(part, _COMPARISONS) for part in comparisons):
        return comparisons
    return []


def _read_idiom(condition: Node) -> list[Assignment]:
    # Give the assignments that the read idiom of a loop allows.
    #
    # The condition is the idiom when it is one comparison, or
    # comparisons
    # joined by `&&`. An assignment is allowed when it is a direct
    # operand
    # of such a comparison. For any other condition, none is.
    comparisons = _comparisons(condition)
    if not comparisons:
        return []
    operands = [
        _inner(item)
        for item in itertools.chain.from_iterable(
            part.operands for part in comparisons
        )
    ]
    return [item for item in operands if isinstance(item, Assignment)]


def _holds_assignment(outer: Assignment, found: Sequence[Assignment]) -> bool:
    # Say whether another assignment is written inside this one.
    return any(outer.first < item.first <= outer.last for item in found)


def _faulty(node: Node, condition: Node) -> list[Assignment]:
    found = _assignments(condition)
    if not isinstance(node, (WhileStatement, DoStatement)):
        return found
    allowed = {item.first for item in _read_idiom(condition)}
    return [
        item
        for item in found
        if item.first not in allowed or _holds_assignment(item, found)
    ]


def _owned_conditions(unit: CompilationUnit) -> Iterator[tuple[Node, Node]]:
    # Each node of a unit, paired with each condition it holds.
    for item in nodes.below(unit):
        for condition in _conditions(item):
            yield item, condition


class Flow010(base.TreeRule):
    """JAV-FLOW-010: a branch or loop condition has no assignment."""

    rule_id = "JAV-FLOW-010"

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        owners = list(_owned_conditions(unit))
        faulty = itertools.chain.from_iterable(
            _faulty(item, condition) for item, condition in owners
        )
        found = {assignment.first for assignment in faulty}
        detail = "this condition contains an assignment"
        return _outcome(
            judged=bool(owners),
            findings=(
                base.at_token(source, tokens[index], detail)
                for index in sorted(found)
            ),
        )


# FLOW-011: `==` and `!=` do not compare two boxed values.


def _simple_name(node: Node, spelling: _Spelling) -> str | None:
    # Give `x` for the operand `x` or `this.x`, and None for any other.
    written = shapes.target_of(_inner(node), spelling)
    if written is None:
        return None
    name = written.removeprefix("this.")
    return None if "." in name else name


def _is_boxed(text: str, names: jdk.JdkNames) -> bool:
    # Say whether a written type is a boxed type of the JDK.
    parts = text.split(".")
    if parts[-1] not in _BOXED:
        return False
    if len(parts) == 1:
        return names.is_jdk_name(parts[0], jdk.JAVA_LANG)
    return jdk.is_qualified_jdk_name(parts, jdk.JAVA_LANG)


def _has_boxed_type(
    types: Mapping[str, Sequence[str]],
    names: jdk.JdkNames,
    spelling: _Spelling,
    tokens: Sequence[Token],
    operand: Node,
) -> bool:
    # Say whether every declaration of the name an operand is is boxed.
    #
    # An operand in its own brackets is not a simple name here.
    if (
        tokens[operand.first - 1].text == "("
        and tokens[operand.last + 1].text == ")"
    ):
        return False
    name = _simple_name(operand, spelling)
    texts = types.get(name, ()) if name is not None else ()
    return bool(texts) and all(_is_boxed(text, names) for text in texts)


def _boxed_places(
    chains: Sequence[BinaryChain], boxed: Callable[[Node], bool]
) -> Iterator[Node]:
    # Give each chain whose first comparison is of two boxed operands.
    #
    # Only the first pair of a chain compares two names: a next one
    # compares the result of the first, which is not boxed.
    for chain in chains:
        if boxed(chain.operands[0]) and boxed(chain.operands[1]):
            yield chain


class Flow011(base.TreeRule):
    """JAV-FLOW-011: `==` and `!=` do not compare two boxed values."""

    rule_id = "JAV-FLOW-011"

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        spelling = partial(_text, source)
        types = declared_types.declared_types(unit, spelling)
        names = jdk.JdkNames(
            unit, [token.text for token in source.parsed.tokens]
        )

        boxed = partial(
            _has_boxed_type, types, names, spelling, source.parsed.tokens
        )
        chains = [
            item
            for item in nodes.below(unit)
            if isinstance(item, EqualityChain)
        ]
        detail = "this comparison compares two boxed values by identity"
        places = _boxed_places(chains, boxed)
        return _outcome(
            judged=bool(chains),
            findings=(base.at_node(source, place, detail) for place in places),
        )


RULES: tuple[type[base.Rule], ...] = (Flow008, Flow009, Flow010, Flow011)
