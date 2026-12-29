# python-kind: test
"""The tests of the documentation rules DOC-006 and DOC-007."""

import unittest

from javacheck.rules import documentation
from tests.test_rules_documentation import cls, found, run


class TheDoc006Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(documentation.Doc006, documentation.RULES)

    def test_a_file_with_no_javadoc_is_not_applicable(self):
        self.assertFalse(run(documentation.Doc006, "class A { }").applicable)

    def test_an_author_tag_fails_at_the_opening(self):
        body = "/**\n * A.\n *\n * @author Jane\n */\nclass A { }"
        self.assertEqual(found(documentation.Doc006, body), [(4, 1)])

    def test_two_tags_in_one_comment_are_one_finding(self):
        body = "/**\n * A.\n * @author Jane\n * @author Joe\n */\nclass A { }"
        self.assertEqual(found(documentation.Doc006, body), [(4, 1)])

    def test_a_longer_tag_name_is_another_tag(self):
        body = (
            "/**\n * A.\n * @authors Jane\n * @authority x\n */\nclass A { }"
        )
        self.assertEqual(found(documentation.Doc006, body), [])

    def test_the_word_in_a_sentence_is_not_a_tag(self):
        self.assertEqual(
            found(
                documentation.Doc006, "/** Says @author here. */\nclass A { }"
            ),
            [],
        )

    def test_an_ordinary_comment_is_not_judged(self):
        self.assertEqual(
            found(
                documentation.Doc006, "/*\n * @author Jane\n */\nclass A { }"
            ),
            [],
        )

    def test_a_test_file_is_judged(self):
        self.assertEqual(
            found(
                documentation.Doc006,
                "/** @author J */\nclass A { }",
                kind="test",
            ),
            [(4, 1)],
        )

    def test_the_detail_quotes_no_value(self):
        detail = (
            run(documentation.Doc006, "/** @author Zq9x */\nclass A { }")
            .findings[0]
            .detail
        )
        self.assertNotIn("Zq9x", detail)


def throwing(tags, clause="IOException", head="Reads."):
    """Write a class whose method has a Javadoc with throws tags.

    Args:
        tags: The block tags, as text.
        clause: The `throws` clause.
        head: The head of the declaration.

    Returns:
        The source of the class.
    """
    lines = "".join(f" * {tag}\n" for tag in tags)
    comment = f"/**\n * {head}\n *\n{lines} */\n"
    return cls(f"{comment}public void m() throws {clause} {{ }}")


class TheDoc007Rule(unittest.TestCase):
    def test_it_is_one_of_the_rules_of_its_module(self):
        self.assertIn(documentation.Doc007, documentation.RULES)

    def test_a_test_file_is_not_applicable(self):
        self.assertFalse(
            run(documentation.Doc007, throwing([]), kind="test").applicable
        )

    def test_a_missing_tag_fails_at_the_opening(self):
        self.assertEqual(found(documentation.Doc007, throwing([])), [(6, 1)])

    def test_a_tag_by_simple_name_passes(self):
        self.assertEqual(
            found(
                documentation.Doc007,
                throwing(["@throws IOException when it fails"]),
            ),
            [],
        )

    def test_an_exception_tag_passes(self):
        self.assertEqual(
            found(
                documentation.Doc007,
                throwing(["@exception IOException when it fails"]),
            ),
            [],
        )

    def test_a_qualified_tag_meets_a_simple_clause(self):
        self.assertEqual(
            found(
                documentation.Doc007,
                throwing(["@throws java.io.IOException x"]),
            ),
            [],
        )

    def test_two_different_qualified_names_do_not_meet(self):
        body = throwing(
            ["@throws com.other.IOException x"], clause="java.io.IOException"
        )
        self.assertEqual(found(documentation.Doc007, body), [(6, 1)])

    def test_one_tag_of_two_types_fails_once(self):
        body = throwing(
            ["@throws IOException x"],
            clause="IOException, InterruptedException",
        )
        self.assertEqual(found(documentation.Doc007, body), [(6, 1)])

    def test_a_tag_for_another_type_fails(self):
        self.assertEqual(
            found(documentation.Doc007, throwing(["@throws Exception x"])),
            [(6, 1)],
        )


class TheDoc007RuleSecond(unittest.TestCase):
    def test_inherit_doc_exempts(self):
        self.assertEqual(
            found(documentation.Doc007, throwing([], head="{@inheritDoc}")), []
        )

    def test_override_exempts(self):
        body = cls(
            "/** Reads. */\n@Override\npublic void m() throws IOException { }"
        )
        self.assertEqual(found(documentation.Doc007, body), [])

    def test_a_method_without_javadoc_is_not_judged(self):
        body = cls("public void m() throws IOException { }")
        self.assertEqual(found(documentation.Doc007, body), [])

    def test_a_method_without_a_throws_clause_is_not_applicable(self):
        self.assertFalse(
            run(
                documentation.Doc007, cls("/** M. */\npublic void m() { }")
            ).applicable
        )

    def test_a_file_with_no_throws_clause_anywhere_is_not_applicable(self):
        outcome = run(documentation.Doc007, "/** A. */\npublic class A { }")
        self.assertEqual((outcome.applicable, outcome.findings), (False, ()))

    def test_differing_qualified_names_are_one_finding_at_the_opening(self):
        body = throwing(
            ["@throws com.other.IOException x"], clause="java.io.IOException"
        )
        self.assertEqual(len(run(documentation.Doc007, body).findings), 1)

    def test_a_constructor_is_judged(self):
        body = cls("/** Makes. */\npublic A() throws IOException { }")
        self.assertEqual(found(documentation.Doc007, body), [(6, 1)])

    def test_a_private_method_is_not_judged(self):
        body = cls("/** Reads. */\nprivate void m() throws IOException { }")
        self.assertEqual(found(documentation.Doc007, body), [])
