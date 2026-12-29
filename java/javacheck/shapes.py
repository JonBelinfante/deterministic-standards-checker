# python-kind: library
"""Facts about chains of `if`, switch arms and loops.

An answer says what is there and judges nothing. A rule applies its own
threshold and its own reading to it. A name in the tree is the index of
a token, so each question that compares names takes `spelling`, a
function from a token index to the text of that token.
"""

__all__ = [
    "AddLoop",
    "Arm",
    "SwitchArms",
    "add_loop",
    "chain_branches",
    "is_else_if_chain",
    "switch_arms",
    "target_of",
]

from collections.abc import Callable
from dataclasses import dataclass

from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import (
    Assignment,
    CallLink,
    FieldLink,
    MemberChain,
    NameExpression,
    ThisExpression,
)
from javacheck.syntax.tree_stmts import (
    Block,
    BreakStatement,
    DefaultLabel,
    ExpressionStatement,
    ForEachStatement,
    IfChain,
    ReturnStatement,
    SwitchCase,
    SwitchExpression,
    SwitchStatement,
    ThrowStatement,
)

type Spelling = Callable[[int], str]
ADD = "add"


@dataclass(frozen=True)
class Arm:
    """What one arm of a switch holds.

    Attributes:
        statement: The one statement of the arm, with the braces of an
            arrow arm and a last unlabelled `break;` of a colon arm left
            out. None when the arm has no statement or more than one.
        breaks: True when a colon arm ends with an unlabelled `break;`.
    """

    statement: Node | None
    breaks: bool


@dataclass(frozen=True)
class SwitchArms:
    """The arms of a switch that are all returns or all assignments.

    Attributes:
        kind: "return" when every arm is a return with a value or a
            throw, and at least one is a return; "assign" when every arm
            is an assignment or a throw, and at least one is an
            assignment to `target`.
        target: The assigned variable or field as text, such as `x` or
            `this.x`; None for "return".
        has_default: True when an arm has a `default` label.
    """

    kind: str
    target: str | None
    has_default: bool


@dataclass(frozen=True)
class AddLoop:
    """An enhanced `for` loop that only adds to a list.

    Attributes:
        list_name: The simple name the loop adds to.
        guarded: True when the add is the one statement of a lone `if`
            with no `else if` and no `else`.
    """

    list_name: str
    guarded: bool


def chain_branches(statement: Node) -> tuple[Node, ...]:
    """Give the branches of an `if`, each `else if` after it.

    Args:
        statement: Any node.

    Returns:
        The branches in order, the `if` first, or an empty tuple when
        the node is not an `if`. A lone `if` has one branch; an `else`
        inside braces is not a branch of the chain.
    """
    return statement.branches if isinstance(statement, IfChain) else ()


def is_else_if_chain(statement: Node) -> bool:
    """Say whether a node is an `if` with at least one `else if`.

    Args:
        statement: Any node.

    Returns:
        True for an `if` followed by one `else if` or more, and False
        for a lone `if`, an `if` with only an `else`, and any other
        node.
    """
    return len(chain_branches(statement)) >= 2


def _unwrapped(body: tuple[Node, ...]) -> tuple[Node, ...]:
    if len(body) == 1 and isinstance(body[0], Block):
        return body[0].statements
    return body


def _arm(case: SwitchCase) -> Arm:
    statements = _unwrapped(case.body)
    last = statements[-1] if statements else None
    breaks = (
        not case.is_arrow
        and isinstance(last, BreakStatement)
        and last.label is None
    )
    if breaks:
        statements = statements[:-1]
    one = statements[0] if len(statements) == 1 else None
    return Arm(one, breaks)


def _head_of(root: Node, spelling: Spelling) -> str | None:
    if isinstance(root, ThisExpression):
        return "this"
    if isinstance(root, NameExpression):
        return spelling(root.name)
    return None


def target_of(expression: Node, spelling: Spelling) -> str | None:
    """Spell the variable or field an assignment writes.

    Args:
        expression: The left side of an assignment.
        spelling: The text of a token, from its index.

    Returns:
        `x` for a simple name, `this.x` or `a.b` for a name or `this`
        followed by field links only, and None for anything else, such
        as an array element or a call.
    """
    if isinstance(expression, NameExpression):
        return spelling(expression.name)
    if not isinstance(expression, MemberChain) or not all(
        isinstance(link, FieldLink) for link in expression.links
    ):
        return None
    head = _head_of(expression.root, spelling)
    if head is None:
        return None
    return ".".join(
        [head] + [spelling(link.name) for link in expression.links]
    )


def _written(statement: Node, spelling: Spelling) -> str | None:
    if not isinstance(statement, ExpressionStatement):
        return None
    if not isinstance(statement.expression, Assignment):
        return None
    return target_of(statement.expression.target, spelling)


def _is_return(arm: Arm) -> bool:
    return isinstance(arm.statement, ReturnStatement) and (
        arm.statement.value is not None and not arm.breaks
    )


def _is_throw(arm: Arm) -> bool:
    return isinstance(arm.statement, ThrowStatement) and not arm.breaks


def _has_default(cases: tuple[SwitchCase, ...]) -> bool:
    return any(
        case.is_default
        or any(isinstance(label, DefaultLabel) for label in case.labels)
        for case in cases
    )


def _arm_target(
    arm: Arm, case: SwitchCase, *, last: bool, spelling: Spelling
) -> str | None:
    if not case.is_arrow and not (arm.breaks or last):
        return None
    return _written(arm.statement, spelling) if arm.statement else None


def _assigned(
    arms: list[Arm], cases: tuple[SwitchCase, ...], spelling: Spelling
):
    # Give the common target of the assigning arms, or None.
    targets = set()
    for position, arm in enumerate(arms):
        if _is_throw(arm):
            continue
        last = position == len(arms) - 1
        target = _arm_target(
            arm, cases[position], last=last, spelling=spelling
        )
        if target is None:
            return None
        targets.add(target)
    return targets.pop() if len(targets) == 1 else None


def _returned(arms: list[Arm]) -> bool:
    return all(_is_return(arm) or _is_throw(arm) for arm in arms) and any(
        _is_return(arm) for arm in arms
    )


def switch_arms(statement: Node, spelling: Spelling) -> SwitchArms | None:
    """Say whether the arms of a switch all return or all assign.

    A colon arm that assigns must end with `break;`, unless it is the
    last arm. An arm with no statement, such as the first of
    `case A: case B:`, or with two statements, is neither. A guard on a
    case is not looked at.

    Args:
        statement: Any node.
        spelling: The text of a token, from its index.

    Returns:
        The kind, the assigned target and whether there is a default
        arm; None when the node is not a switch, has no arm, or its
        arms are not all of one kind.
    """
    if not isinstance(statement, (SwitchStatement, SwitchExpression)):
        return None
    cases = statement.cases
    arms = [_arm(case) for case in cases]
    default = _has_default(cases)
    if _returned(arms):
        return SwitchArms("return", None, default)
    target = _assigned(arms, cases, spelling) if arms else None
    if target is None:
        return None
    return SwitchArms("assign", target, default)


def _is_add(link: Node, spelling: Spelling) -> bool:
    return (
        isinstance(link, CallLink)
        and spelling(link.name) == ADD
        and len(link.arguments) == 1
        and link.type_arguments is None
    )


def _add_target(statement: Node, spelling: Spelling) -> str | None:
    if not isinstance(statement, ExpressionStatement):
        return None
    call = statement.expression
    if not (
        isinstance(call, MemberChain) and isinstance(call.root, NameExpression)
    ):
        return None
    if len(call.links) != 1 or not _is_add(call.links[0], spelling):
        return None
    return spelling(call.root.name)


def _only(statement: Node) -> Node | None:
    if isinstance(statement, Block):
        return (
            statement.statements[0] if len(statement.statements) == 1 else None
        )
    return statement


def add_loop(statement: Node, spelling: Spelling) -> AddLoop | None:
    """Say whether a loop only adds to a list.

    The loop is an enhanced `for`. Its body, with or without braces, is
    `name.add(expression);` alone, or one `if` with one branch and no
    `else` whose body is that statement alone.

    Args:
        statement: Any node.
        spelling: The text of a token, from its index.

    Returns:
        The name of the list and whether an `if` guards the add; None
        when the node is another kind of loop or the body does more.
    """
    if not isinstance(statement, ForEachStatement):
        return None
    body = _only(statement.body)
    guarded = isinstance(body, IfChain)
    if guarded:
        if len(body.branches) != 1 or body.otherwise is not None:
            return None
        body = _only(body.branches[0].body)
    name = _add_target(body, spelling) if body is not None else None
    return None if name is None else AddLoop(name, guarded)
