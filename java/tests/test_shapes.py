# python-kind: test
"""An if chain, switch arms that return or assign, an adding loop."""

import unittest

from javacheck import shapes
from javacheck.syntax import tree as t

WORDS = ["x", "y", "add", "remove", "list", "item", "a", "b"]


def spelling(index):
    """Spell a token of the fixed word list.

    Args:
        index: The index of the token.

    Returns:
        The word at that index.
    """
    return WORDS[index]


def at(word):
    """Find the token index of a word of the fixed word list.

    Args:
        word: The word to find.

    Returns:
        The index of the word.
    """
    return WORDS.index(word)


def name(word):
    """Make a `NameExpression` node.

    Args:
        word: The name to use.

    Returns:
        The `NameExpression` node.
    """
    return t.NameExpression(0, 0, at(word))


def value():
    """Make a `ThisExpression` node.

    Returns:
        The `ThisExpression` node.
    """
    return t.ThisExpression(0, 0)


def empty():
    """Make an `EmptyStatement` node.

    Returns:
        The `EmptyStatement` node.
    """
    return t.EmptyStatement(0, 0)


def block(*statements):
    """Make a `Block` node.

    Args:
        *statements: The statements of the body.

    Returns:
        The `Block` node.
    """
    return t.Block(0, 0, tuple(statements))


def branch(body=None):
    """Make an `IfBranch` node.

    Args:
        body: The body statement.

    Returns:
        The `IfBranch` node.
    """
    return t.IfBranch(0, 0, value(), body or block())


def chain(count, otherwise=None):
    """Make an `IfChain` node.

    Args:
        count: How many parameters it has.
        otherwise: The statement after else, or None.

    Returns:
        The `IfChain` node.
    """
    return t.IfChain(0, 0, tuple(branch() for _ in range(count)), otherwise)


def ret(has_value=True):
    """Make a `ReturnStatement` node.

    Args:
        has_value: Whether the return has a value.

    Returns:
        The `ReturnStatement` node.
    """
    return t.ReturnStatement(0, 0, value() if has_value else None)


def throw():
    """Make a `ThrowStatement` node.

    Returns:
        The `ThrowStatement` node.
    """
    return t.ThrowStatement(0, 0, value())


def assign(word="x"):
    """Make an `ExpressionStatement` node.

    Args:
        word: The name to use.

    Returns:
        The `ExpressionStatement` node.
    """
    return t.ExpressionStatement(
        0, 0, t.Assignment(0, 0, name(word), 0, value())
    )


def arrow(*body, labels=(), default=False):
    """Make a `SwitchCase` node.

    Args:
        *body: The body statement.
        labels: The labels of the case.
        default: Whether the case is the default.

    Returns:
        The `SwitchCase` node.
    """
    return t.SwitchCase(0, 0, tuple(labels), None, True, tuple(body), default)


def colon(*body, labels=(), default=False):
    """Make a `SwitchCase` node.

    Args:
        *body: The body statement.
        labels: The labels of the case.
        default: Whether the case is the default.

    Returns:
        The `SwitchCase` node.
    """
    return t.SwitchCase(0, 0, tuple(labels), None, False, tuple(body), default)


def brk(label=None):
    """Make a `BreakStatement` node.

    Args:
        label: The label of the break, or None.

    Returns:
        The `BreakStatement` node.
    """
    return t.BreakStatement(0, 0, label)


def switch(*cases, expression=False):
    """Make a switch statement, or a switch expression.

    Args:
        *cases: The cases of the switch.
        expression: Whether to make a switch expression.

    Returns:
        The switch node.
    """
    kind = t.SwitchExpression if expression else t.SwitchStatement
    return kind(0, 0, value(), tuple(cases))


def call(word, link="add", arguments=1, type_arguments=None):
    """Make an `ExpressionStatement` node.

    Args:
        word: The name to use.
        link: The name of the method called.
        arguments: The arguments of the creation.
        type_arguments: The type arguments of the call, or None.

    Returns:
        The `ExpressionStatement` node.
    """
    link = t.CallLink(
        0,
        0,
        type_arguments,
        at(link),
        tuple(value() for _ in range(arguments)),
    )
    return t.ExpressionStatement(
        0, 0, t.MemberChain(0, 0, name(word), (link,))
    )


def loop(body):
    """Make an enhanced for statement around a body.

    Args:
        body: The body of the loop.

    Returns:
        The loop node.
    """
    return t.ForEachStatement(0, 0, None, value(), at("item"), value(), body)


def guard(*branches, otherwise=None):
    """Make an `IfChain` node.

    Args:
        *branches: How many branches the statement has.
        otherwise: The statement after else, or None.

    Returns:
        The `IfChain` node.
    """
    return t.IfChain(
        0,
        0,
        tuple(t.IfBranch(0, 0, value(), branch) for branch in branches),
        otherwise,
    )


class TheIfChain(unittest.TestCase):
    def test_branches_and_else_if_chains(self):
        # node, number of branches, an else-if chain
        rows = [
            (chain(1), 1, False),
            (chain(2), 2, True),
            (chain(5), 5, True),
            (chain(1, otherwise=block()), 1, False),
            (chain(3, otherwise=block()), 3, True),
            # An else with an if inside braces is no else if.
            (chain(1, otherwise=block(chain(1))), 1, False),
            (block(), 0, False),
            (empty(), 0, False),
        ]
        for node, count, is_chain in rows:
            with self.subTest(node=node, count=count):
                self.assertEqual(len(shapes.chain_branches(node)), count)
                self.assertIs(shapes.is_else_if_chain(node), is_chain)


class TheTarget(unittest.TestCase):
    def test_what_an_assignment_writes(self):
        field = t.FieldLink(0, 0, at("y"))
        index = t.IndexLink(0, 0, value())
        rows = [
            (name("x"), "x"),
            (t.MemberChain(0, 0, t.ThisExpression(0, 0), (field,)), "this.y"),
            (t.MemberChain(0, 0, name("a"), (field, field)), "a.y.y"),
            (t.MemberChain(0, 0, name("a"), (index,)), None),
            (t.MemberChain(0, 0, name("a"), (field, index)), None),
            (t.MemberChain(0, 0, t.SuperExpression(0, 0), (field,)), None),
            (t.UnqualifiedCall(0, 0, at("x"), ()), None),
        ]
        for node, expected in rows:
            with self.subTest(node=node):
                self.assertEqual(shapes.target_of(node, spelling), expected)


CALL_STATEMENT = t.ExpressionStatement(
    0, 0, t.UnqualifiedCall(0, 0, at("x"), ())
)
ARM_LOOK_ALIKES = {
    "not a switch": chain(2),
    "no arm": switch(),
    "a return with no value": switch(arrow(ret(False))),
    "only throws": switch(arrow(throw()), arrow(throw())),
    "a return and an assignment": switch(
        arrow(ret()), arrow(assign())
    ),
    "two targets": switch(arrow(assign("x")), arrow(assign("y"))),
    "a call": switch(arrow(CALL_STATEMENT)),
    "an array element": switch(
        arrow(
            t.ExpressionStatement(
                0,
                0,
                t.Assignment(
                    0,
                    0,
                    t.MemberChain(
                        0, 0, name("a"), (t.IndexLink(0, 0, value()),)
                    ),
                    0,
                    value(),
                ),
            )
        )
    ),
    "two statements": switch(arrow(block(assign(), assign()))),
    "an empty arm": switch(colon(), colon(ret())),
    "falls through": switch(colon(assign()), colon(assign(), brk())),
    "a labelled break": switch(
        colon(assign(), brk(0)), colon(assign())
    ),
    "a return before a break": switch(colon(ret(), brk())),
    "a throw before a break": switch(colon(throw(), brk())),
    "an empty arrow block": switch(arrow(block())),
}


class TheSwitchArms(unittest.TestCase):
    def arms(self, node):
        return shapes.switch_arms(node, spelling)

    def test_arrow_arms_that_return(self):
        node = switch(arrow(ret()), arrow(throw()), arrow(ret(), default=True))
        self.assertEqual(
            self.arms(node), shapes.SwitchArms("return", None, True)
        )

    def test_the_arms_of_a_switch_expression_count_too(self):
        node = switch(arrow(block(ret())), expression=True)
        self.assertEqual(
            self.arms(node), shapes.SwitchArms("return", None, False)
        )

    def test_colon_arms_that_return(self):
        node = switch(colon(ret()), colon(ret(), default=True))
        self.assertEqual(
            self.arms(node), shapes.SwitchArms("return", None, True)
        )

    def test_a_default_label_among_the_labels_is_a_default(self):
        label = t.DefaultLabel(0, 0)
        node = switch(arrow(ret(), labels=(value(), label)))
        self.assertTrue(self.arms(node).has_default)

    def test_arrow_arms_that_assign(self):
        node = switch(
            arrow(assign()), arrow(throw()), arrow(assign(), default=True)
        )
        self.assertEqual(
            self.arms(node), shapes.SwitchArms("assign", "x", True)
        )

    def test_colon_arms_that_assign_end_with_a_break_except_the_last(self):
        node = switch(colon(assign(), brk()), colon(assign()))
        self.assertEqual(
            self.arms(node), shapes.SwitchArms("assign", "x", False)
        )

    def test_a_braced_arm_is_one_statement(self):
        node = switch(arrow(block(assign())), arrow(block(assign())))
        self.assertEqual(self.arms(node).kind, "assign")

    def test_look_alikes_are_none(self):
        for label, node in ARM_LOOK_ALIKES.items():
            with self.subTest(label):
                self.assertIsNone(self.arms(node))


LOOP_LOOK_ALIKES = {
    "a while loop": t.WhileStatement(0, 0, value(), call("list")),
    "a for loop": t.ForStatement(0, 0, (), None, (), call("list")),
    "not a loop": call("list"),
    "another method": loop(call("list", link="remove")),
    "two arguments": loop(call("list", arguments=2)),
    "no argument": loop(call("list", arguments=0)),
    "type arguments": loop(call("list", type_arguments=(value(),))),
    "two statements": loop(block(call("list"), call("list"))),
    "an empty body": loop(block()),
    "an empty statement": loop(empty()),
    "a return": loop(ret()),
    "an else if": loop(guard(call("list"), call("list"))),
    "an else": loop(guard(call("list"), otherwise=call("list"))),
    "an if with two statements": loop(
        guard(block(call("list"), call("list")))
    ),
    "an if with nothing": loop(guard(block())),
    "an if around something else": loop(
        guard(call("list", link="remove"))
    ),
    "a chained call": loop(
        t.ExpressionStatement(
            0,
            0,
            t.MemberChain(
                0,
                0,
                name("a"),
                (
                    t.CallLink(0, 0, None, at("add"), (value(),)),
                    t.CallLink(0, 0, None, at("add"), (value(),)),
                ),
            ),
        )
    ),
    "a call on a field": loop(
        t.ExpressionStatement(
            0,
            0,
            t.MemberChain(
                0, 0, name("a"), (t.FieldLink(0, 0, at("b")),)
            ),
        )
    ),
    "a call on this": loop(
        t.ExpressionStatement(
            0,
            0,
            t.MemberChain(
                0,
                0,
                value(),
                (t.CallLink(0, 0, None, at("add"), (value(),)),),
            ),
        )
    ),
    "a plain call": loop(
        t.ExpressionStatement(
            0, 0, t.UnqualifiedCall(0, 0, at("add"), (value(),))
        )
    ),
}


class TheAddLoop(unittest.TestCase):
    def found(self, node):
        return shapes.add_loop(node, spelling)

    def test_a_loop_that_only_adds(self):
        for body in (call("list"), block(call("list"))):
            with self.subTest(body=body):
                self.assertEqual(
                    self.found(loop(body)), shapes.AddLoop("list", False)
                )

    def test_one_if_around_the_add(self):
        for inner in (call("list"), block(call("list"))):
            for outer in (lambda body: body, lambda body: block(body)):
                with self.subTest(inner=inner, outer=outer):
                    node = loop(outer(guard(inner)))
                    self.assertEqual(
                        self.found(node), shapes.AddLoop("list", True)
                    )

    def test_look_alikes_are_none(self):
        for label, node in LOOP_LOOK_ALIKES.items():
            with self.subTest(label):
                self.assertIsNone(self.found(node))
