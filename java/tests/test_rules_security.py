# python-kind: test
"""Tests of the rules in rules/security.py."""

import unittest

from javacheck.rules import security
from javacheck.sources import Source
from javacheck.syntax import parse

SPEC = "import javax.crypto.spec.{};\n"
DIGEST = "import java.security.MessageDigest;\n"
STREAM = "import java.io.ObjectInputStream;\n"


def _run(rule, body, kind="library"):
    head = "" if kind is None else f"// java-kind: {kind}\n\n"
    data = f"{head}package com.example;\n{body}\n".encode("utf-8")
    source = Source("A.java", data, parse.parse(data))
    return rule().check(source)


def _found(rule, body, **kwargs):
    return [
        (item.line, item.column)
        for item in _run(rule, body, **kwargs).findings
    ]


def _expr(text, imports="", fields=""):
    return (
        imports
        + "class A {\n"
        + fields
        + "  Object m(String s, byte[] b) throws Exception {\n    return "
        + text
        + ";\n  }\n}"
    )


def _key(text, name="SecretKeySpec"):
    return _expr(text, SPEC.format(name))


def _query(text, imports=""):
    return _expr(text, imports)


class TheSec001Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec001, security.RULES)

    def test_a_literal_key_is_a_finding_at_the_literal(self):
        body = _key('new SecretKeySpec("k", "AES")')
        self.assertEqual(_found(security.Sec001, body), [(7, 30)])

    def test_a_name_is_not(self):
        body = _key('new SecretKeySpec(b, "AES")')
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_call_on_a_call_is_not(self):
        body = _key('new SecretKeySpec("k".trim().getBytes(), "AES")')
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_second_call_after_the_first_is_not_judged(self):
        body = _key('new SecretKeySpec("k".getBytes().clone(), "AES")')
        self.assertEqual(_found(security.Sec001, body), [])

    def test_an_empty_initialiser_is_a_finding(self):
        body = _key("new IvParameterSpec(new byte[] {})", "IvParameterSpec")
        self.assertEqual(len(_found(security.Sec001, body)), 1)

    def test_a_creation_with_no_argument_is_not(self):
        body = _key("new SecretKeySpec()")
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_type_that_is_not_a_class_type_is_not(self):
        body = _key("new SecretKeySpec[] {null}")
        self.assertEqual(_found(security.Sec001, body), [])

    def test_an_array_of_the_type_is_not_judged(self):
        body = _key("new <String> SecretKeySpec[](b)")
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_call_on_a_literal_with_another_name_is_not(self):
        body = _key('new SecretKeySpec("k".trim(), "AES")')
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_name_that_is_not_imported_is_not_the_jdk_name(self):
        body = _expr('new SecretKeySpec("k", "AES")')
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_field_of_a_literal_is_not(self):
        body = _key('new SecretKeySpec("k".length, "AES")')
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_later_argument_is_not_judged(self):
        body = _key('new SecretKeySpec(b, "AES")')
        self.assertEqual(_found(security.Sec001, body), [])

    def test_a_test_file_is_not_judged(self):
        body = _key('new SecretKeySpec("k", "AES")')
        self.assertFalse(_run(security.Sec001, body, kind="test").applicable)

    def test_a_file_with_no_kind_is_not_judged(self):
        body = _key('new SecretKeySpec("k", "AES")')
        self.assertFalse(_run(security.Sec001, body, kind=None).applicable)


class TheSec002Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec002, security.RULES)

    def test_each_weak_name_is_a_finding_in_any_case(self):
        for name in ("MD2", "md4", "Md5", "SHA-1", "sha1", "sha-1"):
            body = _expr(f'MessageDigest.getInstance("{name}")', DIGEST)
            self.assertEqual(len(_found(security.Sec002, body)), 1, name)

    def test_the_finding_is_at_the_first_token_of_the_call(self):
        body = _expr('MessageDigest.getInstance("MD5")', DIGEST)
        self.assertEqual(_found(security.Sec002, body), [(7, 12)])

    def test_a_strong_name_is_not(self):
        body = _expr('MessageDigest.getInstance("SHA-256")', DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_name_with_other_characters_is_not(self):
        body = _expr('MessageDigest.getInstance("MD5withRSA")', DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_variable_is_not(self):
        body = _expr("MessageDigest.getInstance(s)", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_call_with_no_argument_is_not(self):
        body = _expr("MessageDigest.getInstance()", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_another_method_is_not(self):
        body = _expr('MessageDigest.isEqual("MD5")', DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_chain_that_only_names_the_type_is_not(self):
        body = _expr("MessageDigest.class", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_chain_that_is_only_the_qualified_type_name_is_not(self):
        body = _expr("java.security.MessageDigest", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_qualified_call_is_a_finding(self):
        body = _expr('java.security.MessageDigest.getInstance("MD5")')
        self.assertEqual(len(_found(security.Sec002, body)), 1)

    def test_a_field_of_the_type_is_not_a_call(self):
        body = _expr("MessageDigest.field", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_file_with_no_kind_is_not_judged(self):
        body = _expr('MessageDigest.getInstance("MD5")', DIGEST)
        self.assertFalse(_run(security.Sec002, body, kind=None).applicable)


class TheSec002TextBlockInput(unittest.TestCase):
    def test_a_text_block_is_judged_by_its_value(self):
        text = '"""\n      MD5"""'
        body = _expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(len(_found(security.Sec002, body)), 1)

    def test_a_text_block_that_ends_in_a_line_end_is_not(self):
        text = '"""\n      MD5\n      """'
        body = _expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_text_block_with_crlf_and_a_blank_line_is_judged(self):
        text = '"""\r\n      \r\n      MD5   """'
        body = _expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_text_block_with_a_deeper_line_keeps_its_indent(self):
        text = '"""\n    MD5\n      x"""'
        body = _expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_continued_line_joins_the_next_line(self):
        text = '"""\n      MD\\\n      5"""'
        body = _expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(len(_found(security.Sec002, body)), 1)

    def test_a_continuation_before_the_closing_line_is_judged(self):
        text = '"""\n      MD5\\\n      """'
        body = _expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(len(_found(security.Sec002, body)), 1)

    def test_an_escaped_backslash_is_not_a_continuation(self):
        text = '"""\n      MD5\\\\\n      x"""'
        body = _expr(f"MessageDigest.getInstance({text})", DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])

    def test_a_leading_space_is_not_trimmed(self):
        body = _expr('MessageDigest.getInstance(" MD5")', DIGEST)
        self.assertEqual(_found(security.Sec002, body), [])


class TheSec003Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec003, security.RULES)

    def test_a_creation_is_a_finding_at_the_type_name(self):
        body = _expr("new ObjectInputStream(null)", STREAM)
        self.assertEqual(_found(security.Sec003, body), [(7, 16)])

    def test_a_qualified_name_is_a_finding_at_its_first_token(self):
        body = _expr("new java.io.ObjectInputStream(null)")
        self.assertEqual(_found(security.Sec003, body), [(6, 16)])

    def test_an_array_is_not(self):
        body = _expr("new ObjectInputStream[3]", STREAM)
        self.assertEqual(_found(security.Sec003, body), [])

    def test_an_array_with_type_arguments_is_not(self):
        body = _expr("new <String> ObjectInputStream[](null)", STREAM)
        self.assertEqual(_found(security.Sec003, body), [])

    def test_a_longer_name_is_not(self):
        body = _expr("new ObjectInputStreamX(null)", STREAM)
        self.assertEqual(_found(security.Sec003, body), [])

    def test_a_library_and_an_application_are_judged(self):
        body = _expr("new ObjectInputStream(null)", STREAM)
        judged = _found(security.Sec003, body, kind="application")
        self.assertEqual(len(judged), 1)

    def test_a_test_file_is_not_judged(self):
        body = _expr("new ObjectInputStream(null)", STREAM)
        self.assertFalse(_run(security.Sec003, body, kind="test").applicable)


class TheSec004Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(security.Sec004, security.RULES)

    def test_a_concatenation_with_a_name_is_a_finding_at_the_first_operand(
        self,
    ):
        body = _query('st.executeQuery("a" + s)')
        self.assertEqual(_found(security.Sec004, body), [(6, 28)])

    def test_each_listed_method_is_judged(self):
        for name in security._QUERY_CALLS:
            body = _query(f's.{name}("a" + s)')
            self.assertEqual(len(_found(security.Sec004, body)), 1, name)

    def test_an_unlisted_method_is_not(self):
        body = _query('s.execute("a" + s)')
        self.assertEqual(_found(security.Sec004, body), [])

    def test_a_call_with_no_argument_is_not(self):
        body = _query("s.executeQuery()")
        self.assertEqual(_found(security.Sec004, body), [])
        self.assertEqual(_found(security.Sec004, _query("executeQuery()")), [])

    def test_a_call_with_no_receiver_is_judged(self):
        body = _query('executeQuery("a" + s)')
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_constants_only_are_not(self):
        body = _query('s.executeQuery("a" + Q.TABLE + LIMIT)')
        self.assertEqual(_found(security.Sec004, body), [])

    def test_a_number_operand_is_a_finding(self):
        body = _query('s.executeQuery("a" + 10)')
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_a_trailing_underscore_is_not_a_constant(self):
        body = _query('s.executeQuery("a" + TABLE_)')
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_a_qualified_name_with_a_lower_first_part_is_a_constant(self):
        body = _query('s.executeQuery("a" + q.TABLE)')
        self.assertEqual(_found(security.Sec004, body), [])

    def test_a_qualified_name_with_a_lower_last_part_is_not(self):
        body = _query('s.executeQuery("a" + Q.table)')
        self.assertEqual(len(_found(security.Sec004, body)), 1)



class TheSec004FormatInput(unittest.TestCase):
    def test_a_format_with_a_value_is_a_finding_at_string(self):
        body = _query('s.executeQuery(String.format("a %s", s))')
        self.assertEqual(_found(security.Sec004, body), [(6, 27)])

    def test_a_format_of_constants_is_not(self):
        body = _query('s.executeQuery(String.format("a %s", TABLE))')
        self.assertEqual(_found(security.Sec004, body), [])

    def test_a_format_with_a_locale_constant_is_judged_on_the_rest(self):
        body = _query('s.executeQuery(String.format(Locale.ROOT, "a %s", s))')
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_another_class_format_is_not(self):
        body = _query('s.executeQuery(Other.format("a %s", s))')
        self.assertEqual(_found(security.Sec004, body), [])

    def test_a_format_that_is_not_the_last_call_is_not(self):
        body = _query('s.executeQuery(String.format("a %s", s).trim())')
        self.assertEqual(_found(security.Sec004, body), [])

    def test_another_call_in_the_argument_is_not(self):
        body = _query("s.executeQuery(a.trim())")
        self.assertEqual(_found(security.Sec004, body), [])

    def test_a_chain_ending_in_a_field_is_not(self):
        body = _query("s.executeQuery(a.b)")
        self.assertEqual(_found(security.Sec004, body), [])



class TheSec004FormattedInput(unittest.TestCase):
    def test_formatted_on_a_variable_is_a_finding_at_the_receiver(self):
        body = _query("s.executeQuery(t.formatted(TABLE))")
        self.assertEqual(_found(security.Sec004, body), [(6, 27)])

    def test_formatted_on_a_constant_with_constants_is_not(self):
        body = _query("s.executeQuery(Q.SELECT.formatted(TABLE))")
        self.assertEqual(_found(security.Sec004, body), [])

    def test_formatted_on_a_literal_with_a_value_is_a_finding(self):
        body = _query('s.executeQuery("a %s".formatted(s))')
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_formatted_on_a_call_is_a_finding(self):
        body = _query("s.executeQuery(t().formatted(TABLE))")
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_formatted_on_a_name_with_a_call_link_before_is_a_finding(self):
        body = _query("s.executeQuery(Q.get().formatted(TABLE))")
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_formatted_on_a_this_receiver_is_a_finding(self):
        body = _query("s.executeQuery(this.T.formatted(TABLE))")
        self.assertEqual(len(_found(security.Sec004, body)), 1)

    def test_only_the_first_argument_is_judged(self):
        body = _query('s.executeQuery("a", "b" + s)')
        self.assertEqual(_found(security.Sec004, body), [])

    def test_two_calls_in_one_chain_are_two_findings(self):
        body = _query('s.createQuery("a" + s).createNativeQuery("b" + s)')
        self.assertEqual(len(_found(security.Sec004, body)), 2)

    def test_a_query_in_a_variable_is_not_followed(self):
        body = _query("s.executeQuery(s)")
        self.assertEqual(_found(security.Sec004, body), [])

    def test_a_test_file_is_not_judged(self):
        body = _query('s.executeQuery("a" + s)')
        self.assertFalse(_run(security.Sec004, body, kind="test").applicable)
