# python-kind: test
"""Tests of the 0.2.0 amendments of 13 rules (Java decisions 020 to 025).

Each class checks the edges of one amended text. The golden samples hold
the clauses; these tests hold the boundaries and the look-alikes.
"""

import unittest

from javacheck import names
from javacheck.rules import (
    api,
    api_output,
    errors,
    idioms_data,
    imports,
    immutability_types,
    layout_bytes,
    methods,
    naming_members,
    registry,
    structure,
    testfiles,
)
from javacheck.sources import Source
from javacheck.syntax import parse

LIBRARY = "library"


def source_of(text, kind=LIBRARY, path="A.java"):
    """Make the source of a file with a kind line and a package.

    Args:
        text: The text after the package line.
        kind: The declared kind.
        path: The path of the file.

    Returns:
        The source.
    """
    data = f"// java-kind: {kind}\n\npackage com.example;\n{text}\n".encode()
    return Source(path, data, parse.parse(data, None, path))


def count(rule, text, kind=LIBRARY):
    """Count the findings of a rule on a file.

    Args:
        rule: The rule class.
        text: The text after the package line.
        kind: The declared kind.

    Returns:
        The number of findings.
    """
    return len(rule().check(source_of(text, kind)).findings)


def in_class(members_text):
    """Wrap members in a class.

    Args:
        members_text: The members.

    Returns:
        The source of the class.
    """
    return f"public class A {{\n{members_text}\n}}"


MODULE_INFO = b"// java-kind: library\n\nmodule com.example.app {\n}\n"


def module_source(data=MODULE_INFO, path="src/module-info.java"):
    """Make the source of a module-info.java.

    Args:
        data: The bytes of the file.
        path: The path of the file.

    Returns:
        The source.
    """
    return Source(path, data, parse.parse(data, None, path))


class TheModuleDeclaration(unittest.TestCase):
    def test_a_good_module_info_has_no_finding_from_any_rule(self):
        source = module_source()
        self.assertEqual(source.parsed.state, parse.MODULE)
        for rule in registry.all_rules():
            with self.subTest(rule=rule.rule_id):
                self.assertEqual(rule.check(source).findings, ())

    def test_only_two_rules_judge_a_module(self):
        judging = [
            rule.rule_id
            for rule in registry.all_rules()
            if rule.judges(parse.MODULE)
        ]
        self.assertEqual(judging, ["JAV-LAY-001", "JAV-STRUCT-001"])

    def test_struct_003_006_007_do_not_judge_it(self):
        source = module_source()
        wanted = ("JAV-STRUCT-003", "JAV-STRUCT-006", "JAV-STRUCT-007")
        found = [r for r in registry.all_rules() if r.rule_id in wanted]
        self.assertEqual(len(found), 3)
        for rule in found:
            with self.subTest(rule=rule.rule_id):
                self.assertFalse(rule.check(source).applicable)

    def test_an_ordinary_class_in_module_info_fails_struct_001(self):
        text = "// java-kind: library\n\npublic class A {\n}\n"
        source = module_source(text.encode())
        found = structure.Struct001().check(source).findings
        self.assertEqual([(f.line, f.column) for f in found], [(1, 1)])

    def test_imports_only_in_module_info_fail_struct_001(self):
        text = "// java-kind: library\n\nimport java.util.List;\n"
        source = module_source(text.encode(), "module-info.java")
        self.assertEqual(len(structure.Struct001().check(source).findings), 1)

    def test_the_same_text_in_another_name_is_an_ordinary_file(self):
        text = "// java-kind: library\n\nimport java.util.List;\n"
        source = module_source(text.encode(), "src/other.java")
        self.assertEqual(structure.Struct001().check(source).findings, ())

    def test_the_name_must_be_exactly_module_info(self):
        for path in ("my-module-info.java", "Module-Info.java"):
            with self.subTest(path=path):
                source = module_source(path=path)
                found = structure.Struct001().check(source).findings
                self.assertEqual(len(found), 1)

    def test_layout_001_still_judges_a_byte_order_mark(self):
        source = module_source(b"\xef\xbb\xbf" + MODULE_INFO)
        self.assertEqual(source.parsed.state, parse.MODULE)
        found = layout_bytes.Lay001().check(source).findings
        self.assertEqual([(f.line, f.column) for f in found], [(1, 1)])

    def test_a_newer_form_in_module_info_is_struct_002(self):
        text = (
            "// java-kind: library\n\nimport module java.base;\n\n"
            "module com.example.app {\n}\n"
        )
        source = module_source(text.encode())
        self.assertEqual(source.parsed.state, parse.NEWER)
        self.assertEqual(len(structure.Struct002().check(source).findings), 1)


class TheErr004Rule(unittest.TestCase):
    def count(self, text):
        return count(errors.Err004, text)

    def test_throwable_alone_is_not_judged_where_it_is_hidden(self):
        for code in (
            "void run() throws Throwable {}",
            "private void run() throws Throwable {}",
            "static void run() throws Throwable {}",
            "abstract void run() throws Throwable;",
        ):
            with self.subTest(code=code):
                self.assertEqual(self.count(in_class(code)), 0)

    def test_throwable_is_judged_where_it_is_public_or_protected(self):
        for code in (
            "public void run() throws Throwable {}",
            "protected void run() throws Throwable {}",
            "public static void run() throws Throwable {}",
        ):
            with self.subTest(code=code):
                self.assertEqual(self.count(in_class(code)), 1)

    def test_a_constructor_is_always_judged(self):
        for access in ("", "private ", "protected ", "public "):
            with self.subTest(access=access):
                code = f"{access}A() throws Throwable {{}}"
                self.assertEqual(self.count(in_class(code)), 1)

    def test_exception_is_judged_in_every_case(self):
        for code in (
            "void run() throws Exception {}",
            "private void run() throws Exception {}",
            "private void run() throws Throwable, Exception {}",
        ):
            with self.subTest(code=code):
                self.assertEqual(self.count(in_class(code)), 1)

    def test_both_names_are_one_finding(self):
        code = "public void run() throws Exception, Throwable {}"
        self.assertEqual(self.count(in_class(code)), 1)

    def test_an_interface_method_with_no_access_is_public(self):
        code = "interface I {\n void run() throws Throwable;\n}"
        self.assertEqual(self.count(code), 1)

    def test_a_private_interface_method_is_not_judged(self):
        code = "interface I {\n private void run() throws Throwable {}\n}"
        self.assertEqual(self.count(code), 0)

    def test_the_abstract_method_of_a_functional_interface(self):
        for note in ("@FunctionalInterface", "@java.lang.FunctionalInterface"):
            with self.subTest(note=note):
                code = f"{note}\ninterface I {{\n void run() throws Throwable;\n}}"
                self.assertEqual(self.count(code), 0)

    def test_the_other_methods_of_a_functional_interface_are_judged(self):
        code = (
            "@FunctionalInterface\ninterface I {\n"
            " void run() throws Throwable;\n"
            " default void a() throws Throwable {}\n"
            " static void b() throws Throwable {}\n}"
        )
        self.assertEqual(self.count(code), 2)

    def test_a_functional_interface_with_exception_is_judged(self):
        code = (
            "@FunctionalInterface\ninterface I {\n void run() throws Exception;\n}"
        )
        self.assertEqual(self.count(code), 1)

    def test_another_annotation_does_not_make_it_functional(self):
        code = "@Deprecated\ninterface I {\n void run() throws Throwable;\n}"
        self.assertEqual(self.count(code), 1)

    def test_a_plain_interface_is_judged(self):
        code = "interface I {\n void run() throws Throwable;\n}"
        self.assertEqual(self.count(code), 1)

    def test_a_declared_functional_interface_is_not_the_jdk_one(self):
        code = (
            "@interface FunctionalInterface {}\n"
            "@FunctionalInterface\ninterface I {\n void run() throws Throwable;\n}"
        )
        self.assertEqual(self.count(code), 1)

    def test_override_exempts_both_names(self):
        code = "@Override public void run() throws Exception, Throwable {}"
        self.assertEqual(self.count(in_class(code)), 0)


class TheErr002Rule(unittest.TestCase):
    def count(self, body):
        text = in_class(f"void m() {{\n{body}\n}}")
        return count(errors.Err002, text)

    def test_a_try_that_only_closes_is_not_judged(self):
        for body in (
            "try { r.close(); } catch (Exception e) { }",
            "try { close(); } catch (Throwable t) { }",
            "try { a.b.close(); } catch (Exception e) { }",
            "try (R r = open()) { r.close(); } catch (Exception e) { }",
            "try { r.close(); } catch (IOException | Exception e) { }",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.count(body), 0)

    def test_a_close_with_an_argument_is_judged(self):
        body = "try { r.close(1); } catch (Exception e) { }"
        self.assertEqual(self.count(body), 1)

    def test_more_than_one_statement_is_judged(self):
        for body in (
            "try { r.close(); r.flush(); } catch (Exception e) { }",
            "try { r.close(); r.close(); } catch (Exception e) { }",
            "try { } catch (Exception e) { }",
            "try { int x = 1; } catch (Exception e) { }",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.count(body), 1)

    def test_another_call_is_judged(self):
        body = "try { r.flush(); } catch (Exception e) { }"
        self.assertEqual(self.count(body), 1)

    def test_a_chain_that_ends_in_close_counts(self):
        body = "try { a().b().close(); } catch (Exception e) { }"
        self.assertEqual(self.count(body), 0)


class TheTest002Amendment(unittest.TestCase):
    def count(self, code):
        text = in_class(f"void m() {{\n{code}\n}}")
        return count(testfiles.Test002, text, "test")

    def test_a_short_decimal_literal_is_not_judged(self):
        for argument in ("0", "1", "9", "10", "50", "99", "100"):
            with self.subTest(argument=argument):
                self.assertEqual(self.count(f"Thread.sleep({argument});"), 0)

    def test_the_qualified_name_gets_the_same_exemption(self):
        self.assertEqual(self.count("java.lang.Thread.sleep(100);"), 0)
        self.assertEqual(self.count("java.lang.Thread.sleep(101);"), 1)

    def test_a_longer_or_other_form_is_judged(self):
        for argument in (
            "101",
            "1000",
            "00",
            "007",
            "010",
            "0_1",
            "1_0",
            "100L",
            "50l",
            "0x10",
            "0b1",
            "0.5",
            "-1",
            "(50)",
            "'a'",
            "50 + 0",
            "delay",
            "50, 0",
            "",
        ):
            with self.subTest(argument=argument):
                self.assertEqual(self.count(f"Thread.sleep({argument});"), 1)

    def test_a_very_long_literal_is_judged_and_does_not_fail(self):
        digits = "9" * 30
        self.assertEqual(self.count(f"Thread.sleep({digits});"), 1)

    def test_the_kinds_other_than_test_are_not_judged(self):
        for kind in ("library", "application"):
            text = in_class("void m() {\nThread.sleep(500);\n}")
            self.assertFalse(
                testfiles.Test002().check(source_of(text, kind)).applicable
            )


class TheImp005Amendment(unittest.TestCase):
    def count(self, lines):
        return count(imports.Imp005, f"{lines}\nclass A {{}}")

    def test_a_type_of_httpserver_is_not_judged(self):
        for line in (
            "import com.sun.net.httpserver.HttpServer;",
            "import com.sun.net.httpserver.HttpServer.Builder;",
            "import static com.sun.net.httpserver.HttpServer.create;",
            "import static com.sun.net.httpserver.HttpServer.*;",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.count(line), 0)

    def test_a_package_inside_it_is_judged(self):
        for line in (
            "import com.sun.net.httpserver.spi.HttpServerProvider;",
            "import com.sun.net.httpserver.*;",
            "import com.sun.net.httpserver._Odd;",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.count(line), 1)

    def test_a_look_alike_package_is_judged(self):
        for line in (
            "import com.sun.net.HttpServer;",
            "import com.sun.net.httpserverx.HttpServer;",
            "import com.sun.Other;",
            "import sun.net.httpserver.HttpServer;",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.count(line), 1)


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
            "void m(C c, M m) {\n c.getRecordComponents();\n m.setAccessible(true);\n}",
            "void m(C c, M m) {\n getRecordComponents();\n m.trySetAccessible();\n}",
            "void m(C c, M m) {\n x.y().getRecordComponents();\n setAccessible(true);\n}",
            "A(C c, M m) {\n c.getRecordComponents();\n m.setAccessible(true);\n}",
        ):
            with self.subTest(code=code):
                self.assertEqual(self.count(code), 0)

    def test_the_call_must_have_no_arguments(self):
        for call in ("c.getRecordComponents(1)", "getRecordComponents(c)"):
            with self.subTest(call=call):
                code = f"void m(C c, M m) {{\n {call};\n m.setAccessible(true);\n}}"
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
        for name in ("Loggers", "Blogger", "Consolelogger", "LoggerX", "logger"):
            with self.subTest(name=name):
                self.assertEqual(
                    self.count(f"class {name} {{\n{self.PRINT}\n}}"), 1
                )

    def test_a_nested_type_follows_the_top_level_type(self):
        inside = f"class Outer {{\n static class Logger {{\n{self.PRINT}\n }}\n}}"
        self.assertEqual(self.count(inside), 1)
        outside = f"class ALogger {{\n static class Other {{\n{self.PRINT}\n }}\n}}"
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
            f" C(int a) {{}}\n C({self.PARAMETERS}) {{\n this(a);\n }}\n }}\n}}"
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
            "import java.util.OptionalLong;\nimport java.util.OptionalDouble;\n"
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
        for name in ("flatMap", "andThen", "orElse"):
            for parameters in ("", "Object a", "Object a, Object b"):
                for result in ("void", "Object"):
                    with self.subTest(name=name, parameters=parameters):
                        code = f"{result} {name}({parameters}) {{}}"
                        self.assertEqual(self.count(code), 0)

    def test_the_look_alikes_are_judged(self):
        for name in ("orElseGet", "orElseThrow", "flatmap", "FlatMap", "then"):
            with self.subTest(name=name):
                code = f"void {name}(Object a) {{}}"
                self.assertEqual(self.count(code), 1)


if __name__ == "__main__":
    unittest.main()
