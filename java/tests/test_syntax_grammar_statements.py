# python-kind: test
"""The grammar of statements, blocks and local declarations."""

import random
import unittest

from javacheck.syntax import tree
from javacheck.syntax.cursor import RefusalError
from tests.statements import grammar, read, refused


def stmt(text):
    """Give the stmt.

    Args:
        text: The text.

    Returns:
        The result.
    """
    return read(text, "parse_statement")


class Blocks(unittest.TestCase):
    def test_empty_and_nested(self):
        found = read("{ }")
        self.assertEqual(
            (found.first, found.last, found.statements), (0, 1, ())
        )
        found = read("{ { } ; a(); }")
        self.assertEqual(
            [type(statement).__name__ for statement in found.statements],
            ["Block", "EmptyStatement", "ExpressionStatement"],
        )

    def test_unclosed_and_stray(self):
        for text in ("{", "{ a();", "}", "{ else }"):
            with self.subTest(text=text):
                refused(self, text)

    def test_the_empty_statement(self):
        found = read(";")
        self.assertIsInstance(found, tree.EmptyStatement)
        self.assertEqual((found.first, found.last), (0, 0))


class Expressions(unittest.TestCase):
    def test_statement_expressions(self):
        for text in (
            "a = 1;",
            "a += b;",
            "a++;",
            "--a;",
            "f();",
            "a.b.c();",
            "new A();",
            "new A().b();",
            "a.new B();",
            "this(1);",
            "super.f();",
            "(a).f();",
            "a[0] = 1;",
            "a.b = c;",
            "x = y = z;",
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree.ExpressionStatement)

    def test_the_span_includes_the_semicolon(self):
        found = read("a = 1;")
        self.assertEqual((found.first, found.last), (0, 3))

    def test_what_is_not_a_statement(self):
        for text in (
            "a;",
            "a + b;",
            "1;",
            "a.b;",
            "a[0];",
            "-a;",
            "!a;",
            "(a);",
            "(int) a;",
            "x -> y;",
            "a ? b : c;",
            "a::b;",
            "a instanceof B;",
            "a.b.class;",
            "this;",
            '"s";',
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_missing_semicolon(self):
        refused(self, "a()")
        refused(self, "a() b();")


class Locals(unittest.TestCase):
    def test_one_name(self):
        found = read("int x;")
        self.assertIsInstance(found, tree.LocalVariableStatement)
        self.assertEqual((found.first, found.last), (0, 2))
        self.assertIsNone(found.modifiers)
        self.assertEqual(len(found.declarators), 1)
        self.assertIsNone(found.declarators[0].initializer)

    def test_many_names_dimensions_and_initialisers(self):
        found = read("int a = 1, b[] = {1, 2}, c[][];")
        first, second, third = found.declarators
        self.assertEqual(
            (first.dimensions, second.dimensions, third.dimensions), (0, 1, 2)
        )
        self.assertIsInstance(second.initializer, tree.ArrayInitializer)
        self.assertEqual((first.first, first.last), (1, 3))

    def test_modifiers(self):
        found = read("final int x;")
        self.assertEqual(found.modifiers.words, (0,))
        self.assertEqual((found.modifiers.first, found.modifiers.last), (0, 0))
        found = read("@A final @B(1) String s = null;")
        self.assertEqual(len(found.modifiers.annotations), 2)
        found = read("@A int x;")
        self.assertEqual(found.modifiers.words, ())

    def test_modifiers_that_a_variable_cannot_have(self):
        for text in (
            "static int x;",
            "abstract int x;",
            "strictfp int x;",
            "final static int x;",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_var(self):
        found = read("var x = 1;")
        self.assertIsInstance(found, tree.LocalVariableStatement)
        self.assertIsInstance(found.type, tree.ClassType)
        found = read("final var y = new A();")
        self.assertIsInstance(found, tree.LocalVariableStatement)

    def test_generic_and_array_types(self):
        for text in (
            "List<String> x;",
            "Map<A, List<B>> m = f();",
            "a.b.C<D>.E x;",
            "int[] a;",
            "String[][] s = null;",
            "List<int[]> l;",
            "@A String x;",
            "a<b>>c;".replace(">>c", "> c"),
        ):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), tree.LocalVariableStatement)

    def test_a_declaration_against_an_expression(self):
        found = read("a < b > c;")
        self.assertIsInstance(found, tree.LocalVariableStatement)
        self.assertIsInstance(found.type, tree.ClassType)
        for text in ("a < b > c();", "a = b < c;", "a < b;", "a < b > c.d();"):
            with self.subTest(text=text):
                got = grammar(text)
                try:
                    node = got.parse_block_statement()
                except RefusalError:
                    continue
                self.assertNotIsInstance(
                    node, tree.LocalVariableStatement, text
                )

    def test_a_declaration_with_a_shift_is_an_expression(self):
        self.assertIsInstance(read("a = b >> c;"), tree.ExpressionStatement)

    def test_a_name_followed_by_a_name_is_a_declaration(self):
        found = read("a.b.C d = e;")
        self.assertIsInstance(found, tree.LocalVariableStatement)

    def test_primitive_class_literal_calls(self):
        self.assertIsInstance(
            read("int.class.getName();"), tree.ExpressionStatement
        )
        self.assertIsInstance(
            read("int[].class.getName();"), tree.ExpressionStatement
        )

    def test_refused_forms(self):
        for text in (
            "int;",
            "int x",
            "int x =;",
            "int = 1;",
            "int x, ;",
            "final x;",
            "int 1;",
            "int x y;",
            "_ = 1;",
            "int _;",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_a_declaration_is_not_a_sub_statement(self):
        for text in (
            "if (a) int x;",
            "while (a) var y = 1;",
            "if (a) final int x;",
            "if (a) class C { }",
            "label: int x;",
            "for (;;) record R(int a) { }",
        ):
            with self.subTest(text=text):
                refused(self, text)


class ContextualWords(unittest.TestCase):
    def test_var_as_a_name(self):
        for text in (
            "var = 1;",
            "var.f();",
            "var++;",
            "var[0] = 1;",
            "var(1);",
        ):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), tree.ExpressionStatement)

    def test_var_as_a_type_of_an_array_or_generic(self):
        self.assertIsInstance(read("var<x> y;"), tree.LocalVariableStatement)

    def test_record_as_a_name(self):
        for text in ("record = 1;", "record.f();", "record(1);", "record++;"):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), tree.ExpressionStatement)
        self.assertIsInstance(read("record x;"), tree.LocalVariableStatement)
        self.assertIsInstance(
            read("record<x> y;"), tree.LocalVariableStatement
        )

    def test_yield_as_a_name(self):
        for text in (
            "yield = 1;",
            "yield += 1;",
            "yield.f();",
            "yield[0] = 1;",
            "yield++;",
            "yield--;",
            "yield();".replace("()", ".g()"),
        ):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), tree.ExpressionStatement)

    def test_yield_as_a_statement(self):
        for text in (
            "yield 1;",
            "yield x;",
            "yield (x);",
            "yield -1;",
            "yield +1;",
            "yield !x;",
            "yield ~x;",
            "yield ++x;",
            "yield --x;",
            "yield new A();",
            "yield this;",
            "yield super.f();",
            "yield null;",
            "yield true;",
            "yield 'c';",
            'yield "s";',
            "yield 1.5;",
            "yield switch (x) { default -> 1; };",
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree.YieldStatement)
                self.assertEqual(found.first, 0)

    def test_yield_refused(self):
        refused(self, "yield;")
        refused(self, "yield 1")

    def test_other_contextual_words_as_names(self):
        for text in ("sealed = 1;", "permits.f();", "when(1);", "non = 1;"):
            with self.subTest(text=text):
                self.assertIsInstance(read(text), tree.ExpressionStatement)

    def test_a_name_called_yield_declared_as_a_type_name_is_a_yield(self):
        self.assertIsInstance(read("yield y;"), tree.YieldStatement)


class LocalTypes(unittest.TestCase):
    def test_every_kind(self):
        for text, first_word in (
            ("class C { }", "class"),
            ("interface I { }", "interface"),
            ("enum E { }", "enum"),
            ("record R(int a) { }", "record"),
            ("record R<T>(T a) { }", "record"),
        ):
            with self.subTest(text=text):
                found = read(text)
                self.assertIsInstance(found, tree.LocalClassStatement)
                self.assertIsInstance(found.declaration, tree.ClassDecl)
                self.assertEqual(
                    (found.first, found.last), (0, found.declaration.last)
                )
                self.assertIsNone(found.declaration.modifiers)

    def test_modifiers_reach_the_declaration(self):
        found = read("final class C { }")
        self.assertEqual(found.declaration.modifiers.words, (0,))
        self.assertEqual(found.first, 0)
        found = read("@A abstract class C { }")
        self.assertEqual(len(found.declaration.modifiers.annotations), 1)
        self.assertEqual(len(found.declaration.modifiers.words), 1)
        found = read("static record R() { }")
        self.assertIsInstance(found, tree.LocalClassStatement)
        found = read("strictfp class C { }")
        self.assertEqual(len(found.declaration.modifiers.words), 1)

    def test_inside_a_block(self):
        found = read("{ class C { } int x; }")
        self.assertIsInstance(found.statements[0], tree.LocalClassStatement)
        self.assertIsInstance(found.statements[1], tree.LocalVariableStatement)

    def test_not_a_declaration(self):
        for text in (
            "class;",
            "enum;",
            "interface { }",
            "final;",
            "abstract;",
            "abstract int x;",
            "@interface A { }",
            "sealed class C { }",
            "public class C { }",
        ):
            with self.subTest(text=text):
                refused(self, text)


class Conditions(unittest.TestCase):
    def test_if_alone(self):
        found = read("if (a) b();")
        self.assertIsInstance(found, tree.IfChain)
        self.assertEqual(len(found.branches), 1)
        self.assertIsNone(found.otherwise)
        self.assertEqual((found.first, found.last), (0, 7))
        branch = found.branches[0]
        self.assertEqual((branch.first, branch.last), (0, 7))

    def test_if_else(self):
        found = read("if (a) b(); else c();")
        self.assertEqual(len(found.branches), 1)
        self.assertIsInstance(found.otherwise, tree.ExpressionStatement)
        self.assertEqual(found.last, found.otherwise.last)

    def test_else_if_chain(self):
        found = read("if (a) x(); else if (b) y(); else if (c) z(); else w();")
        self.assertEqual(len(found.branches), 3)
        self.assertEqual(
            [branch.first for branch in found.branches], [0, 9, 18]
        )
        self.assertIsNotNone(found.otherwise)
        found = read("if (a) x(); else if (b) y();")
        self.assertIsNone(found.otherwise)
        self.assertEqual(found.last, found.branches[-1].last)

    def test_dangling_else_belongs_to_the_inner_if(self):
        found = read("if (a) if (b) x(); else y();")
        self.assertIsNone(found.otherwise)
        inner = found.branches[0].body
        self.assertIsInstance(inner, tree.IfChain)
        self.assertIsNotNone(inner.otherwise)

    def test_else_with_a_block_and_an_if_in_a_block(self):
        found = read("if (a) { } else { if (b) { } }")
        self.assertIsInstance(found.otherwise, tree.Block)

    def test_refused(self):
        for text in (
            "if a b();",
            "if (a)",
            "if () b();",
            "if (a) b(); else",
            "else b();",
            "if (a) else b();",
            "if (a) b(); else else c();",
            "if (a b();",
            "if (a;",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_a_long_else_if_chain(self):
        count = 5000
        text = "if (a) x();" + " else if (a) x();" * (count - 1) + " else y();"
        found = read(text)
        self.assertEqual(len(found.branches), count)
        self.assertIsNotNone(found.otherwise)
        self.assertEqual(found.first, 0)

    def test_a_long_chain_is_the_same_on_the_second_run(self):
        text = "if (a) x();" + " else if (a) x();" * 999
        self.assertEqual(read(text), read(text))


class Loops(unittest.TestCase):
    def test_while(self):
        found = read("while (a) b();")
        self.assertIsInstance(found, tree.WhileStatement)
        self.assertEqual((found.first, found.last), (0, 7))
        self.assertIsInstance(read("while (a) { }").body, tree.Block)
        self.assertIsInstance(read("while (a) ;").body, tree.EmptyStatement)
        refused(self, "while a b();")
        refused(self, "while (a)")
        refused(self, "while () b();")

    def test_do(self):
        found = read("do a(); while (b);")
        self.assertIsInstance(found, tree.DoStatement)
        self.assertEqual((found.first, found.last), (0, 9))
        self.assertIsInstance(read("do { } while (x);").body, tree.Block)
        for text in (
            "do a(); while (b)",
            "do a();",
            "do while (b);",
            "do a(); (b);",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_for_with_three_parts(self):
        found = read("for (int i = 0, j = 1; i < n; i++, j--) f();")
        self.assertIsInstance(found, tree.ForStatement)
        (init,) = found.init
        self.assertIsInstance(init, tree.LocalVariableStatement)
        self.assertEqual(len(init.declarators), 2)
        self.assertEqual(init.last, 9)
        self.assertIsInstance(found.condition, tree.RelationalChain)
        self.assertEqual(len(found.update), 2)

    def test_for_with_expressions(self):
        found = read("for (i = 0, j = 1; ; ) { }")
        self.assertEqual(len(found.init), 2)
        self.assertTrue(
            all(
                isinstance(statement, tree.ExpressionStatement)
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
            tree.LocalVariableStatement,
        )
        self.assertIsInstance(
            read("for (List<A> l = f(); ; ) { }").init[0],
            tree.LocalVariableStatement,
        )
        self.assertIsInstance(
            read("for (var i = 0; i < 1; i++) { }"), tree.ForStatement
        )

    def test_enhanced_for(self):
        found = read("for (String s : xs) f(s);")
        self.assertIsInstance(found, tree.ForEachStatement)
        self.assertEqual((found.first, found.last), (0, 11))
        self.assertIsNone(found.modifiers)
        self.assertEqual(found.name, 3)
        found = read("for (final var s : a.b()) { }")
        self.assertEqual(found.modifiers.words, (2,))
        found = read("for (@A Map<A, B> m : ms) ;")
        self.assertEqual(len(found.modifiers.annotations), 1)
        self.assertIsInstance(
            read("for (int[] a : as) ;"), tree.ForEachStatement
        )

    def test_for_each_with_brackets_after_the_name(self):
        found = read("for (int x[][] : a) ;")
        self.assertIsInstance(found, tree.ForEachStatement)
        self.assertEqual(found.name, 3)
        self.assertIsInstance(
            read("for (int x[] : a) ;"), tree.ForEachStatement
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
                refused(self, text)


class Labels(unittest.TestCase):
    def test_labelled_statements(self):
        found = read("outer: for (;;) break outer;")
        self.assertIsInstance(found, tree.LabeledStatement)
        self.assertEqual((found.first, found.last, found.label), (0, 9, 0))
        self.assertIsInstance(found.body, tree.ForStatement)
        found = read("a: b: c();")
        self.assertIsInstance(found.body, tree.LabeledStatement)
        self.assertIsInstance(read("a: { }").body, tree.Block)
        self.assertIsInstance(read("a: ;").body, tree.EmptyStatement)

    def test_labels_named_with_contextual_words(self):
        for word in ("var", "record", "yield", "sealed", "when"):
            with self.subTest(word=word):
                self.assertIsInstance(
                    read(f"{word}: ;"), tree.LabeledStatement
                )

    def test_refused(self):
        for text in ("a:", "1: ;", "a: int x;", "this: ;", "a : : ;"):
            with self.subTest(text=text):
                refused(self, text)


class Jumps(unittest.TestCase):
    def test_break_and_continue(self):
        found = read("break;")
        self.assertIsInstance(found, tree.BreakStatement)
        self.assertEqual((found.first, found.last, found.label), (0, 1, None))
        self.assertEqual(read("break a;").label, 1)
        found = read("continue;")
        self.assertIsInstance(found, tree.ContinueStatement)
        self.assertEqual(read("continue a;").label, 1)
        for text in (
            "break",
            "break 1;",
            "continue a",
            "break a b;",
            "continue this;",
        ):
            with self.subTest(text=text):
                refused(self, text)

    def test_return(self):
        found = read("return;")
        self.assertIsInstance(found, tree.ReturnStatement)
        self.assertIsNone(found.value)
        found = read("return a + 1;")
        self.assertEqual((found.first, found.last), (0, 4))
        self.assertIsInstance(read("return x -> x;").value, tree.Lambda)
        self.assertIsInstance(
            read("return switch (a) { default -> 1; };").value,
            tree.SwitchExpression,
        )
        refused(self, "return a")
        refused(self, "return return;")

    def test_throw(self):
        found = read("throw new E();")
        self.assertIsInstance(found, tree.ThrowStatement)
        self.assertEqual((found.first, found.last), (0, 5))
        refused(self, "throw;")
        refused(self, "throw a")

    def test_assert(self):
        found = read("assert a;")
        self.assertIsInstance(found, tree.AssertStatement)
        self.assertIsNone(found.message)
        found = read('assert a : "m";')
        self.assertIsNotNone(found.message)
        self.assertEqual(found.last, 4)
        for text in ("assert;", "assert a", "assert a : ;", "assert : b;"):
            with self.subTest(text=text):
                refused(self, text)

    def test_synchronized(self):
        found = read("synchronized (a) { b(); }")
        self.assertIsInstance(found, tree.SynchronizedStatement)
        self.assertIsInstance(found.body, tree.Block)
        self.assertEqual((found.first, found.last), (0, 9))
        for text in (
            "synchronized (a) b();",
            "synchronized a { }",
            "synchronized () { }",
            "synchronized (a)",
        ):
            with self.subTest(text=text):
                refused(self, text)


class Tries(unittest.TestCase):
    def test_catch_and_finally(self):
        found = read("try { } catch (A e) { } catch (B | C d) { } finally { }")
        self.assertIsInstance(found, tree.TryStatement)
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
        self.assertIsInstance(second.type, tree.ClassType)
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
        self.assertIsInstance(found.resources[0].value, tree.NameExpression)
        self.assertIsInstance(found.resources[1].value, tree.MemberChain)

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
                refused(self, text)


class Switches(unittest.TestCase):
    def test_colon_cases(self):
        found = read("switch (x) { case 1: a(); b(); break; default: c(); }")
        self.assertIsInstance(found, tree.SwitchStatement)
        self.assertEqual(len(found.cases), 2)
        self.assertEqual(len(found.cases[0].body), 3)
        self.assertTrue(found.cases[1].is_default)

    def test_arrow_cases(self):
        found = read(
            "switch (x) { case 1 -> a(); case 2, 3 -> { b(); } "
            "default -> throw new E(); }"
        )
        self.assertEqual(
            [type(case.body[0]).__name__ for case in found.cases],
            ["ExpressionStatement", "Block", "ThrowStatement"],
        )

    def test_declarations_and_labels_in_a_colon_case(self):
        found = read(
            "switch (x) { case 1: int y = 1; class C { } a: b(); yield z; }"
        )
        kinds = [type(node).__name__ for node in found.cases[0].body]
        self.assertEqual(
            kinds,
            [
                "LocalVariableStatement",
                "LocalClassStatement",
                "LabeledStatement",
                "YieldStatement",
            ],
        )

    def test_patterns_and_guards(self):
        found = read(
            "switch (o) { case A a when a.f() -> 1; case B(int b) "
            "-> 2; default -> 3; }".replace("1;", "g();")
            .replace("2;", "h();")
            .replace("3;", "i();")
        )
        self.assertEqual(len(found.cases), 3)
        self.assertIsNotNone(found.cases[0].guard)

    def test_a_switch_in_a_switch_and_after_a_statement(self):
        found = read(
            "{ a(); switch (x) { case 1: switch (y) { default: } } b(); }"
        )
        self.assertEqual(len(found.statements), 3)

    def test_the_switch_ends_the_statement(self):
        refused(self, "switch (x) { }.f();")
        refused(self, "switch (x) { default: } b")
        self.assertIsInstance(read("switch (x) { }"), tree.SwitchStatement)

    def test_refused(self):
        for text in (
            "switch (x) { case 1: a(); default -> b(); }",
            "switch x { }",
            "switch (x)",
            "switch () { }",
            "switch (x) { case: }",
            "switch (x) { a(); }",
            "switch (x) { case 1 -> 1 + 2; }",
        ):
            with self.subTest(text=text):
                refused(self, text)


class Spans(unittest.TestCase):
    def test_every_statement_starts_and_ends_on_its_tokens(self):
        for text in (
            "{ }",
            ";",
            "a = 1;",
            "int x;",
            "class C { }",
            "if (a) b();",
            "while (a) ;",
            "do ; while (a);",
            "for (;;) ;",
            "for (a b : c) ;",
            "a: ;",
            "return;",
            "break;",
            "continue;",
            "throw a;",
            "assert a;",
            "yield 1;",
            "synchronized (a) { }",
            "try { } finally { }",
            "switch (a) { }",
        ):
            with self.subTest(text=text):
                parser = grammar(text)
                found = parser.parse_block_statement()
                self.assertEqual(
                    (found.first, found.last), (0, len(parser.tokens) - 1)
                )


class Limits(unittest.TestCase):
    def test_blocks(self):
        for count, ok in ((64, True), (65, False)):
            text = "{" * count + "}" * count
            with self.subTest(count=count):
                if ok:
                    self.assertIsInstance(read(text), tree.Block)
                else:
                    refused(self, text, kind="nesting")

    def test_bodies_without_braces(self):
        for opener in (
            "if (a) ",
            "while (a) ",
            "for (;;) ",
            "do ",
            "x: ",
            "synchronized (a) { ",
        ):
            for count, ok in ((64, True), (65, False)):
                tail = " while (a);" if opener == "do " else ""
                text = opener * count + "i++;" + tail * count
                if opener.startswith("synchronized"):
                    text = opener * count + "i++;" + " }" * count
                with self.subTest(opener=opener, count=count):
                    if ok:
                        read(text)
                    else:
                        refused(self, text, kind="nesting")

    def test_mixed_levels_at_the_limit(self):
        # The levels: block, if body, while body, for body, label body
        # (a block), try block, synchronized block, switch braces, case
        # body.
        text = (
            "{ if (a) while (b) for (;;) x: { try { synchronized (c) { switch "
            "(d) { "
            "default: i++; } } } finally { } } }"
        )
        self.assertIsInstance(read(text), tree.Block)

    def test_a_header_adds_a_level_of_its_own(self):
        deep = "(" * 63 + "a" + ")" * 63
        read(f"if ({deep}) ;")
        refused(self, f"if (({deep})) ;", kind="nesting")

    def test_long_flat_runs(self):
        read("{" + "a();" * 5000 + "}")
        read("{" + "int x;" * 5000 + "}")
        read("switch (a) {" + "case 1: b(); " * 3000 + "}")

    def test_a_deep_block_inside_deep_other_levels_does_not_overflow(self):
        text = "{" * 30 + "if (a) " * 20 + "{ i++; }" + "}" * 30
        read(text)


class Random(unittest.TestCase):
    WORDS = (
        "if",
        "else",
        "while",
        "do",
        "for",
        "try",
        "catch",
        "finally",
        "switch",
        "case",
        "default",
        "return",
        "break",
        "continue",
        "throw",
        "assert",
        "yield",
        "var",
        "record",
        "class",
        "enum",
        "interface",
        "final",
        "static",
        "synchronized",
        "int",
        "a",
        "b",
        "c",
        "(",
        ")",
        "{",
        "}",
        "[",
        "]",
        ";",
        ":",
        ",",
        "=",
        "->",
        "<",
        ">",
        ".",
        "+",
        "++",
        "1",
        '"s"',
        "new",
        "this",
        "|",
        "@",
        "when",
        "null",
        "?",
    )

    def test_only_a_tree_or_the_named_refusal(self):
        rng = random.Random(8)
        for _ in range(3000):
            text = " ".join(
                rng.choice(self.WORDS) for _ in range(rng.randint(0, 24))
            )
            parser = grammar(text)
            try:
                found = parser.parse_block_statement()
            except RefusalError as refusal:
                self.assertIn(refusal.kind, ("syntax", "nesting"), text)
            else:
                self.assertIsInstance(found, tree.Node, text)
                self.assertLess(found.last, len(parser.tokens), text)
                self.assertLessEqual(found.first, found.last, text)

    def test_a_mutated_statement_never_escapes_the_refusal(self):
        base = (
            "try ( A a = f ( ) ) { for ( int i = 0 ; i < n ; i ++ ) { if ( a )"
            " b ( ) ; "
            "else yield x ; } } catch ( B | C e ) { switch ( x ) { case 1 : y "
            "( ) ; } }"
        ).split()
        rng = random.Random(81)
        for _ in range(1500):
            words = list(base)
            for _ in range(rng.randint(1, 3)):
                words.pop(rng.randrange(len(words)))
            parser = grammar(" ".join(words))
            try:
                parser.parse_block_statement()
            except RefusalError as refusal:
                self.assertEqual(refusal.kind, "syntax")
