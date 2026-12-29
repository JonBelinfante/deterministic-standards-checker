# python-kind: test
"""Tests of the rules in rules/lambdas.py."""

import unittest

from javacheck.rules import lambdas
from javacheck.sources import Source
from javacheck.syntax import parse

IMPORTS = (
    "import java.util.function.Function;\nimport "
    "java.util.function.Supplier;\n"
)


def outcome(rule, body, kind="library"):
    """Give the outcome.

    Args:
        rule: The rule.
        body: The body.
        kind: The kind.

    Returns:
        The result.
    """
    data = (
        f"// java-kind: {kind}\n\npackage " f"com.example;\n{IMPORTS}{body}\n"
    ).encode()
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    """Give the found.

    Args:
        rule: The rule.
        body: The body.
        **kwargs: The kwargs.

    Returns:
        The result.
    """
    return [
        (finding.line, finding.column)
        for finding in outcome(rule, body, **kwargs).findings
    ]


def anonymous(
    inner,
    head="",
    params="String a",
    kind="Function<String, String>",
    method="apply",
):
    """Give the anonymous.

    Args:
        inner: The inner.
        head: The head.
        params: The params.
        kind: The kind.
        method: The method.

    Returns:
        The result.
    """
    return (
        f"class A {{\n{head}\n{kind} m({params}) {{\n"
        f"return new {kind}() {{\n"
        f"public String {method}(String a) {{\n{inner}\n}}\n}};\n}}\n}}"
    )


class TheLambda001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(lambdas.Lambda001, lambdas.RULES)

    def test_a_file_with_no_anonymous_class_is_not_applicable(self):
        body = "class A { Object m() { return new Object(); } }"
        self.assertFalse(outcome(lambdas.Lambda001, body).applicable)

    def test_a_judged_anonymous_class_is_reported_at_its_new(self):
        body = anonymous("return a;", params="String b")
        self.assertEqual(found(lambdas.Lambda001, body), [(9, 8)])

    def test_this_makes_the_look_alike_not_judged(self):
        body = anonymous("return this.toString();", params="String b")
        self.assertEqual(found(lambdas.Lambda001, body), [])
        self.assertTrue(outcome(lambdas.Lambda001, body).applicable)

    def test_super_makes_the_look_alike_not_judged(self):
        body = anonymous("return super.toString();", params="String b")
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_call_of_its_own_method_is_not_judged(self):
        body = anonymous("return apply(a);", params="String b")
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_call_of_the_name_with_other_arguments_counts_as_its_own_method(
        self,
    ):
        head = "String apply(String x, String y) { return x; }"
        body = anonymous("return apply(a, a);", head=head, params="String b")
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_call_of_another_name_of_the_enclosing_class_is_judged(self):
        head = "String strip(String x) { return x; }"
        body = anonymous("return strip(a);", head=head, params="String b")
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_a_method_with_another_name_is_not_the_interface_method(self):
        body = anonymous("return a;", params="String b", method="other")
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_local_that_clashes_with_a_parameter_is_not_judged(self):
        body = anonymous("String b = a;\nreturn b;", params="String b")
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_loop_variable_that_clashes_is_not_judged(self):
        inner = 'for (String b : a.split(",")) { return b; }\nreturn a;'
        self.assertEqual(
            found(lambdas.Lambda001, anonymous(inner, params="String b")), []
        )

    def test_a_catch_name_that_clashes_is_not_judged(self):
        inner = "try { return a; } catch (RuntimeException b) { return a; }"
        self.assertEqual(
            found(lambdas.Lambda001, anonymous(inner, params="String b")), []
        )

    def test_a_loop_variable_of_the_enclosing_method_clashes(self):
        body = (
            "class A {\nFunction<String, String> m(String[] all) {\n"
            "for (String b : all) {\nreturn new Function<String, String>() {\n"
            "public String apply(String b) { return b; }\n};\n}\nreturn null;"
            "\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_parameter_of_an_enclosing_lambda_clashes(self):
        body = (
            "class A {\nObject m() {\nreturn (Supplier<Function<String, String"
            ">>) () -> null;\n}\n"
            "Object n(java.util.List<String> l) {\n"
            "return l.stream().map(b -> new Function<String, String>() {\n"
            "public String apply(String b) { return b; }\n});\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_an_anonymous_class_with_a_field_in_a_field_initialiser_is_judged(
        self,
    ):
        body = (
            "class A {\nFunction<String, String> f = new Function<String, Stri"
            "ng>() {\n"
            "public String apply(String a) { return a; }\n};\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [(7, 30)])

    def test_a_qualified_creation_of_an_inner_class_is_not_judged(self):
        body = (
            "class A {\nclass Inner { }\nObject m(A outer) {\n"
            "return outer.new Inner() { };\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_the_interface_with_two_abstract_methods_is_not_functional(self):
        body = (
            "class A {\ninterface H { void a(); void b(); }\nH m() {\n"
            "return new H() { public void a() { } };\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_an_abstract_class_is_not_an_interface(self):
        body = (
            "class A {\nabstract static class H { abstract void a(); }\nH m() "
            "{\n"
            "return new H() { void a() { } };\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_two_declarations_of_one_interface_name_are_not_judged(self):
        body = (
            "class A {\ninterface H { void a(); }\nclass B { interface H { voi"
            "d a(); } }\n"
            "Object m() {\nreturn new H() { public void a() { } };\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_same_file_interface_with_the_name_of_jdk_one_is_judged_by_file(
        self,
    ):
        body = (
            "class A {\ninterface Supplier { void make(); }\nObject m() {\n"
            "return new Supplier() { public void make() { } };\n}\n}"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_a_qualified_name_that_is_not_the_jdk_package_is_not_judged(self):
        body = (
            "class A {\nObject m() {\nreturn new other.util.function.Supplier<"
            "String>() {\n"
            "public String get() { return null; }\n};\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_callable_needs_its_import(self):
        run = "public Object call() { return null; }"
        plain = (
            "class A "
            f"{{\nObject m() {{\nreturn new Callable<Object>() {{\n{run}\n}};\n}}\n}}"
        )
        self.assertEqual(found(lambdas.Lambda001, plain), [])
        imported = "import java.util.concurrent.Callable;\n" + plain
        self.assertEqual(len(found(lambdas.Lambda001, imported)), 1)

    def test_a_type_declared_inside_the_body_is_not_the_one_member(self):
        body = (
            "class A {\nObject m() {\nreturn new Runnable() {\n"
            "public void run() { }\nvoid other() { }\n};\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def in_method(self, statements):
        return (
            "class A {\nFunction<String, String> m(Object o, int n) {\n"
            f"{statements}\n}}\n}}"
        )

    def maker(self, name="s"):
        return (
            "return new Function<String, String>() {\n"
            f"public String apply(String {name}) {{ return {name}; }}\n}};"
        )

    def test_a_pattern_variable_in_scope_clashes(self):
        body = self.in_method(
            f"if (o instanceof String s) {{\n{self.maker()}\n}}\nreturn null;"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_pattern_variable_that_has_closed_does_not_clash(self):
        body = self.in_method(
            f"if (o instanceof String s) {{ n++; }}\n{self.maker()}"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_a_pattern_variable_of_a_case_label_clashes(self):
        cases = (
            "switch (o) "
            f"{{\ncase String s -> {{\n{self.maker()}\n}}\ndefault -> {{ return null; }}\n}}"
        )
        self.assertEqual(found(lambdas.Lambda001, self.in_method(cases)), [])

    def test_a_pattern_variable_of_a_closed_and_does_not_clash(self):
        body = self.in_method(
            "if (o instanceof String s && n > 0) "
            f"{{ n++; }}\nboolean b = o instanceof String s && new "
            f"Object() != null;\n{self.maker()}"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_a_pattern_variable_earlier_in_an_and_or_a_conditional_clashes(
        self,
    ):
        maker = (
            "new Function<String, String>() { public String "
            "apply(String s) { return s; } }"
        )
        tested = f"boolean b = o instanceof String s && {maker} != null;"
        chosen = f"Object c = o instanceof String s ? {maker} : null;"
        for statements in (tested, chosen):
            self.assertEqual(
                found(
                    lambdas.Lambda001,
                    self.in_method(statements + "\nreturn null;"),
                ),
                [],
            )

    def test_a_local_of_an_earlier_colon_case_clashes(self):
        cases = (
            'switch (n) {\ncase 1:\nString s = "x";\nbreak;\ncase 2:\n'
            f"{self.maker()}\ndefault:\nreturn null;\n}}\nreturn null;"
        )
        self.assertEqual(found(lambdas.Lambda001, self.in_method(cases)), [])

    def test_a_local_of_a_method_outside_an_intervening_class_does_not_clash(
        self,
    ):
        body = (
            "class A {\nvoid m(String s) {\nclass Local {\n"
            f"Function<String, String> build() {{\n{self.maker()}\n}}\n}}\n}}\n}}"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_a_resource_and_a_for_variable_clash(self):
        resource = (
            "try (java.io.StringReader s = null) "
            f"{{\n{self.maker()}\n}}\nreturn null;"
        )
        loop = (
            'for (String s = ""; n < 1; n++) '
            f"{{\n{self.maker()}\n}}\nreturn null;"
        )
        for statements in (resource, loop):
            self.assertEqual(
                found(lambdas.Lambda001, self.in_method(statements)), []
            )

    def test_a_resource_declared_inside_the_body_clashes(self):
        inner = (
            "public String apply(String t) {\n"
            "try (java.io.StringReader s = null) { return t; }\n}"
        )
        creation = f"return new Function<String, String>() {{\n{inner}\n}};"
        body = self.in_method(f'String s = "";\n{creation}')
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_resource_after_the_creation_does_not_clash(self):
        body = self.in_method(
            "try (java.io.StringReader r = new "
            'java.io.StringReader(""); java.io.StringReader s = '
            f"null) {{ n++; }}\n{self.maker()}"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_a_creation_in_a_constructor_and_an_initialiser_is_judged(self):
        init = "{ Object x = new Runnable() { public void run() { } }; }"
        constructor = (
            "A() { Object x = new Runnable() { public void run() { } }; }"
        )
        self.assertEqual(
            len(
                found(
                    lambdas.Lambda001, f"class A {{\n{init}\n{constructor}\n}}"
                )
            ),
            2,
        )

    def test_a_creation_inside_another_anonymous_class_sees_only_its_names(
        self,
    ):
        outer = (
            "Object m(String s) {\nreturn new Object() {\nObject n() {\n"
            "return new Runnable() { public void run() { String s = null; } };\n}\n};\n}"
        )
        self.assertEqual(
            len(found(lambdas.Lambda001, f"class A {{\n{outer}\n}}")), 1
        )

    def test_a_qualified_same_file_interface_is_not_judged(self):
        body = (
            "class A {\ninterface H { void a(); }\nObject m() {\n"
            "return new A.H() { public void a() { } };\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_qualified_jdk_name_that_is_not_the_package_is_not_judged(self):
        body = (
            "class A {\nObject m() {\nreturn new Function.Supplier() {\n"
            "public Object get() { return null; }\n};\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_creation_that_is_not_a_class_type_is_not_judged(self):
        body = "class A {\nObject m() {\nreturn new int[] { 1 };\n}\n}"
        self.assertFalse(outcome(lambdas.Lambda001, body).applicable)

    def test_anonymous_class_in_the_arguments_of_another_sees_the_method_names(
        self,
    ):
        body = (
            "class A {\nvoid m(int x) {\nnew Object(new Runnable() {\n"
            "public void run() { int x = 1; }\n}) { };\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_anonymous_class_in_the_body_of_another_does_not_see_method_names(
        self,
    ):
        body = (
            "class A {\nvoid m(int x) {\nnew Object() {\nvoid f() {\n"
            "Runnable r = new Runnable() {\npublic void run() { int x = 1; }\n};\n}\n};\n}\n}"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_a_creation_with_a_body_of_one_field_is_not_judged(self):
        body = (
            "class A {\nObject m() {\nreturn new Runnable() { int f = "
            "1; };\n}\n}"
        )
        self.assertEqual(found(lambdas.Lambda001, body), [])

    def test_a_creation_with_an_empty_body_is_not_judged(self):
        body = "class A {\nObject m() {\nreturn new Runnable() { };\n}\n}"
        self.assertEqual(found(lambdas.Lambda001, body), [])
        self.assertTrue(outcome(lambdas.Lambda001, body).applicable)

    def test_a_creation_with_no_body_is_not_applicable(self):
        body = "class A {\nObject m() {\nreturn new Runnable();\n}\n}"
        self.assertFalse(outcome(lambdas.Lambda001, body).applicable)

    def test_a_qualified_creation_of_an_interface_is_not_applicable(self):
        body = (
            "class A {\nObject m(A holder) {\nreturn holder.new "
            "Runnable() { public void run() { } };\n}\n}"
        )
        self.assertFalse(outcome(lambdas.Lambda001, body).applicable)

    def test_an_interface_with_one_abstract_method_and_a_default_is_judged(
        self,
    ):
        body = (
            "class A {\ninterface H { void a(); default void b() { } static vo"
            "id c() { } }\n"
            "Object m() {\nreturn new H() { public void a() { } };\n}\n}"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)

    def test_each_kind_of_name_in_the_body_clashes_with_a_name_in_scope(self):
        inners = (
            "for (String s : new String[0]) { }\nreturn t;",
            "try { } catch (RuntimeException s) { }\nreturn t;",
            "Object o = null;\nif (o instanceof String s) { }\nreturn t;",
            "Function<String, String> g = s -> s;\nreturn t;",
        )
        for inner in inners:
            creation = (
                "return new Function<String, String>() {\n"
                f"public String apply(String t) {{\n{inner}\n}}\n}};"
            )
            body = self.in_method(f'String s = "";\n{creation}')
            self.assertEqual(found(lambdas.Lambda001, body), [], inner)

    def test_a_condition_after_the_creation_does_not_bring_its_pattern_in(
        self,
    ):
        made = (
            "new Function<String, String>() { public String "
            "apply(String s) { return s; } }"
        )
        body = self.in_method(
            f"Object c = n > 0 ? {made} : null;\n"
            "if (o instanceof String s) { n++; }\nreturn null;"
        )
        self.assertEqual(len(found(lambdas.Lambda001, body)), 1)


class TheLambda002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(lambdas.Lambda002, lambdas.RULES)

    def test_a_file_with_no_lambda_is_not_applicable(self):
        self.assertFalse(outcome(lambdas.Lambda002, "class A { }").applicable)

    def wrap(self, lambda_text, extra=""):
        return (
            "class A "
            f"{{\n{extra}\nObject m() {{\nreturn {lambda_text};\n}}\n}}"
        )

    def test_a_call_on_a_type_is_reported_at_the_first_token(self):
        body = self.wrap(
            "(Function<String, Integer>) x -> Integer.parseInt(x)"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [(9, 36)])

    def test_this_receiver_is_a_look_alike_and_is_not_judged(self):
        body = self.wrap("(Function<String, String>) x -> this.check(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_an_overloaded_name_is_not_judged_whatever_the_form(self):
        extra = "int p(int a) { return a; }\nint p(long a) { return 0; }"
        plain = self.wrap("(Function<Integer, Integer>) x -> p(x)", extra)
        typed = self.wrap("(Function<Integer, Integer>) x -> A.p(x)", extra)
        self.assertEqual(found(lambdas.Lambda002, plain), [])
        self.assertEqual(found(lambdas.Lambda002, typed), [])

    def test_a_constructor_declared_twice_does_not_exempt_a_creation(self):
        extra = "A(int a) { }\nA(long a) { }"
        body = self.wrap("(Function<Integer, A>) x -> new A(x)", extra)
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_creation_of_an_inner_class_through_an_outer_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> this.new Inner(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_call_with_two_links_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> Type.sub.run(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_lambda_in_brackets_is_judged_at_its_own_token(self):
        body = self.wrap(
            "((Function<String, Integer>) (x) -> Integer.parseInt(x))"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [(9, 37)])

    def test_a_block_body_is_not_an_expression_lambda(self):
        body = self.wrap(
            "(Function<String, Integer>) x -> { return Integer.parseInt(x); }"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_receiver_that_is_a_field_is_not_a_type(self):
        body = self.wrap(
            "(Function<String, Object>) x -> System.out.println(x)"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_qualified_type_receiver_is_judged(self):
        body = self.wrap("(Function<String, Object>) x -> Outer.Inner.make(x)")
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_qualified_type_in_a_creation_is_judged(self):
        body = self.wrap("(Function<String, Object>) x -> new Outer.Inner(x)")
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_lower_case_first_name_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> pkg.Inner.make(x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_different_number_of_arguments_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> Type.make(x, x)")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_creation_with_a_class_body_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> new Item(x) { }")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_body_that_is_not_a_call_is_not_judged(self):
        body = self.wrap("(Function<String, Object>) x -> x")
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_an_unqualified_call_of_a_method_declared_once_is_judged(self):
        extra = "int p(int a) { return a; }"
        body = self.wrap("(Function<Integer, Integer>) x -> p(x)", extra)
        self.assertEqual(len(found(lambdas.Lambda002, body)), 1)

    def test_a_call_in_the_middle_of_the_chain_is_not_judged(self):
        body = self.wrap(
            "(Function<String, Object>) x -> Type.make().Inner.use(x)"
        )
        self.assertEqual(found(lambdas.Lambda002, body), [])

    def test_a_creation_of_a_type_that_starts_in_lower_case_is_not_judged(
        self,
    ):
        for name in ("java.util.ArrayList<>", "box"):
            body = self.wrap(f"(Function<String, Object>) x -> new {name}(x)")
            self.assertEqual(found(lambdas.Lambda002, body), [], name)

    def test_a_creation_through_an_object_is_not_judged(self):
        for outer in ("Outer", "holder"):
            body = self.wrap(
                f"(Function<String, Object>) x -> {outer}.new Inner(x)"
            )
            self.assertEqual(found(lambdas.Lambda002, body), [], outer)
