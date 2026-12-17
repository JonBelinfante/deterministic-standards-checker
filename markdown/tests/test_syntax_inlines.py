# python-kind: test
"""The inlines of paragraphs and headings (Markdown decision 001).

Each row of a table is the text of a file and the inlines that its
paragraphs and headings must give. An inline is its kind, the line and
column it starts at (C2, C4) and its text as written in braces: the
alternative text for an image. A reference link or image has `ref`
after its kind, and the children of a link or image follow it in round
brackets. ` | ` separates one paragraph or heading from the next.

This module holds text, escapes, code spans, autolinks, what binds
before what, how labels match and where each inline stands. Raw HTML,
limits and random text are in `test_syntax_inlines_html`, and links and
images in `test_syntax_inlines_links`.
"""

import unittest

from markdowncheck.syntax import containers, inlines, tree

_NAMES = {
    tree.Text: "t",
    tree.CodeSpan: "code",
    tree.Autolink: "auto",
    tree.HtmlInline: "html",
    tree.Link: "link",
    tree.Image: "img",
}


def walk(nodes):
    """Give nodes and everything inside them, in document order.

    Args:
        nodes: The nodes to start from, in order.

    Yields:
        Each node, before its children.
    """
    waiting = list(reversed(nodes))
    while waiting:
        node = waiting.pop()
        yield node
        waiting += reversed(node.children)


def blocks_of(text):
    """Read the inlines of every paragraph and heading of a text.

    Args:
        text: The text of a file.

    Returns:
        The children of each paragraph or heading, in document order.
    """
    document = containers.parse(text)
    defined = inlines.labels_of(document)
    return [
        inlines.parse(node.lines, defined)
        for node in walk([document])
        if isinstance(node, tree.Paragraph | tree.Heading)
    ]


def _one(node):
    name = _NAMES[type(node)]
    place = f"{node.line}:{node.column}"
    form = " ref" if getattr(node, "form", "") == tree.REFERENCE else ""
    if isinstance(node, tree.Link):
        return f"{name}{form} {place} ({_render(node.children)})"
    if isinstance(node, tree.Image):
        inside = _render(node.children)
        return f"{name}{form} {place} {{{node.alt}}} ({inside})"
    return f"{name} {place} {{{node.text}}}"


def _render(nodes):
    return ", ".join(map(_one, nodes))


def _read(text):
    return " | ".join(map(_render, blocks_of(text)))


class Table(unittest.TestCase):
    """A test case that compares texts with the inlines they give."""

    def _assert_table(self, *rows):
        for text, expected in rows:
            with self.subTest(text=text):
                self.assertEqual(_read(text), expected)

    def _assert_html(self, *texts):
        # After a word, so that no element starts an HTML block.
        for text in texts:
            with self.subTest(text=text):
                expected = f"t 1:1 {{a }}, html 1:3 {{{text}}}"
                self.assertEqual(_read(f"a {text}"), expected)

    def _assert_text(self, *texts):
        for text in texts:
            with self.subTest(text=text):
                self.assertEqual(_read(text), f"t 1:1 {{{text}}}")


class PlainText(Table):
    """Characters that no construct takes."""

    def test_a_paragraph_of_words_is_one_text(self):
        self._assert_text("one two", "see http://example.com now")

    def test_text_is_cut_at_each_line_ending(self):
        self._assert_table(
            ("one\ntwo\nthree", "t 1:1 {one}, t 2:1 {two}, t 3:1 {three}")
        )

    def test_spaces_before_a_line_ending_stay(self):
        self._assert_table(("one  \ntwo", "t 1:1 {one  }, t 2:1 {two}"))

    def test_emphasis_is_text(self):
        self._assert_text("a *b* and __c__", "**http://example.com**")

    def test_entities_are_text_as_written(self):
        self._assert_text("a &amp; &#91;b&#93;(c) &lt;d&gt;")

    def test_letters_outside_ascii_are_text(self):
        self._assert_text("café 世界 \U0001f600")

    def test_a_bang_alone_is_text(self):
        self._assert_text("wait! now", "!", "a !(b)")

    def test_a_lone_cr_is_an_ordinary_character(self):
        self._assert_text("one\rtwo")

    def test_a_heading_with_no_text_has_no_inlines(self):
        self.assertEqual(blocks_of("#"), [()])


class Escapes(Table):
    """A backslash before ASCII punctuation."""

    def test_the_backslash_stays_in_the_text(self):
        self._assert_text(r"a \* b \\ c \. d")

    def test_an_escaped_backtick_opens_nothing(self):
        self._assert_text(r"\`a`")

    def test_the_rest_of_the_run_after_an_escaped_backtick_does(self):
        self._assert_table((r"\``a`", r"t 1:1 {\`}, code 1:3 {`a`}"))

    def test_an_escaped_angle_bracket_opens_nothing(self):
        self._assert_text(r"\<b>", r"\<https://example.com>")

    def test_an_escaped_bracket_opens_nothing(self):
        self._assert_text(r"\[a](b)", r"[a\](b)")

    def test_an_escaped_bang_leaves_a_link(self):
        self._assert_table(
            (r"\![a](b)", r"t 1:1 {\!}, link 1:3 (t 1:4 {a})")
        )

    def test_an_escaped_backslash_escapes_nothing_more(self):
        self._assert_table(
            (r"\\`a`", r"t 1:1 {\\}, code 1:3 {`a`}"),
            (r"\\[a](b)", r"t 1:1 {\\}, link 1:3 (t 1:4 {a})"),
        )

    def test_a_backslash_before_anything_else_is_text(self):
        self._assert_text("a\\b c\\", "\\é")

    def test_a_backslash_at_a_line_ending_stays(self):
        self._assert_table(("one\\\ntwo", "t 1:1 {one\\}, t 2:1 {two}"))


class CodeSpans(Table):
    """A run of backticks and the run of its length that closes it."""

    def test_a_span(self):
        self._assert_table(
            ("a `b c` d", "t 1:1 {a }, code 1:3 {`b c`}, t 1:8 { d}")
        )

    def test_a_shorter_or_longer_run_inside_does_not_close_it(self):
        self._assert_table(
            ("``a ` b``", "code 1:1 {``a ` b``}"),
            ("`a `` b`", "code 1:1 {`a `` b`}"),
        )

    def test_a_run_that_nothing_closes_is_text(self):
        self._assert_text("a `b", "```a``", "``a`", "`")

    def test_a_run_that_nothing_closes_does_not_stop_a_later_span(self):
        self._assert_table(("``a `b`", "t 1:1 {``a }, code 1:5 {`b`}"))

    def test_a_backslash_does_not_escape_the_closing_run(self):
        self._assert_table((r"`a\`b`", r"code 1:1 {`a\`}, t 1:5 {b`}"))

    def test_a_span_over_two_lines(self):
        self._assert_table(
            ("a `b\nc` d", "t 1:1 {a }, code 1:3 {`b\nc`}, t 2:3 { d}")
        )

    def test_nothing_inside_a_span_is_read(self):
        self._assert_table(
            ("`<b> [a](c) <x:y>`", "code 1:1 {`<b> [a](c) <x:y>`}")
        )

    def test_two_spans(self):
        self._assert_table(
            ("`a``b` `c`", "code 1:1 {`a``b`}, t 1:7 { }, code 1:8 {`c`}")
        )


class Autolinks(Table):
    """An absolute URI or an email address in angle brackets."""

    def test_a_uri(self):
        self._assert_table(
            (
                "see <https://example.com/a?b=c> now",
                "t 1:1 {see }, auto 1:5 {<https://example.com/a?b=c>}, "
                "t 1:32 { now}",
            )
        )

    def test_any_scheme_and_any_case(self):
        texts = ("<HTTP://X>", "<irc:x>", "<a+b.c-d:>", "<made-up:\u00e9>")
        for text in texts:
            self._assert_table((text, f"auto 1:1 {{{text}}}"))

    def test_a_scheme_of_2_and_of_32_characters(self):
        for scheme in ("ab", "a" * 32):
            text = f"<{scheme}:x>"
            self._assert_table((text, f"auto 1:1 {{{text}}}"))

    def test_a_scheme_of_1_or_of_33_characters_is_none(self):
        self._assert_text("<a:x>", f"<{'a' * 33}:x>")

    def test_a_scheme_starts_with_a_letter(self):
        self._assert_text("<1ab:x>")

    def test_no_space_control_or_angle_bracket_inside(self):
        self._assert_text("<ab:x y>", "<ab:x\x01y>", "<ab:x\x7fy>", "<ab:x")
        self._assert_table(("<ab:x<cd:y>", "t 1:1 {<ab:x}, auto 1:6 {<cd:y>}"))

    def test_a_null_character_is_no_control(self):
        text = "<ab:x\x00y>"
        self._assert_table((text, f"auto 1:1 {{{text}}}"))

    def test_an_email_address(self):
        for text in ("<me@example.com>", "<a.b+c!#$%&'*/=?^_`{|}~-@x>"):
            self._assert_table((text, f"auto 1:1 {{{text}}}"))

    def test_a_part_of_a_domain_holds_63_characters(self):
        text = f"<me@{'a' * 63}.com>"
        self._assert_table((text, f"auto 1:1 {{{text}}}"))
        self._assert_text(f"<me@{'a' * 64}.com>")

    def test_a_domain_that_is_not_valid(self):
        self._assert_text(
            "<me@-a.com>", "<me@a-.com>", "<me@a..com>", "<me@a.>", "<me@>"
        )

    def test_an_email_address_cannot_hold_a_backslash(self):
        self._assert_text(r"<me\+you@example.com>")


class Precedence(Table):
    """Code spans, autolinks and raw HTML bind before brackets."""

    def test_a_code_span_takes_the_closing_bracket(self):
        self._assert_table(("[a`](b)`", "t 1:1 {[a}, code 1:3 {`](b)`}"))

    def test_an_autolink_takes_the_closing_bracket(self):
        self._assert_table(
            ("[a<http://x/](b)>", "t 1:1 {[a}, auto 1:3 {<http://x/](b)>}")
        )

    def test_a_tag_takes_the_closing_bracket(self):
        self._assert_table(
            ('[a <i t="](b)">', 't 1:1 {[a }, html 1:4 {<i t="](b)">}')
        )

    def test_a_comment_takes_the_closing_bracket(self):
        self._assert_table(
            ("[a <!-- ](b) -->", "t 1:1 {[a }, html 1:4 {<!-- ](b) -->}")
        )

    def test_a_later_bracket_still_closes_the_link(self):
        self._assert_table(
            (
                "[a `]` b](c)",
                "link 1:1 (t 1:2 {a }, code 1:4 {`]`}, t 1:7 { b})",
            )
        )

    def test_a_code_span_takes_the_opening_bracket(self):
        self._assert_table(("`[a`](b)", "code 1:1 {`[a`}, t 1:5 {](b)}"))

    def test_what_starts_first_wins(self):
        self._assert_table(
            ('<i t="`">`x', 'html 1:1 {<i t="`">}, t 1:10 {`x}'),
            ("`<i t=\"`\">", 'code 1:1 {`<i t="`}, t 1:9 {">}'),
            ("<http://x/`>`", "auto 1:1 {<http://x/`>}, t 1:13 {`}"),
            ("a<!-- ` -->`", "t 1:1 {a}, html 1:2 {<!-- ` -->}, t 1:12 {`}"),
        )

    def test_a_destination_is_read_as_written(self):
        self._assert_table(
            ("[a](b<!--)-->", "link 1:1 (t 1:2 {a}), t 1:11 {-->}")
        )


class LabelMatching(unittest.TestCase):
    """How a label matches a definition (Markdown decision 009)."""

    def _is_link(self, defined, used):
        nodes = blocks_of(f"[t][{used}]\n\n[{defined}]: /url")[0]
        return isinstance(nodes[0], tree.Link)

    def _assert_match(self, *pairs):
        for defined, used in pairs:
            with self.subTest(defined=defined, used=used):
                self.assertTrue(self._is_link(defined, used))

    def _assert_no_match(self, *pairs):
        for defined, used in pairs:
            with self.subTest(defined=defined, used=used):
                self.assertFalse(self._is_link(defined, used))

    def test_the_letters_a_to_z_in_either_case(self):
        self._assert_match(("foo bar", "Foo BAR"), ("AZ", "az"))

    def test_a_run_of_spaces_and_tabs_is_one_space(self):
        self._assert_match(("foo bar", "Foo  BAR"), ("foo\t bar", "foo bar"))

    def test_a_line_ending_is_white_space(self):
        self._assert_match(("foo bar", "foo\nbar"), ("foo\nbar", "foo bar"))

    def test_white_space_at_the_ends_does_not_count(self):
        self._assert_match(("foo", "  foo "), (" foo ", "foo"))

    def test_white_space_inside_a_word_does(self):
        self._assert_no_match(("foobar", "foo bar"))

    def test_letters_outside_ascii_are_compared_as_written(self):
        self._assert_match(("Été", "ÉTé"))
        self._assert_no_match(
            ("É", "é"),
            ("ẞ", "SS"),
            ("Σ", "σ"),
            ("K", "k"),
            ("é", "é"),
        )

    def test_no_other_character_is_white_space(self):
        self._assert_no_match(("a b", "a b"), ("a b", "a\x0cb"))

    def test_an_escape_is_compared_as_written(self):
        self._assert_match((r"a\!", r"a\!"))
        self._assert_no_match(("a!", r"a\!"))

    def test_a_label_of_999_characters(self):
        self._assert_match(("a" * 999, "a" * 999))

    def test_a_label_of_1000_characters_is_none(self):
        self._assert_no_match(("a" * 999, "a" * 999 + " "))

    def test_text_of_1000_characters_is_no_shortcut(self):
        for length, kind in ((999, tree.Link), (1000, tree.Text)):
            text = "a" + " " * (length - 2) + "b"
            nodes = blocks_of(f"[{text}]\n\n[a b]: /url")[0]
            self.assertIs(type(nodes[0]), kind)


class Positions(Table):
    """The position of an inline finding, as C2 and C4 define it."""

    def test_html_is_at_its_angle_bracket(self):
        self._assert_table(("abc <b>", "t 1:1 {abc }, html 1:5 {<b>}"))

    def test_an_image_is_at_its_bang(self):
        self._assert_table(("abc ![](d)", "t 1:1 {abc }, img 1:5 {} ()"))

    def test_a_link_is_at_its_bracket(self):
        self._assert_table(("abc [](d)", "t 1:1 {abc }, link 1:5 ()"))

    def test_a_code_span_is_at_its_first_backtick(self):
        self._assert_table(("abc ``d``", "t 1:1 {abc }, code 1:5 {``d``}"))

    def test_an_autolink_is_at_its_angle_bracket(self):
        self._assert_table(("abc <de:f>", "t 1:1 {abc }, auto 1:5 {<de:f>}"))

    def test_on_a_later_line(self):
        self._assert_table(
            ("one\ntwo\nab <i>", "t 1:1 {one}, t 2:1 {two}, t 3:1 {ab }, "
             "html 3:4 {<i>}"),
        )

    def test_after_the_indentation_of_a_line(self):
        self._assert_table(
            ("one\n     <i>", "t 1:1 {one}, html 2:6 {<i>}"),
            ("  <i>x</i>", "html 1:3 {<i>}, t 1:6 {x}, html 1:7 {</i>}"),
        )

    def test_in_a_block_quote(self):
        self._assert_table(("> a ![](b)", "t 1:3 {a }, img 1:5 {} ()"))

    def test_on_a_lazy_line(self):
        self._assert_table(("> one\ntwo <i>", "t 1:3 {one}, t 2:1 {two }, "
                            "html 2:5 {<i>}"))

    def test_in_a_list_item_inside_a_quote(self):
        self._assert_table(
            (
                "> - one\n>   two `x` <i>",
                "t 1:5 {one}, t 2:5 {two }, code 2:9 {`x`}, t 2:12 { }, "
                "html 2:13 {<i>}",
            )
        )

    def test_a_tab_is_one_column(self):
        self._assert_table(("a\t<i>", "t 1:1 {a\t}, html 1:3 {<i>}"))

    def test_a_character_outside_ascii_is_one_column(self):
        self._assert_table(
            ("\U0001f600 <i>", "t 1:1 {\U0001f600 }, html 1:3 {<i>}")
        )

    def test_in_a_heading(self):
        self._assert_table(("###   a <i>", "t 1:7 {a }, html 1:9 {<i>}"))

    def test_what_follows_an_inline_of_two_lines(self):
        self._assert_table(
            ("> a <!--\n> b --> c <i>", "t 1:3 {a }, html 1:5 {<!--\nb -->}, "
             "t 2:8 { c }, html 2:11 {<i>}"),
        )
