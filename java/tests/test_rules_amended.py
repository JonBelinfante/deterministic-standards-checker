# python-kind: test
"""Tests of the 0.2.0 amendments of 13 rules (Java decisions 20-25).

Each class checks the edges of one amended text. The golden samples hold
the clauses; these tests hold the boundaries and the look-alikes.
"""

import unittest

from javacheck.rules import (
    errors,
    imports,
    layout_bytes,
    registry,
    structure,
    testfiles,
)
from javacheck.sources import Source
from javacheck.syntax import parse
from tests.amended_support import count, in_class, source_of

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
        found = [
            rule for rule in registry.all_rules() if rule.rule_id in wanted
        ]
        self.assertEqual(len(found), 3)
        for rule in found:
            with self.subTest(rule=rule.rule_id):
                self.assertFalse(rule.check(source).applicable)

    def test_an_ordinary_class_in_module_info_fails_struct_001(self):
        text = "// java-kind: library\n\npublic class A {\n}\n"
        source = module_source(text.encode())
        found = structure.Struct001().check(source).findings
        self.assertEqual([(one.line, one.column) for one in found], [(1, 1)])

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
        self.assertEqual([(one.line, one.column) for one in found], [(1, 1)])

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
                code = (
                    f"{note}\ninterface I {{\n"
                    " void run() throws Throwable;\n}"
                )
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
            "@FunctionalInterface\ninterface I {\n"
            " void run() throws Exception;\n}"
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
            "@FunctionalInterface\ninterface I {\n"
            " void run() throws Throwable;\n}"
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
