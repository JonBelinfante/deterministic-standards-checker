# python-kind: test
"""More tests of the 0.2.0 amendments (Java decisions 020 to 025).

They continue `tests/test_rules_amended.py`: the edges of the amended
texts of API-002 and the rules after it.
"""

import itertools
import unittest

from javacheck import names
from javacheck.rules import (
    api,
    api_output,
    idioms_data,
    immutability_types,
    methods,
    naming_members,
)
from javacheck.sources import Source
from javacheck.syntax import parse
from tests.amended_support import count, in_class


class TheApi002Amendment(unittest.TestCase):
    IMPORTS = "import java.util.Date;\nimport java.util.Calendar;\n"

    def count(self, members_text):
        return count(api.Api002, self.IMPORTS + in_class(members_text))

    def test_a_method_that_converts_is_not_judged(self):
        for call in (
            "d.toInstant()",
            "c.toZonedDateTime()",
            "toInstant()",
            "Date.from(i)",
            "java.util.Date.from(i)",
            "java.util.GregorianCalendar.from(z)",
            "a.b().toInstant()",
        ):
            with self.subTest(call=call):
                code = f"void m(Date d) {{\n Object o = {call};\n}}"
                self.assertEqual(self.count(code), 0)

    def test_the_signature_belongs_to_the_method(self):
        code = "Date m(Date d) {\n return Date.from(d.toInstant());\n}"
        self.assertEqual(self.count(code), 0)

    def test_a_constructor_and_a_compact_constructor_convert(self):
        code = "A(Date d) {\n Object o = d.toInstant();\n}"
        self.assertEqual(self.count(code), 0)
        record = "record R(Date d) {\n R {\n Object o = d.toInstant();\n }\n}"
        self.assertEqual(self.count(record), 1)

    def test_a_conversion_beside_it_is_not_enough(self):
        for code in (
            "Date field = new Date();",
            "static {\n Object o = new Date().toInstant();\n}",
            "void m() {\n Date d = new Date();\n}",
            "void m(Date d) {\n Object o = Date::from;\n}",
            "void m(Date d) {\n Object o = Date::toInstant;\n}",
            "void m(Date d) {\n Object o = other.from(d);\n}",
            "void m(Date d) {\n Object o = Calendar.from(d);\n}",
        ):
            with self.subTest(code=code):
                self.assertGreaterEqual(self.count(code), 1)

    def test_a_lambda_belongs_to_its_method(self):
        code = (
            "void m(Date d) {\n Runnable r = () -> d.toInstant();\n"
            " Date x = null;\n}"
        )
        self.assertEqual(self.count(code), 0)

    def test_a_local_class_is_a_method_of_its_own(self):
        code = (
            "void m() {\n class L {\n Date d;\n }\n"
            " Object o = new Date().toInstant();\n}"
        )
        self.assertEqual(self.count(code), 1)

    def test_a_file_with_no_kind_is_not_judged(self):
        data = b"package com.example;\nclass A { java.util.Date d; }\n"
        source = Source("A.java", data, parse.parse(data))
        self.assertEqual(api.Api002().check(source).findings, ())


class TheApi006Amendment(unittest.TestCase):
    def count(self, members_text):
        return count(api.Api006, in_class(members_text))

    def test_a_method_that_reads_the_components_is_not_judged(self):
        for code in (
            "void m(C c, M m) {\n c.getRecordComponents();\n"
            " m.setAccessible(true);\n}",
            "void m(C c, M m) {\n getRecordComponents();\n"
            " m.trySetAccessible();\n}",
            "void m(C c, M m) {\n x.y().getRecordComponents();\n"
            " setAccessible(true);\n}",
            "A(C c, M m) {\n c.getRecordComponents();\n"
            " m.setAccessible(true);\n}",
        ):
            with self.subTest(code=code):
                self.assertEqual(self.count(code), 0)

    def test_the_call_must_have_no_arguments(self):
        for call in ("c.getRecordComponents(1)", "getRecordComponents(c)"):
            with self.subTest(call=call):
                code = (
                    f"void m(C c, M m) {{\n {call};\n"
                    " m.setAccessible(true);\n}"
                )
                self.assertEqual(self.count(code), 1)

    def test_it_must_be_in_the_same_method(self):
        code = (
            "void a(C c) {\n c.getRecordComponents();\n}\n"
            "void b(M m) {\n m.setAccessible(true);\n}"
        )
        self.assertEqual(self.count(code), 1)

    def test_an_initialiser_is_not_a_method(self):
        code = "{\n c.getRecordComponents();\n m.setAccessible(true);\n}"
        self.assertEqual(self.count(code), 1)

    def test_a_field_initialiser_is_judged(self):
        code = "boolean b = m.trySetAccessible();"
        self.assertEqual(self.count(code), 1)

    def test_every_call_of_the_method_is_exempt(self):
        code = (
            "void m(C c, M a, M b) {\n c.getRecordComponents();\n"
            " a.setAccessible(true);\n b.setAccessible(true);\n}"
        )
        self.assertEqual(self.count(code), 0)


class TheLastWord(unittest.TestCase):
    def test_the_last_word_of_a_name(self):
        for name, word in (
            ("ConsoleLogger", "Logger"),
            ("Logger", "Logger"),
            ("ConsoleLogger2", "Logger"),
            ("File_Logger_", "Logger"),
            ("Blogger", "Blogger"),
            ("Loggers", "Loggers"),
            ("Consolelogger", "Consolelogger"),
            ("LoggerX", "X"),
            ("ABC", "C"),
            ("logger", ""),
            ("", ""),
            ("_", ""),
        ):
            with self.subTest(name=name):
                self.assertEqual(names.last_word(name), word)


class TheApi007Amendment(unittest.TestCase):
    PRINT = "void log() {\n System.out.println(1);\n}"

    def count(self, text):
        return count(api_output.Api007, text)

    def test_a_type_named_for_a_logger_is_not_judged(self):
        for name in ("Logger", "ConsoleLogger", "Logger2", "File_Logger_"):
            with self.subTest(name=name):
                self.assertEqual(
                    self.count(f"class {name} {{\n{self.PRINT}\n}}"), 0
                )

    def test_a_look_alike_is_judged(self):
        names = ("Loggers", "Blogger", "Consolelogger", "LoggerX", "logger")
        for name in names:
            with self.subTest(name=name):
                self.assertEqual(
                    self.count(f"class {name} {{\n{self.PRINT}\n}}"), 1
                )

    def test_a_nested_type_follows_the_top_level_type(self):
        inside = (
            f"class Outer {{\n static class Logger {{\n{self.PRINT}\n"
            " }\n}"
        )
        self.assertEqual(self.count(inside), 1)
        outside = (
            f"class ALogger {{\n static class Other {{\n{self.PRINT}\n"
            " }\n}"
        )
        self.assertEqual(self.count(outside), 0)

    def test_two_top_level_types_are_judged_each(self):
        text = (
            f"class ALogger {{\n{self.PRINT}\n}}\n"
            f"class Other {{\n{self.PRINT}\n}}"
        )
        self.assertEqual(self.count(text), 1)

    def test_a_stack_trace_without_a_receiver_is_exempt_too(self):
        code = "void log() {\n printStackTrace(System.err);\n}"
        self.assertEqual(self.count(f"class ALogger {{\n{code}\n}}"), 0)
        self.assertEqual(self.count(f"class Other {{\n{code}\n}}"), 1)


class TheFunc003Amendment(unittest.TestCase):
    PARAMETERS = "int a, int b, int c, int d, int e, int f"
    CALL = "this(a, b, c, d, e);"

    def count(self, text):
        return count(methods.Func003, text)

    def record(self, body):
        return (
            "record R(int a, int b, int c, int d, int e) {\n"
            f" R({self.PARAMETERS}) {{\n{body}\n }}\n}}"
        )

    def test_a_record_constructor_that_only_calls_this_is_not_judged(self):
        self.assertEqual(self.count(self.record(self.CALL)), 0)

    def test_it_must_be_the_whole_body(self):
        for body in (
            f"{self.CALL}\n int x = 1;",
            "",
            ";",
            "super();",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.count(self.record(body)), 1)

    def test_a_class_constructor_is_judged(self):
        text = (
            f"class C {{\n C(int a) {{}}\n C({self.PARAMETERS}) {{\n"
            " this(a);\n }\n}"
        )
        self.assertEqual(self.count(text), 1)

    def test_a_class_inside_a_record_is_judged(self):
        text = (
            "record R(int a) {\n static class C {\n"
            f" C(int a) {{}}\n C({self.PARAMETERS}) {{\n this(a);\n"
            " }\n }\n}"
        )
        self.assertEqual(self.count(text), 1)

    def test_a_method_of_a_record_is_judged(self):
        text = f"record R(int a) {{\n void m({self.PARAMETERS}) {{}}\n}}"
        self.assertEqual(self.count(text), 1)


class TheIdiom008Amendment(unittest.TestCase):
    def data_class(self, modifiers, constructor_modifiers):
        return (
            f"{modifiers} final class P {{\n private final int x;\n"
            f" {constructor_modifiers} P(int x) {{\n this.x = x;\n }}\n"
            " int x() {\n return x;\n }\n"
            " public boolean equals(Object o) {\n return o == this;\n }\n"
            " public int hashCode() {\n return 1;\n }\n"
            ' public String toString() {\n return "P";\n }\n}'
        )

    def count(self, text):
        return count(idioms_data.Idiom008, text)

    def test_a_public_class_with_a_private_constructor_is_not_judged(self):
        self.assertEqual(self.count(self.data_class("public", "private")), 0)

    def test_the_others_are_judged(self):
        for modifiers, constructor in (
            ("public", ""),
            ("public", "public"),
            ("public", "protected"),
            ("", "private"),
            ("", ""),
            ("protected", "private"),
        ):
            with self.subTest(modifiers=modifiers, constructor=constructor):
                text = self.data_class(modifiers, constructor)
                self.assertEqual(self.count(text), 1)


class TheImm006Amendment(unittest.TestCase):
    def count(self, members_text):
        text = (
            "import java.util.Optional;\nimport java.util.OptionalInt;\n"
            "import java.util.OptionalLong;\n"
            "import java.util.OptionalDouble;\n"
            + in_class(members_text)
        )
        return count(immutability_types.Imm006, text)

    def test_an_unbounded_wildcard_is_not_judged(self):
        for code in (
            "Optional<?> a;",
            "Optional<?>[] a;",
            "void m(Optional<?>... a) {}",
            "void m(Optional<?> a) {}",
            "A(Optional<?> a) {}",
            "record R(Optional<?> a) {}",
        ):
            with self.subTest(code=code):
                self.assertEqual(self.count(code), 0)

    def test_every_other_form_is_judged(self):
        for code in (
            "Optional<? extends Number> a;",
            "Optional<? super Number> a;",
            "Optional<Object> a;",
            "Optional<Optional<?>> a;",
            "Optional a;",
            "java.util.Optional<?> a;",
            "OptionalInt a;",
            "OptionalLong a;",
            "OptionalDouble a;",
            "Optional<A, B> a;",
        ):
            with self.subTest(code=code):
                self.assertEqual(self.count(code), 1)

    def test_one_declaration_of_several_names_is_one_finding(self):
        self.assertEqual(self.count("Optional<String> a, b;"), 1)


class TheName011Amendment(unittest.TestCase):
    def count(self, members_text):
        return count(naming_members.Name011, in_class(members_text))

    def test_the_chaining_names_are_not_judged(self):
        names = ("flatMap", "andThen", "orElse")
        parameter_lists = ("", "Object a", "Object a, Object b")
        for name, parameters, result in itertools.product(
            names, parameter_lists, ("void", "Object")
        ):
            with self.subTest(name=name, parameters=parameters):
                code = f"{result} {name}({parameters}) {{}}"
                self.assertEqual(self.count(code), 0)

    def test_the_look_alikes_are_judged(self):
        for name in ("orElseGet", "orElseThrow", "flatmap", "FlatMap", "then"):
            with self.subTest(name=name):
                code = f"void {name}(Object a) {{}}"
                self.assertEqual(self.count(code), 1)
