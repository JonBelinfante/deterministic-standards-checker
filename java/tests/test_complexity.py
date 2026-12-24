# python-kind: test
"""A method's complexity, lines, nesting, returns and parameters (FUNC-001 to FUNC-005)."""

import unittest

from javacheck import complexity
from javacheck.syntax import tree

NAME = tree.NameExpression(0, 0, 0)
TYPE = tree.ClassType(0, 0, ())
PARAM = tree.Parameter(0, 0, None, TYPE, False, 0, 0)


def block(*statements):
    return tree.Block(0, 0, statements)


def stmt(expression=NAME):
    return tree.ExpressionStatement(0, 0, expression)


def branch(body=None):
    return tree.IfBranch(0, 0, NAME, body or block())


def if_(body=None, branches=1, otherwise=None):
    return tree.IfChain(0, 0, tuple(branch(body) for _ in range(branches)), otherwise)


def for_(body=None):
    return tree.ForStatement(0, 0, (), None, (), body or block())


def foreach(body=None):
    return tree.ForEachStatement(0, 0, None, TYPE, 0, NAME, body or block())


def while_(body=None):
    return tree.WhileStatement(0, 0, NAME, body or block())


def do_(body=None):
    return tree.DoStatement(0, 0, body or block(), NAME)


def sync(body=None):
    return tree.SynchronizedStatement(0, 0, NAME, body or block())


def catch(body=None):
    return tree.CatchClause(0, 0, None, (TYPE,), 0, body or block())


def try_(body=None, catches=0, final=None):
    inner = body or block()
    return tree.TryStatement(0, 0, (), inner, tuple(catch() for _ in range(catches)), final)


def case(labels=(NAME,), guard=None, body=(), default=False):
    return tree.SwitchCase(0, 0, labels, guard, True, body, default)


def switch(*cases):
    return tree.SwitchStatement(0, 0, NAME, cases)


def switch_expression(*cases):
    return tree.SwitchExpression(0, 0, NAME, cases)


def lambda_(*statements):
    return tree.Lambda(0, 0, (), True, block(*statements))


def conditional():
    return tree.Conditional(0, 0, NAME, NAME, NAME)


def and_(operators):
    return tree.AndChain(0, 0, (NAME,) * (operators + 1), (0,) * operators)


def or_(operators):
    return tree.OrChain(0, 0, (NAME,) * (operators + 1), (0,) * operators)


def method(*statements, count=0):
    return tree.MethodDecl(
        0, 0, None, (), TYPE, 0, (PARAM,) * count, 0, (), block(*statements), None
    )


def abstract_method():
    return tree.MethodDecl(0, 0, None, (), TYPE, 0, (), 0, (), None, None)


def constructor(*statements, count=0):
    return tree.ConstructorDecl(0, 0, None, (), 0, (PARAM,) * count, (), block(*statements))


def compact(*statements):
    return tree.CompactConstructorDecl(0, 0, None, 0, block(*statements))


def initializer(*statements, is_static=False):
    return tree.Initializer(0, 0, is_static, block(*statements))


def class_with(*members):
    return tree.ClassDecl(0, 0, None, 0, (), members, None, (), ())


def local_class(*members):
    return tree.LocalClassStatement(0, 0, class_with(*members))


def anonymous(arguments=(), members=()):
    return tree.ClassCreation(0, 0, None, TYPE, arguments, members)


def returning():
    return tree.ReturnStatement(0, 0, None)


class TheComplexity(unittest.TestCase):
    def test_each_construct_of_the_text_counts_as_it_says(self):
        rows = [
            ("nothing", [], 1),
            ("a plain statement", [stmt()], 1),
            ("if", [if_()], 2),
            ("if and else", [if_(otherwise=block())], 2),
            ("if, else if and else", [if_(branches=2, otherwise=block())], 3),
            ("for", [for_()], 2),
            ("enhanced for", [foreach()], 2),
            ("while", [while_()], 2),
            ("do", [do_()], 2),
            ("catch", [try_(catches=1)], 2),
            ("two catch clauses", [try_(catches=2)], 3),
            ("try with no catch", [try_()], 1),
            ("finally", [try_(final=block())], 1),
            ("break and continue", [tree.BreakStatement(0, 0, None),
                                    tree.ContinueStatement(0, 0, None)], 1),
            ("synchronized", [sync()], 1),
            ("?:", [stmt(conditional())], 2),
            ("one &&", [stmt(and_(1))], 2),
            ("three &&", [stmt(and_(3))], 4),
            ("one ||", [stmt(or_(1))], 2),
            ("two ||", [stmt(or_(2))], 3),
            ("switch with a plain default", [switch(case((), default=True))], 2),
            ("switch with one label", [switch(case())], 3),
            ("a label of several constants", [switch(case((NAME, NAME, NAME)))], 3),
            ("two labels in two cases", [switch(case(), case())], 4),
            ("case null, default", [switch(case((NAME, tree.DefaultLabel(0, 0))))], 3),
            ("a label and the default", [switch(case(), case((), default=True))], 3),
            ("a guard", [switch(case(guard=NAME))], 4),
            ("a switch expression", [stmt(switch_expression(case()))], 3),
            ("a switch expression with a guard",
             [stmt(switch_expression(case(guard=NAME)))], 4),
        ]
        for name, statements, expected in rows:
            with self.subTest(name):
                self.assertEqual(complexity.complexity(method(*statements)), expected)

    def test_the_limit_of_8_and_one_beyond(self):
        self.assertEqual(complexity.complexity(method(*[if_()] * 7)), 8)
        self.assertEqual(complexity.complexity(method(*[if_()] * 8)), 9)

    def test_the_limit_is_reached_by_each_kind_of_decision(self):
        mixed = [if_(), for_(), foreach(), while_(), do_(), stmt(conditional()),
                 stmt(and_(1))]
        self.assertEqual(complexity.complexity(method(*mixed)), 8)
        self.assertEqual(complexity.complexity(method(*mixed, stmt(or_(1)))), 9)

    def test_a_decision_inside_another_counts_as_well(self):
        self.assertEqual(complexity.complexity(method(if_(block(for_(block(while_())))))), 4)

    def test_the_decisions_of_a_lambda_count_in_its_method(self):
        lam = lambda_(if_(), stmt(and_(1)))
        self.assertEqual(complexity.complexity(method(stmt(lam))), 3)

    def test_a_class_declared_inside_is_not_counted_in_the_method(self):
        inner = method(if_(), if_(), if_())
        self.assertEqual(complexity.complexity(method(local_class(inner))), 1)
        self.assertEqual(complexity.complexity(inner), 4)

    def test_the_body_of_an_anonymous_class_is_not_counted_but_its_arguments_are(self):
        inner = method(if_(), if_())
        created = anonymous((conditional(),), (inner,))
        self.assertEqual(complexity.complexity(method(stmt(created))), 2)
        self.assertEqual(complexity.complexity(inner), 3)

    def test_a_constructor_an_initialiser_and_a_compact_constructor_count_alike(self):
        for build in (constructor, compact, initializer):
            with self.subTest(build.__name__):
                self.assertEqual(complexity.complexity(build(if_(), if_())), 3)

    def test_a_static_initialiser_counts_as_an_instance_one(self):
        self.assertEqual(complexity.complexity(initializer(if_(), is_static=True)), 2)

    def test_a_method_with_no_body_is_1(self):
        self.assertEqual(complexity.complexity(abstract_method()), 1)

    def test_a_node_that_is_not_a_unit_is_refused(self):
        with self.assertRaises(TypeError):
            complexity.complexity(block())


def nested(build, levels, inner=None):
    body = inner or block()
    for _ in range(levels):
        body = block(build(body))
    return body


class TheNesting(unittest.TestCase):
    def test_each_control_statement_is_a_level_at_3_and_at_4(self):
        builders = {
            "if": if_, "for": for_, "enhanced for": foreach, "while": while_,
            "do": do_, "try": try_, "synchronized": sync,
            "switch": lambda body: switch(case(body=(body,))),
        }
        for name, build in builders.items():
            for levels in (1, 3, 4):
                with self.subTest(name=name, levels=levels):
                    unit = method(*nested(build, levels).statements)
                    self.assertEqual(complexity.nesting(unit), levels)

    def test_a_method_with_no_control_statement_is_at_0(self):
        self.assertEqual(complexity.nesting(method(stmt())), 0)
        self.assertEqual(complexity.nesting(abstract_method()), 0)

    def test_an_else_if_is_not_a_new_level(self):
        self.assertEqual(complexity.nesting(method(if_(branches=5, otherwise=block()))), 1)

    def test_an_else_if_written_as_a_chain_in_the_else_is_not_a_new_level(self):
        chain = if_(otherwise=if_(otherwise=block(if_())))
        self.assertEqual(complexity.nesting(method(chain)), 2)

    def test_an_if_inside_a_braced_else_is_a_new_level(self):
        self.assertEqual(complexity.nesting(method(if_(otherwise=block(if_())))), 2)

    def test_an_if_in_a_branch_of_an_else_if_is_a_new_level(self):
        self.assertEqual(complexity.nesting(method(if_(block(if_()), branches=2))), 2)

    def test_the_catch_and_the_finally_are_inside_the_try(self):
        unit = method(try_(catches=1, final=block(if_())))
        self.assertEqual(complexity.nesting(unit), 2)
        unit = method(try_(block(), catches=0, final=None))
        self.assertEqual(complexity.nesting(unit), 1)

    def test_a_catch_body_is_inside_the_try(self):
        chain = tree.TryStatement(0, 0, (), block(), (catch(block(if_())),), None)
        self.assertEqual(complexity.nesting(method(chain)), 2)

    def test_the_loops_and_a_conditional_expression_do_not_add_a_level_alone(self):
        self.assertEqual(complexity.nesting(method(stmt(conditional()))), 0)
        self.assertEqual(complexity.nesting(method(stmt(switch_expression(case())))), 0)

    def test_a_lambda_body_continues_the_count_of_its_method(self):
        lam = lambda_(if_(block(if_())))
        self.assertEqual(complexity.nesting(method(if_(block(stmt(lam))))), 3)

    def test_a_method_of_a_class_declared_inside_starts_again_at_0(self):
        inner = method(if_(block(if_())))
        unit = method(if_(block(local_class(inner))))
        self.assertEqual(complexity.nesting(unit), 1)
        self.assertEqual(complexity.nesting(inner), 2)

    def test_the_deepest_branch_counts(self):
        unit = method(if_(), while_(block(for_(block(do_())))), try_())
        self.assertEqual(complexity.nesting(unit), 3)

    def test_a_constructor_and_an_initialiser_are_counted(self):
        for build in (constructor, compact, initializer):
            with self.subTest(build.__name__):
                self.assertEqual(complexity.nesting(build(if_(block(if_())))), 2)


class TheLevels(unittest.TestCase):
    def test_a_switch_expression_is_a_level(self):
        unit = method(stmt(switch_expression(case(body=(if_(),)))))
        self.assertEqual(complexity.levels(unit), 2)
        self.assertEqual(complexity.nesting(unit), 1)

    def test_the_other_levels_are_those_of_nesting(self):
        unit = method(if_(block(if_(otherwise=block(if_())))))
        self.assertEqual(complexity.levels(unit), complexity.nesting(unit))

    def test_a_method_with_no_control_statement_is_at_0(self):
        self.assertEqual(complexity.levels(method(stmt())), 0)

    def test_a_node_that_is_not_a_unit_is_refused(self):
        with self.assertRaises(TypeError):
            complexity.levels(block())


class TheReturns(unittest.TestCase):
    def test_4_returns_and_5(self):
        self.assertEqual(complexity.returns(method(*[returning()] * 4)), 4)
        self.assertEqual(complexity.returns(method(*[returning()] * 5)), 5)

    def test_none_gives_0_and_a_return_in_a_branch_counts(self):
        self.assertEqual(complexity.returns(method(stmt())), 0)
        self.assertEqual(complexity.returns(method(if_(block(returning()), 2, block(returning())))), 3)

    def test_the_returns_of_a_lambda_are_not_counted(self):
        unit = method(returning(), stmt(lambda_(returning(), returning())))
        self.assertEqual(complexity.returns(unit), 1)

    def test_the_returns_of_a_class_declared_inside_are_not_counted(self):
        inner = method(returning(), returning())
        self.assertEqual(complexity.returns(method(local_class(inner), returning())), 1)
        self.assertEqual(complexity.returns(method(stmt(anonymous((), (inner,))))), 0)
        self.assertEqual(complexity.returns(inner), 2)

    def test_a_method_with_no_body_gives_0(self):
        self.assertEqual(complexity.returns(abstract_method()), 0)

    def test_a_switch_case_return_counts(self):
        unit = method(switch(case(body=(returning(),)), case((), default=True, body=(returning(),))))
        self.assertEqual(complexity.returns(unit), 2)


class TheParameters(unittest.TestCase):
    def test_5_parameters_and_6(self):
        for build in (method, constructor):
            for count in (0, 5, 6):
                with self.subTest(build=build.__name__, count=count):
                    self.assertEqual(complexity.parameters(build(count=count)), count)

    def test_a_compact_constructor_has_none_as_the_components_are_not_parameters(self):
        self.assertEqual(complexity.parameters(compact()), 0)

    def test_an_initialiser_has_none(self):
        self.assertEqual(complexity.parameters(initializer()), 0)

    def test_the_parameters_of_a_lambda_are_not_counted(self):
        lam = tree.Lambda(0, 0, (PARAM, PARAM), True, block())
        self.assertEqual(complexity.parameters(method(stmt(lam))), 0)

    def test_a_node_that_is_not_a_unit_is_refused(self):
        with self.assertRaises(TypeError):
            complexity.parameters(block())


class TheLines(unittest.TestCase):
    def test_40_lines_and_41(self):
        for count in (1, 40, 41):
            with self.subTest(count=count):
                unit = tree.MethodDecl(0, 2, None, (), TYPE, 0, (), 0, (), block(), None)
                self.assertEqual(complexity.lines(unit, [10, 11, 10 + count - 1]), count)

    def test_the_lines_run_from_the_first_token_to_the_last(self):
        unit = tree.ConstructorDecl(1, 3, None, (), 0, (), (), block())
        self.assertEqual(complexity.lines(unit, [1, 5, 6, 12]), 8)

    def test_a_method_on_one_line_is_1_and_blank_lines_count(self):
        unit = tree.Initializer(0, 1, False, block())
        self.assertEqual(complexity.lines(unit, [3, 3]), 1)
        self.assertEqual(complexity.lines(unit, [3, 9]), 7)

    def test_a_node_that_is_not_a_unit_is_refused(self):
        with self.assertRaises(TypeError):
            complexity.lines(block(), [1])


class TheDepth(unittest.TestCase):
    def test_a_body_10000_levels_deep_is_walked_with_no_recursion(self):
        body = nested(if_, 10_000)
        unit = method(*body.statements)
        self.assertEqual(complexity.complexity(unit), 10_001)
        self.assertEqual(complexity.nesting(unit), 10_000)
        self.assertEqual(complexity.returns(unit), 0)


if __name__ == "__main__":
    unittest.main()
