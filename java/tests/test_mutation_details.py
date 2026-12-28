# python-kind: test
"""The detail text of findings, which no golden sample holds.

A golden sample keeps only the line and column of each finding, so a
change to the words of a detail is not seen by a sample. These tests
hold the words that the mutation run of task A-5 found unguarded.
"""

import unittest

from javacheck.rules import documentation, flow_extra, imports
from javacheck.sources import Source
from javacheck.syntax import parse


def judged(rule, text, kind="library"):
    """Give the line, column and detail of each finding of a rule.

    Args:
        rule: The rule class.
        text: The Java text after the kind line.
        kind: The kind line's value.

    Returns:
        A tuple of line, column and detail for each finding.
    """
    data = f"// java-kind: {kind}\n{text}".encode("utf-8")
    source = Source("A.java", data, parse.parse(data))
    return [
        (item.line, item.column, item.detail)
        for item in rule().check(source).findings
    ]


class TheDetailOfDoc001(unittest.TestCase):
    """JAV-DOC-001 names the kind of declaration that has no comment."""

    TEXT = (
        "package com.example;\n"
        "/** Holder. */\n"
        "public class A {\n"
        "  public int field;\n"
        "  public void run() { }\n"
        "}\n"
        "public interface B { }\n"
    )

    def test_a_field_a_method_and_a_type_are_each_named_by_kind(self):
        found = judged(documentation.Doc001, self.TEXT)
        self.assertEqual(
            [(line, detail) for line, _, detail in found],
            [
                (5, "A public or protected field has no Javadoc comment."),
                (6, "A public or protected method or constructor has no "
                    "Javadoc comment."),
                (8, "A public or protected type has no Javadoc comment."),
            ],
        )


class TheDetailOfFlow008(unittest.TestCase):
    """JAV-FLOW-008 says where the stray semicolon stands."""

    def test_a_semicolon_after_an_import_and_one_after_a_type_differ(self):
        text = "package a;\nimport b.C;;\nclass A { }\n;\n"
        found = judged(flow_extra.Flow008, text)
        self.assertEqual(
            [(line, detail) for line, _, detail in found],
            [
                (3, "this semicolon follows an import"),
                (5, "this semicolon follows a top-level type"),
            ],
        )


class TheDetailOfImp001(unittest.TestCase):
    """JAV-IMP-001 names a static wildcard import as one."""

    def test_a_static_and_a_plain_wildcard_have_their_own_words(self):
        text = (
            "package a;\n"
            "import static b.C.*;\n"
            "import d.*;\n"
            "class A { }\n"
        )
        found = judged(imports.Imp001, text, kind="application")
        self.assertEqual(
            [(line, detail) for line, _, detail in found],
            [(3, "A static wildcard import."), (4, "A wildcard import.")],
        )
