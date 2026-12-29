# python-kind: test
"""The grammar of statements: loops, labels, jumps and try."""

import unittest

from javacheck.syntax import tree_exprs, tree_stmts, tree_types
from tests.test_statements import read, refused


class Loops(unittest.TestCase):
    def test_while(self):
        found = read("while (a) b();")
        self.assertIsInstance(found, tree_stmts.WhileStatement)
        self.assertEqual((found.first, found.last), (0, 7))
        self.assertIsInstance(read("while (a) { }").body, tree_stmts.Block)
        self.assertIsInstance(
            read("while (a) ;").body, tree_stmts.EmptyStatement
        )
        refused("while a b();")
        refused("while (a)")
        refused("while () b();")

    def test_do(self):
        found = read("do a(); while (b);")
        self.assertIsInstance(found, tree_stmts.DoStatement)
        self.assertEqual((found.first, found.last), (0, 9))
        self.assertIsInstance(read("do { } while (x);").body, tree_stmts.Block)
        for text in (
            "do a(); while (b)",
            "do a();",
            "do while (b);",
            "do a(); (b);",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_for_with_three_parts(self):
        found = read("for (int i = 0, j = 1; i < n; i++, j--) f();")
        self.assertIsInstance(found, tree_stmts.ForStatement)
        (init,) = found.init
        self.assertIsInstance(init, tree_stmts.LocalVariableStatement)
        self.assertEqual(len(init.declarators), 2)
        self.assertEqual(init.last, 9)
        self.assertIsInstance(found.condition, tree_exprs.RelationalChain)
        self.assertEqual(len(found.update), 2)

    def test_for_with_expressions(self):
        found = read("for (i = 0, j = 1; ; ) { }")
        self.assertEqual(len(found.init), 2)
        self.assertTrue(
            all(
                isinstance(statement, tree_stmts.ExpressionStatement)
                for statement in found.init
            )
        )
        self.assertEqual((found.init[0].first, found.init[0].last), (2, 4))
        self.assertIsNone(found.condition)
        self.assertEqual(found.update, ())

    def test_for_with_nothing(self):
        found = read("for (;;) ;")
        self.assertEqual(
            (found.init, found.condition, found.update), ((), None, ())
        )

    def test_for_with_a_declaration_modifier_and_a_generic_type(self):
        self.assertIsInstance(
            read("for (final int i = 0; ; ) { }").init[0],
            tree_stmts.LocalVariableStatement,
        )
        self.assertIsInstance(
            read("for (List<A> l = f(); ; ) { }").init[0],
            tree_stmts.LocalVariableStatement,
        )
        self.assertIsInstance(
            read("for (var i = 0; i < 1; i++) { }"), tree_stmts.ForStatement
        )

    def test_enhanced_for(self):
        found = read("for (String s : xs) f(s);")
        self.assertIsInstance(found, tree_stmts.ForEachStatement)
        self.assertEqual((found.first, found.last), (0, 11))
        self.assertIsNone(found.modifiers)
        self.assertEqual(found.name, 3)
        found = read("for (final var s : a.b()) { }")
        self.assertEqual(found.modifiers.words, (2,))
        found = read("for (@A Map<A, B> m : ms) ;")
        self.assertEqual(len(found.modifiers.annotations), 1)
        self.assertIsInstance(
            read("for (int[] a : as) ;"), tree_stmts.ForEachStatement
        )

    def test_for_each_with_brackets_after_the_name(self):
        found = read("for (int x[][] : a) ;")
        self.assertIsInstance(found, tree_stmts.ForEachStatement)
        self.assertEqual(found.name, 3)
        self.assertIsInstance(
            read("for (int x[] : a) ;"), tree_stmts.ForEachStatement
        )

    def test_for_refused(self):
        for text in (
            "for ;;) ;",
            "for (;;;) ;",
            "for (;) ;",
            "for (int i : ) ;",
            "for (int i : a)",
            "for (a : b) ;",
            "for (i; ; ) ;",
            "for (;; i) ;",
            "for (int i = 0;;",
            "for (;;)",
            "for (int x[ : a) ;",
            "for (int i = 0 : a) ;",
            "for (static int i;;) ;",
            "for (int i;; i < 1) ;",
        ):
            with self.subTest(text=text):
                refused(text)


class Labels(unittest.TestCase):
    def test_labelled_statements(self):
        found = read("outer: for (;;) break outer;")
        self.assertIsInstance(found, tree_stmts.LabeledStatement)
        self.assertEqual((found.first, found.last, found.label), (0, 9, 0))
        self.assertIsInstance(found.body, tree_stmts.ForStatement)
        found = read("a: b: c();")
        self.assertIsInstance(found.body, tree_stmts.LabeledStatement)
        self.assertIsInstance(read("a: { }").body, tree_stmts.Block)
        self.assertIsInstance(read("a: ;").body, tree_stmts.EmptyStatement)

    def test_labels_named_with_contextual_words(self):
        for word in ("var", "record", "yield", "sealed", "when"):
            with self.subTest(word=word):
                self.assertIsInstance(
                    read(f"{word}: ;"), tree_stmts.LabeledStatement
                )

    def test_refused(self):
        for text in ("a:", "1: ;", "a: int x;", "this: ;", "a : : ;"):
            with self.subTest(text=text):
                refused(text)


class Jumps(unittest.TestCase):
    def test_break_and_continue(self):
        found = read("break;")
        self.assertIsInstance(found, tree_stmts.BreakStatement)
        self.assertEqual((found.first, found.last, found.label), (0, 1, None))
        self.assertEqual(read("break a;").label, 1)
        found = read("continue;")
        self.assertIsInstance(found, tree_stmts.ContinueStatement)
        self.assertEqual(read("continue a;").label, 1)
        for text in (
            "break",
            "break 1;",
            "continue a",
            "break a b;",
            "continue this;",
        ):
            with self.subTest(text=text):
                refused(text)

    def test_return(self):
        found = read("return;")
        self.assertIsInstance(found, tree_stmts.ReturnStatement)
        self.assertIsNone(found.value)
        found = read("return a + 1;")
        self.assertEqual((found.first, found.last), (0, 4))
        self.assertIsInstance(read("return x -> x;").value, tree_exprs.Lambda)
        self.assertIsInstance(
            read("return switch (a) { default -> 1; };").value,
            tree_stmts.SwitchExpression,
        )
        refused("return a")
        refused("return return;")

    def test_throw(self):
        found = read("throw new E();")
        self.assertIsInstance(found, tree_stmts.ThrowStatement)
        self.assertEqual((found.first, found.last), (0, 5))
        refused("throw;")
        refused("throw a")

    def test_assert(self):
        found = read("assert a;")
        self.assertIsInstance(found, tree_stmts.AssertStatement)
        self.assertIsNone(found.message)
        found = read('assert a : "m";')
        self.assertIsNotNone(found.message)
        self.assertEqual(found.last, 4)
        for text in ("assert;", "assert a", "assert a : ;", "assert : b;"):
            with self.subTest(text=text):
                refused(text)

    def test_synchronized(self):
        found = read("synchronized (a) { b(); }")
        self.assertIsInstance(found, tree_stmts.SynchronizedStatement)
        self.assertIsInstance(found.body, tree_stmts.Block)
        self.assertEqual((found.first, found.last), (0, 9))
        for text in (
            "synchronized (a) b();",
            "synchronized a { }",
            "synchronized () { }",
            "synchronized (a)",
        ):
            with self.subTest(text=text):
                refused(text)


class Tries(unittest.TestCase):
    def test_catch_and_finally(self):
        found = read("try { } catch (A e) { } catch (B | C d) { } finally { }")
        self.assertIsInstance(found, tree_stmts.TryStatement)
        self.assertEqual(found.resources, ())
        self.assertEqual(len(found.catches), 2)
        self.assertEqual(len(found.catches[1].types), 2)
        self.assertIsNotNone(found.finally_block)
        self.assertEqual(found.last, found.finally_block.last)
        self.assertEqual(
            (found.catches[0].first, found.catches[0].last), (3, 9)
        )
        self.assertIsNone(found.catches[0].modifiers)

    def test_only_one_part(self):
        found = read("try { } finally { }")
        self.assertEqual(found.catches, ())
        found = read("try { } catch (A e) { }")
        self.assertIsNone(found.finally_block)
        self.assertEqual(found.last, found.catches[-1].last)

    def test_catch_modifiers_and_qualified_types(self):
        found = read("try { } catch (final a.B | @X c.D e) { }")
        self.assertEqual(found.catches[0].modifiers.words, (5,))
        self.assertEqual(len(found.catches[0].types), 2)

    def test_resources(self):
        found = read("try (A a = f(); var b = g()) { }")
        self.assertEqual(len(found.resources), 2)
        first, second = found.resources
        self.assertEqual(first.name, 3)
        self.assertIsNotNone(first.type)
        self.assertEqual((first.first, first.last), (2, 7))
        self.assertIsInstance(second.type, tree_types.ClassType)
        self.assertEqual(found.catches, ())
        self.assertIsNone(found.finally_block)

    def test_a_trailing_semicolon_and_final_resources(self):
        found = read("try (final A a = f(); ) { }")
        self.assertEqual(len(found.resources), 1)
        self.assertEqual(found.resources[0].modifiers.words, (2,))
        found = read("try (@A B b = c();) { }")
        self.assertEqual(len(found.resources[0].modifiers.annotations), 1)

    def test_existing_variables(self):
        found = read("try (a; this.b; c.d.e) { }")
        self.assertEqual(len(found.resources), 3)
        for resource in found.resources:
            self.assertIsNone(resource.type)
            self.assertIsNone(resource.name)
            self.assertIsNone(resource.modifiers)
        self.assertIsInstance(
            found.resources[0].value, tree_exprs.NameExpression
        )
        self.assertIsInstance(found.resources[1].value, tree_exprs.MemberChain)

    def test_refused(self):
        for text in (
            "try { }",
            "try",
            "try (a) ",
            "try () { }",
            "try (f()) { }",
            "try (a.b()) { }",
            "try (A a) { }",
            "try (A a = ) { }",
            "try (a b) { }",
            "try (a;; b) { }",
            "try { } catch { }",
            "try { } catch () { }",
            "try { } catch (A) { }",
            "try { } catch (A[] e) { }",
            "try { } catch (A e) ",
            "try { } finally",
            "try { } finally a();",
            "try a(); finally { }",
            "try { } catch (int e) { }",
            "try { } catch (A e) b();",
            "catch (A e) { }",
            "finally { }",
            "try (A a = f() { }",
        ):
            with self.subTest(text=text):
                refused(text)
