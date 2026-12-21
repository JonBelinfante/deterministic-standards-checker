# python-kind: test
"""Front matter is read as blank lines (Markdown decision 015)."""

import unittest

from markdowncheck.syntax import front_matter, parse, tree

FRONT = "---\ntitle: A\n---\n"


class TheMask(unittest.TestCase):
    def test_the_lines_of_front_matter_become_empty_lines(self):
        self.assertEqual(front_matter.mask(FRONT + "# A\n"), "\n\n\n# A\n")

    def test_every_later_line_keeps_its_number(self):
        text = FRONT + "\n# A\n\nText.\n"
        masked = front_matter.mask(text)
        self.assertEqual(masked.split("\n")[4:], text.split("\n")[4:])
        self.assertEqual(masked.count("\n"), text.count("\n"))

    def test_front_matter_may_hold_a_blank_line_after_its_first(self):
        text = "---\na: 1\n\nb: 2\n---\n# A\n"
        self.assertEqual(front_matter.mask(text), "\n\n\n\n\n# A\n")

    def test_a_file_that_does_not_open_with_a_fence_is_unchanged(self):
        for text in ("# A\n" + FRONT, " ---\na\n---\n", "----\na\n---\n"):
            with self.subTest(text=text):
                self.assertEqual(front_matter.mask(text), text)

    def test_an_opening_with_no_closing_is_unchanged(self):
        text = "---\ntitle: A\n"
        self.assertEqual(front_matter.mask(text), text)

    def test_a_blank_second_line_is_no_front_matter(self):
        text = "---\n\ntitle: A\n---\n"
        self.assertEqual(front_matter.mask(text), text)

    def test_two_fences_in_a_row_are_no_front_matter(self):
        self.assertEqual(front_matter.mask("---\n---\nA\n"), "---\n---\nA\n")

    def test_a_closing_fence_with_a_space_after_it_does_not_close(self):
        text = "---\ntitle: A\n--- \n"
        self.assertEqual(front_matter.mask(text), text)

    def test_a_file_of_two_lines_is_unchanged(self):
        self.assertEqual(front_matter.mask("---\nA"), "---\nA")

    def test_only_the_first_closing_fence_ends_it(self):
        masked = front_matter.mask("---\na: 1\n---\nText.\n---\n")
        self.assertEqual(masked, "\n\n\nText.\n---\n")


class TheParse(unittest.TestCase):
    def kinds(self, text: str) -> list[tuple[str, int]]:
        document = parse.parse(text.encode("utf-8")).document
        return [(type(node).__name__, node.line) for node in document.children]

    def test_front_matter_gives_no_block(self):
        self.assertEqual(self.kinds(FRONT + "# A\n"), [("Heading", 4)])

    def test_the_text_of_the_file_is_not_changed(self):
        parsed = parse.parse((FRONT + "# A\n").encode("utf-8"))
        self.assertEqual(parsed.decoded.text, FRONT + "# A\n")

    def test_an_opening_with_no_closing_is_a_break_and_a_paragraph(self):
        kinds = self.kinds("---\ntitle: A\n")
        self.assertEqual(kinds, [("ThematicBreak", 1), ("Paragraph", 2)])

    def test_a_setext_heading_is_still_one_after_front_matter(self):
        document = parse.parse((FRONT + "A\n=\n").encode("utf-8")).document
        heading = document.children[0]
        self.assertEqual((heading.form, heading.line), (tree.SETEXT, 4))


class TheLength(unittest.TestCase):
    def test_front_matter_is_counted_to_its_closing_line(self):
        self.assertEqual(front_matter.length("---\na: 1\n---\n# A\n"), 3)

    def test_a_file_with_none_has_a_length_of_zero(self):
        self.assertEqual(front_matter.length("# A\n"), 0)
        self.assertEqual(front_matter.length("---\nA"), 0)
