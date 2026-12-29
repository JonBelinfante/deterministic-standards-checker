# python-kind: test
"""What a Javadoc comment holds, and which declaration it belongs to."""

import unittest

from javacheck import javadoc, nodes
from javacheck.syntax.grammar_declarations import DeclarationGrammar
from javacheck.syntax.lexer import lex
from javacheck.syntax.tokens import Comment
from javacheck.syntax.tree import (
    EnumConstant,
    FieldDecl,
    MethodDecl,
    PackageDecl,
    TypeDecl,
)


def comment(text):
    """Make a comment from its text.

    Args:
        text: The snippet to wrap.

    Returns:
        The comment.
    """
    return lex(text).comments[0]


def read(body):
    """Read the Javadoc comment made from a body.

    Args:
        body: The text between the comment markers.

    Returns:
        The parts of the comment.
    """
    return javadoc.read(comment(body))


def _attach(text):
    """Lex and parse a text and attach its Javadoc.

    Args:
        text: The snippet to wrap.

    Returns:
        The unit, the lexed text and the attachment.
    """
    lexed = lex(text)
    assert lexed.error is None, text
    unit = DeclarationGrammar(lexed.tokens).parse_compilation_unit(
        lexed.comments
    )
    return unit, lexed, javadoc.attach(unit, lexed.comments)


def declared(unit, kind):
    """List the nodes of a kind in a unit.

    Args:
        unit: The compilation unit.
        kind: The `java-kind` of the file.

    Returns:
        The nodes of that kind.
    """
    return [found for found in nodes.below(unit) if isinstance(found, kind)]


# comment text, expected first sentence
FIRST_SENTENCES = [
    ("/** Does it. More. */", "Does it."),
    ("/** Does it */", "Does it"),
    ("/**\n * Does it\n * over lines. Next.\n */", "Does it over lines."),
    ("/** Version 1.2 is fine. */", "Version 1.2 is fine."),
    ("/** Ends at tab.\tNext */", "Ends at tab."),
    ("/** Ends at line.\r\n * Next */", "Ends at line."),
    (
        "/** Ends at carriage return.\r * Next */",
        "Ends at carriage return.",
    ),
    ("/** {@inheritDoc} */", "{@inheritDoc}"),
    ("/** See {@link a.B}. Next. */", "See {@link a.B}."),
    ("/** A {@code x. y} z. Next. */", "A {@code x. y} z."),
    ("/** An {@unclosed. Next */", "An {@unclosed."),
    ("/** Stops at tag\n * @return it */", "Stops at tag"),
    ("/** @return it */", ""),
    ("/** */", ""),
    ("/***/", ""),
    ("/**\n *\n */", ""),
    ("/** ***Stars*** */", "Stars***"),
    ("/** Odd\u00e9 text. */", "Odd\u00e9 text."),
]


class FirstSentence(unittest.TestCase):
    def test_the_first_sentence(self):
        for text, expected in FIRST_SENTENCES:
            with self.subTest(text=text):
                self.assertEqual(read(text).first_sentence, expected)

    def test_the_main_description_is_everything_before_the_first_block_tag(
        self,
    ):
        doc = read("/** One. Two\n * three.\n * @param a x */")
        self.assertEqual(doc.description, "One. Two three.")


class BlockTags(unittest.TestCase):
    def test_each_tag_has_a_name_an_argument_and_a_description(self):
        doc = read(
            "/**\n * Text.\n"
            " * @param first the first\n"
            " *     value\n"
            " * @param <T> a type\n"
            " * @return the sum\n"
            " * @throws IOException when it fails\n"
            " * @exception Other if odd\n"
            " * @since 2\n"
            " */"
        )
        found = [(tag.name, tag.argument, tag.description) for tag in doc.tags]
        self.assertEqual(
            found,
            [
                ("param", "first", "the first value"),
                ("param", "<T>", "a type"),
                ("return", "", "the sum"),
                ("throws", "IOException", "when it fails"),
                ("exception", "Other", "if odd"),
                ("since", "", "2"),
            ],
        )

    def test_a_tag_with_no_description_has_an_empty_one(self):
        doc = read("/** Text.\n * @param a\n * @return\n * @throws E\n */")
        self.assertEqual([tag.description for tag in doc.tags], ["", "", ""])
        self.assertEqual([tag.argument for tag in doc.tags], ["a", "", "E"])

    def test_a_type_parameter_tag_is_marked(self):
        doc = read(
            "/** T.\n * @param <T> a\n * @param t b\n * @param <X "
            "extends Y> c */"
        )
        self.assertEqual(
            [tag.is_type_parameter for tag in doc.tags], [True, False, False]
        )

    def test_a_tag_must_start_a_line(self):
        doc = read("/** Mail a@b.c and @param here. */")
        self.assertEqual(doc.tags, ())

    def test_an_at_sign_with_no_letter_after_it_is_text(self):
        doc = read("/** Text.\n * @ alone\n * @1 digit\n */")
        self.assertEqual(doc.tags, ())

    def test_an_at_sign_inside_an_inline_tag_is_text(self):
        doc = read("/** A {@code\n * @param x\n * } b.\n * @return r */")
        self.assertEqual([tag.name for tag in doc.tags], ["return"])

    def test_tags_in_order_with_leading_stars_and_blanks_removed(self):
        doc = read("/**\n\t*\t@return  spaced   out\n\t**@since 1\n */")
        self.assertEqual(
            [(tag.name, tag.description) for tag in doc.tags],
            [("return", "spaced out"), ("since", "1")],
        )

    def test_an_unterminated_comment_text_is_read_as_far_as_it_goes(self):
        doc = javadoc.read(Comment("javadoc", "/** Cut. @x", 0, 11))
        self.assertEqual(doc.first_sentence, "Cut.")


class InlineTags(unittest.TestCase):
    def test_each_inline_tag_with_its_text(self):
        doc = read(
            "/** A {@code x} and {@link Foo#bar(int, Baz) label} and {@inherit"
            "Doc}.\n"
            " * @return the {@value #X} */"
        )
        found = [(tag.name, tag.text) for tag in doc.inline_tags]
        self.assertEqual(
            found,
            [
                ("code", "x"),
                ("link", "Foo#bar(int, Baz) label"),
                ("inheritDoc", ""),
                ("value", "#X"),
            ],
        )

    def test_braces_nest_inside_an_inline_tag(self):
        doc = read("/** {@code if (a) { b(); } } {@link C} */")
        self.assertEqual(
            [tag.text for tag in doc.inline_tags], ["if (a) { b(); }", "C"]
        )

    def test_a_tag_inside_code_is_not_a_tag(self):
        doc = read("/** {@code {@link Hidden}} */")
        self.assertEqual([tag.name for tag in doc.inline_tags], ["code"])
        self.assertEqual(doc.references, ())

    def test_a_brace_with_no_tag_or_no_end_is_text(self):
        for text in (
            "/** a { b } c */",
            "/** a {@link B */",
            "/** a {@ b} */",
        ):
            with self.subTest(text=text):
                self.assertEqual(read(text).inline_tags, ())

    def test_inheriting_the_documentation(self):
        self.assertTrue(read("/** {@inheritDoc} */").inherits)
        self.assertTrue(
            read("/** Text.\n * @return {@inheritDoc} */").inherits
        )
        self.assertFalse(read("/** Text {@code inheritDoc}. */").inherits)


class References(unittest.TestCase):
    def test_every_form_that_names_a_type(self):
        doc = read(
            "/** See {@link Alpha} and {@linkplain Beta#m(Gamma,int) text}.\n"
            " * @see Delta#field\n"
            " * @throws EpsilonException when\n"
            " * @exception Zeta if\n"
            " * @see #local\n"
            " */"
        )
        found = [
            (
                reference.tag,
                reference.target,
                reference.qualifier,
                reference.identifiers,
            )
            for reference in doc.references
        ]
        self.assertEqual(
            found,
            [
                ("link", "Alpha", "Alpha", ("Alpha",)),
                (
                    "linkplain",
                    "Beta#m(Gamma,int)",
                    "Beta",
                    ("Beta", "m", "Gamma", "int"),
                ),
                ("see", "Delta#field", "Delta", ("Delta", "field")),
                (
                    "throws",
                    "EpsilonException",
                    "EpsilonException",
                    ("EpsilonException",),
                ),
                ("exception", "Zeta", "Zeta", ("Zeta",)),
                ("see", "#local", "", ("local",)),
            ],
        )

    def test_a_target_with_parentheses_keeps_its_blanks(self):
        doc = read("/** {@link Beta#m(Gamma, int) text} */")
        (found,) = doc.references
        self.assertEqual(found.target, "Beta#m(Gamma, int)")
        self.assertEqual(found.identifiers, ("Beta", "m", "Gamma", "int"))

    def test_a_qualified_name_is_one_target(self):
        doc = read("/** {@link java.util.List<String> x} */")
        (found,) = doc.references
        self.assertEqual(found.identifiers, ("java", "util", "List", "String"))

    def test_a_see_that_is_text_or_html_names_nothing(self):
        doc = read(
            '/** x.\n * @see "A Book"\n * @see <a '
            'href="u">Name</a>\n * @see\n */'
        )
        self.assertEqual(doc.references, ())

    def test_other_tags_name_nothing(self):
        doc = read(
            "/** {@code Foo} {@value Bar} {@link} x.\n * @param "
            "Foo x\n * @return Foo */"
        )
        self.assertEqual(doc.references, ())

    def test_references_are_in_the_order_written(self):
        doc = read("/** {@link A}\n * @throws B x {@link C}\n */")
        self.assertEqual(
            [reference.target for reference in doc.references], ["A", "B", "C"]
        )

    def test_identifier_characters(self):
        doc = read("/** {@link $a_1.\u00e9x#3y} */")
        (found,) = doc.references
        self.assertEqual(found.identifiers, ("$a_1", "\u00e9x"))


class Attaching(unittest.TestCase):
    def test_a_comment_before_each_kind_of_declaration(self):
        unit, _, found = _attach(
            "/** P. */ package a;\n"
            "/** C. */ public class A {\n"
            "  /** F. */ int f;\n"
            "  /** M. */ void m() {}\n"
            "  /** K. */ A() {}\n"
            "  /** I. */ interface I {}\n"
            "}\n"
            "/** E. */ enum E { /** X. */ ONE }\n"
        )
        names = []
        for kind in (
            PackageDecl,
            TypeDecl,
            FieldDecl,
            MethodDecl,
            EnumConstant,
        ):
            names += [
                found.comment_of(item).text for item in declared(unit, kind)
            ]
        self.assertEqual(
            sorted(names),
            [
                "/** C. */",
                "/** E. */",
                "/** F. */",
                "/** I. */",
                "/** M. */",
                "/** P. */",
                "/** X. */",
            ],
        )
        self.assertEqual(found.dangling, ())

    def test_a_constructor_and_a_compact_constructor(self):
        unit, _, found = _attach(
            "class A {\n  /** K. */ A() {}\n}\nrecord R(int a) { "
            "/** C. */ R {} }\n"
        )
        texts = [
            found.comment_of(item).text
            for item in nodes.below(unit)
            if found.comment_of(item) is not None
        ]
        self.assertEqual(texts, ["/** K. */", "/** C. */"])

    def test_a_comment_before_an_annotation_belongs_to_the_declaration(self):
        unit, _, found = _attach(
            "class A {\n  /** M. */ @Deprecated @Other public void m() {}\n}"
        )
        (method,) = declared(unit, MethodDecl)
        self.assertEqual(found.comment_of(method).text, "/** M. */")
        self.assertEqual(found.dangling, ())

    def test_comment_between_annotation_and_modifiers_belongs_to_declaration(
        self,
    ):
        unit, _, found = _attach(
            "class A {\n  @Deprecated /** M. */ public void m() {}\n}"
        )
        (method,) = declared(unit, MethodDecl)
        self.assertEqual(found.comment_of(method).text, "/** M. */")
        self.assertEqual(found.dangling, ())

    def test_two_comments_around_annotation_nearer_belongs_and_other_dangles(
        self,
    ):
        unit, _, found = _attach(
            "class A {\n  /** A. */ @Deprecated /** B. */ public "
            "void m() {}\n}"
        )
        (method,) = declared(unit, MethodDecl)
        self.assertEqual(found.comment_of(method).text, "/** B. */")
        self.assertEqual(
            [comment.text for comment in found.dangling], ["/** A. */"]
        )

    def test_a_comment_before_nothing_is_dangling(self):
        for text in (
            "class A {}\n/** End. */",
            "class A {\n  /** End. */\n}",
            "class A {\n  void m() {\n    /** Inside. */\n    int "
            "x = 1;\n  }\n}",
            "/** Import. */ import a.B;\nclass A {}",
            "class A {\n  /** Init. */ static { }\n}",
            "class A {\n  void m(/** P. */ int a) {}\n}",
        ):
            with self.subTest(text=text):
                found = _attach(text)[2]
                self.assertEqual(len(found.dangling), 1)

    def test_a_comment_before_a_local_class_is_attached(self):
        unit, _, found = _attach(
            "class A {\n  void m() {\n    /** L. */ class B {}\n  }\n}"
        )
        local = declared(unit, TypeDecl)[1]
        self.assertEqual(found.comment_of(local).text, "/** L. */")

    def test_a_comment_only_file_has_nothing(self):
        found = _attach("/** Alone. */")[2]
        self.assertEqual(
            [comment.text for comment in found.dangling], ["/** Alone. */"]
        )

    def test_ordinary_comments_between_do_not_break_the_attachment(self):
        unit, _, found = _attach("/** D. */ // line\n/* block */ class A {}")
        (decl,) = unit.types
        self.assertEqual(found.comment_of(decl).text, "/** D. */")

    def test_the_last_of_two_comments_attaches_and_the_first_is_dangling(self):
        unit, _, found = _attach("/** One. */\n/** Two. */\nclass A {}")
        (decl,) = unit.types
        self.assertEqual(found.comment_of(decl).text, "/** Two. */")
        self.assertEqual(
            [comment.text for comment in found.dangling], ["/** One. */"]
        )

    def test_dangling_comments_are_in_the_order_of_the_file(self):
        found = _attach(
            "class A {\n  /** One. */\n  void m() { /** Two. */ "
            "}\n}\n/** Three. */"
        )[2]
        self.assertEqual(
            [comment.text for comment in found.dangling],
            ["/** Two. */", "/** Three. */"],
        )

    def test_a_declaration_with_no_comment_has_none(self):
        unit, _, found = _attach("class A {}")
        self.assertIsNone(found.comment_of(unit.types[0]))
        self.assertEqual(found.dangling, ())


class OrdinaryComments(unittest.TestCase):
    def test_three_slashes_are_an_ordinary_comment(self):
        unit, _, found = _attach("/// Not Javadoc.\nclass A {}\n")
        self.assertIsNone(found.comment_of(unit.types[0]))
        self.assertEqual(found.dangling, ())

    def test_three_slashes_beside_a_real_javadoc_leave_it_attached(self):
        unit, _, found = _attach("/** Real. */\n/// Not.\nclass A {}\n")
        self.assertEqual(found.comment_of(unit.types[0]).text, "/** Real. */")

    def test_a_block_comment_and_the_empty_block_are_ordinary(self):
        for text in (
            "/* x */ class A {}",
            "/**/ class A {}",
            "/*** */ class A {}",
        ):
            with self.subTest(text=text):
                unit, _, found = _attach(text)
                expected = "javadoc" if text.startswith("/*** ") else None
                if expected:
                    self.assertIsNotNone(found.comment_of(unit.types[0]))
                else:
                    self.assertIsNone(found.comment_of(unit.types[0]))
                    self.assertEqual(found.dangling, ())

    def test_reading_a_line_comment_is_refused(self):
        with self.assertRaises(ValueError):
            javadoc.read(comment("// x"))
