# python-kind: test
"""Tests of the rules in rules/security.py."""

import unittest

from javacheck.rules import security
from javacheck.sources import Source
from javacheck.syntax import parse

SPEC = "import javax.crypto.spec.{};\n"
DIGEST = "import java.security.MessageDigest;\n"
STREAM = "import java.io.ObjectInputStream;\n"


def run(rule, body, kind="library"):
    head = "" if kind is None else f"// java-kind: {kind}\n\n"
    data = f"{head}package com.example;\n{body}\n".encode("utf-8")
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def found(rule, body, **kwargs):
    return [(f.line, f.column) for f in run(rule, body, **kwargs).findings]


def expr(text, imports="", fields=""):
    return (
        imports
        + "class A {\n"
        + fields
        + "  Object m(String s, byte[] b) throws Exception {\n    return "
        + text
        + ";\n  }\n}"
    )


def key(text, name="SecretKeySpec"):
    return expr(text, SPEC.format(name))


def query(text, imports=""):
    return expr(text, imports)


class TheSec001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec001, security.RULES)

    def test_a_literal_key_is_a_finding_at_the_literal(self):
        body = key('new SecretKeySpec("k", "AES")')
        self.assertEqual(found(security.Sec001, body), [(7, 30)])

    def test_a_name_is_not(self):
        self.assertEqual(found(security.Sec001, key('new SecretKeySpec(b, "AES")')), [])

    def test_a_call_on_a_call_is_not(self):
        body = key('new SecretKeySpec("k".trim().getBytes(), "AES")')
        self.assertEqual(found(security.Sec001, body), [])

    def test_a_second_call_after_the_first_is_not_judged(self):
        body = key('new SecretKeySpec("k".getBytes().clone(), "AES")')
        self.assertEqual(found(security.Sec001, body), [])

    def test_an_empty_initialiser_is_a_finding(self):
        body = key("new IvParameterSpec(new byte[] {})", "IvParameterSpec")
        self.assertEqual(len(found(security.Sec001, body)), 1)

    def test_a_creation_with_no_argument_is_not(self):
        body = key("new SecretKeySpec()")
        self.assertEqual(found(security.Sec001, body), [])

    def test_a_type_that_is_not_a_class_type_is_not(self):
        body = key("new SecretKeySpec[] {null}")
        self.assertEqual(found(security.Sec001, body), [])

    def test_an_array_of_the_type_is_not_judged(self):
        body = key("new <String> SecretKeySpec[](b)")
        self.assertEqual(found(security.Sec001, body), [])

    def test_a_call_on_a_literal_with_another_name_is_not(self):
        body = key('new SecretKeySpec("k".trim(), "AES")')
        self.assertEqual(found(security.Sec001, body), [])

    def test_a_name_that_is_not_imported_is_not_the_jdk_name(self):
        body = expr('new SecretKeySpec("k", "AES")')
        self.assertEqual(found(security.Sec001, body), [])

    def test_a_field_of_a_literal_is_not(self):
        body = key('new SecretKeySpec("k".length, "AES")')
        self.assertEqual(found(security.Sec001, body), [])

    def test_a_later_argument_is_not_judged(self):
        body = key('new SecretKeySpec(b, "AES")')
        self.assertEqual(found(security.Sec001, body), [])

    def test_a_test_file_is_not_judged(self):
        body = key('new SecretKeySpec("k", "AES")')
        self.assertFalse(run(security.Sec001, body, kind="test").applicable)

    def test_a_file_with_no_kind_is_not_judged(self):
        body = key('new SecretKeySpec("k", "AES")')
        self.assertFalse(run(security.Sec001, body, kind=None).applicable)


class TheSec002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec002, security.RULES)

    def test_each_weak_name_is_a_finding_in_any_case(self):
        for name in ("MD2", "md4", "Md5", "SHA-1", "sha1", "sha-1"):
            body = expr(f'MessageDigest.getInstance("{name}")', DIGEST)
            self.assertEqual(len(found(security.Sec002, body)), 1, name)

    def test_the_finding_is_at_the_first_token_of_the_call(self):
        body = expr('MessageDigest.getInstance("MD5")', DIGEST)
        self.assertEqual(found(security.Sec002, body), [(7, 12)])

    def test_a_strong_name_is_not(self):
        body = expr('MessageDigest.getInstance("SHA-256")', DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_name_with_other_characters_is_not(self):
        body = expr('MessageDigest.getInstance("MD5withRSA")', DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_variable_is_not(self):
        body = expr("MessageDigest.getInstance(s)", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_call_with_no_argument_is_not(self):
        body = expr("MessageDigest.getInstance()", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_another_method_is_not(self):
        body = expr('MessageDigest.isEqual("MD5")', DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_chain_that_only_names_the_type_is_not(self):
        body = expr("MessageDigest.class", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_text_block_is_judged_by_its_value(self):
        text = '"""\n      MD5"""'
        body = expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(len(found(security.Sec002, body)), 1)

    def test_a_text_block_that_ends_in_a_line_end_is_not(self):
        text = '"""\n      MD5\n      """'
        body = expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_text_block_with_crlf_and_a_blank_line_is_judged(self):
        text = '"""\r\n      \r\n      MD5   """'
        body = expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_text_block_with_a_deeper_line_keeps_its_indent(self):
        text = '"""\n    MD5\n      x"""'
        body = expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_continued_line_joins_the_next_line(self):
        text = '"""\n      MD\\\n      5"""'
        body = expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(len(found(security.Sec002, body)), 1)

    def test_a_continuation_before_the_closing_line_is_judged(self):
        text = '"""\n      MD5\\\n      """'
        body = expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(len(found(security.Sec002, body)), 1)

    def test_an_escaped_backslash_is_not_a_continuation(self):
        text = '"""\n      MD5\\\\\n      x"""'
        body = expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_leading_space_is_not_trimmed(self):
        body = expr('MessageDigest.getInstance(" MD5")', DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_chain_that_is_only_the_qualified_type_name_is_not(self):
        body = expr("java.security.MessageDigest", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_qualified_call_is_a_finding(self):
        body = expr('java.security.MessageDigest.getInstance("MD5")')
        self.assertEqual(len(found(security.Sec002, body)), 1)

    def test_a_field_of_the_type_is_not_a_call(self):
        body = expr("MessageDigest.field", DIGEST)
        self.assertEqual(found(security.Sec002, body), [])

    def test_a_file_with_no_kind_is_not_judged(self):
        body = expr('MessageDigest.getInstance("MD5")', DIGEST)
        self.assertFalse(run(security.Sec002, body, kind=None).applicable)


class TheSec003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec003, security.RULES)

    def test_a_creation_is_a_finding_at_the_type_name(self):
        body = expr("new ObjectInputStream(null)", STREAM)
        self.assertEqual(found(security.Sec003, body), [(7, 16)])

    def test_a_qualified_name_is_a_finding_at_its_first_token(self):
        body = expr("new java.io.ObjectInputStream(null)")
        self.assertEqual(found(security.Sec003, body), [(6, 16)])

    def test_an_array_is_not(self):
        body = expr("new ObjectInputStream[3]", STREAM)
        self.assertEqual(found(security.Sec003, body), [])

    def test_an_array_with_type_arguments_is_not(self):
        body = expr("new <String> ObjectInputStream[](null)", STREAM)
        self.assertEqual(found(security.Sec003, body), [])

    def test_a_longer_name_is_not(self):
        body = expr("new ObjectInputStreamX(null)", STREAM)
        self.assertEqual(found(security.Sec003, body), [])

    def test_a_library_and_an_application_are_judged(self):
        body = expr("new ObjectInputStream(null)", STREAM)
        self.assertEqual(len(found(security.Sec003, body, kind="application")), 1)

    def test_a_test_file_is_not_judged(self):
        body = expr("new ObjectInputStream(null)", STREAM)
        self.assertFalse(run(security.Sec003, body, kind="test").applicable)


class TheSec004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec004, security.RULES)

    def test_a_concatenation_with_a_name_is_a_finding_at_the_first_operand(self):
        body = query('st.executeQuery("a" + s)')
        self.assertEqual(found(security.Sec004, body), [(6, 28)])

    def test_each_listed_method_is_judged(self):
        for name in security._QUERY_CALLS:
            body = query(f's.{name}("a" + s)')
            self.assertEqual(len(found(security.Sec004, body)), 1, name)

    def test_an_unlisted_method_is_not(self):
        self.assertEqual(found(security.Sec004, query('s.execute("a" + s)')), [])

    def test_a_call_with_no_argument_is_not(self):
        self.assertEqual(found(security.Sec004, query("s.executeQuery()")), [])
        self.assertEqual(found(security.Sec004, query("executeQuery()")), [])

    def test_a_call_with_no_receiver_is_judged(self):
        self.assertEqual(len(found(security.Sec004, query('executeQuery("a" + s)'))), 1)

    def test_constants_only_are_not(self):
        body = query('s.executeQuery("a" + Q.TABLE + LIMIT)')
        self.assertEqual(found(security.Sec004, body), [])

    def test_a_number_operand_is_a_finding(self):
        self.assertEqual(len(found(security.Sec004, query('s.executeQuery("a" + 10)'))), 1)

    def test_a_trailing_underscore_is_not_a_constant(self):
        self.assertEqual(len(found(security.Sec004, query('s.executeQuery("a" + TABLE_)'))), 1)

    def test_a_qualified_name_with_a_lower_first_part_is_a_constant(self):
        self.assertEqual(found(security.Sec004, query('s.executeQuery("a" + q.TABLE)')), [])

    def test_a_qualified_name_with_a_lower_last_part_is_not(self):
        self.assertEqual(len(found(security.Sec004, query('s.executeQuery("a" + Q.table)'))), 1)

    def test_a_format_with_a_value_is_a_finding_at_string(self):
        body = query('s.executeQuery(String.format("a %s", s))')
        self.assertEqual(found(security.Sec004, body), [(6, 27)])

    def test_a_format_of_constants_is_not(self):
        body = query('s.executeQuery(String.format("a %s", TABLE))')
        self.assertEqual(found(security.Sec004, body), [])

    def test_a_format_with_a_locale_constant_is_judged_on_the_rest(self):
        body = query('s.executeQuery(String.format(Locale.ROOT, "a %s", s))')
        self.assertEqual(len(found(security.Sec004, body)), 1)

    def test_another_class_format_is_not(self):
        body = query('s.executeQuery(Other.format("a %s", s))')
        self.assertEqual(found(security.Sec004, body), [])

    def test_a_format_that_is_not_the_last_call_is_not(self):
        body = query('s.executeQuery(String.format("a %s", s).trim())')
        self.assertEqual(found(security.Sec004, body), [])

    def test_another_call_in_the_argument_is_not(self):
        body = query("s.executeQuery(a.trim())")
        self.assertEqual(found(security.Sec004, body), [])

    def test_a_chain_ending_in_a_field_is_not(self):
        self.assertEqual(found(security.Sec004, query("s.executeQuery(a.b)")), [])

    def test_formatted_on_a_variable_is_a_finding_at_the_receiver(self):
        self.assertEqual(found(security.Sec004, query("s.executeQuery(t.formatted(TABLE))")), [(6, 27)])

    def test_formatted_on_a_constant_with_constants_is_not(self):
        body = query("s.executeQuery(Q.SELECT.formatted(TABLE))")
        self.assertEqual(found(security.Sec004, body), [])

    def test_formatted_on_a_literal_with_a_value_is_a_finding(self):
        body = query('s.executeQuery("a %s".formatted(s))')
        self.assertEqual(len(found(security.Sec004, body)), 1)

    def test_formatted_on_a_call_is_a_finding(self):
        body = query("s.executeQuery(t().formatted(TABLE))")
        self.assertEqual(len(found(security.Sec004, body)), 1)

    def test_formatted_on_a_name_with_a_call_link_before_is_a_finding(self):
        body = query("s.executeQuery(Q.get().formatted(TABLE))")
        self.assertEqual(len(found(security.Sec004, body)), 1)

    def test_formatted_on_a_this_receiver_is_a_finding(self):
        body = query("s.executeQuery(this.T.formatted(TABLE))")
        self.assertEqual(len(found(security.Sec004, body)), 1)

    def test_only_the_first_argument_is_judged(self):
        self.assertEqual(found(security.Sec004, query('s.executeQuery("a", "b" + s)')), [])

    def test_two_calls_in_one_chain_are_two_findings(self):
        body = query('s.createQuery("a" + s).createNativeQuery("b" + s)')
        self.assertEqual(len(found(security.Sec004, body)), 2)

    def test_a_query_in_a_variable_is_not_followed(self):
        self.assertEqual(found(security.Sec004, query("s.executeQuery(s)")), [])

    def test_a_test_file_is_not_judged(self):
        body = query('s.executeQuery("a" + s)')
        self.assertFalse(run(security.Sec004, body, kind="test").applicable)
