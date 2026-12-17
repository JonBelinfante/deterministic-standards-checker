# python-kind: test
"""Links and images, inline and by reference (Markdown decision 009).

The rows are read as in `test_syntax_inlines`.
"""

from markdowncheck.syntax import containers, inlines
from tests.test_syntax_inlines import Table


class InlineLinks(Table):
    """Links with their destination written after them."""

    def test_a_link(self):
        self._assert_table(
            ("a [b](c) d", "t 1:1 {a }, link 1:3 (t 1:4 {b}), t 1:9 { d}")
        )

    def test_the_destination_and_the_title_are_no_text(self):
        for text in (
            "[a]()",
            "[a](  )",
            "[a](<>)",
            "[a](<b c>)",
            "[a](<http://x>)",
            "[a](http://x)",
            "[a](b(c)d)",
            "[a](b((c))d)",
            r"[a](b\)c)",
            r"[a](<b\>c>)",
            '[a](b "http://x")',
            "[a](b 'c')",
            "[a](b (c))",
            '[a](b "c\\"d" )',
            '[a](<> "c")',
            "[a](`b`)",
        ):
            self._assert_table((text, "link 1:1 (t 1:2 {a})"))

    def test_the_parts_may_stand_on_several_lines(self):
        self._assert_table(
            ('[a](\nb\n"c\nd"\n) e', "link 1:1 (t 1:2 {a}), t 5:2 { e}")
        )

    def test_empty_link_text(self):
        self._assert_table(("[](b)", "link 1:1 ()"))

    def test_what_is_no_destination(self):
        self._assert_text(
            "[a](b c)",
            "[a](b(c)",
            "[a](<b)c)",
            "[a](<b+>c)",
            '[a](<b+>"c")',
            '[a](b "c)',
            '[a](b "c" d)',
            "[a](b (c(d)))",
            "[a](b",
            "[a] (b)",
        )

    def test_a_destination_cannot_hold_a_line_ending(self):
        self._assert_table(("[a](<b\nc)", "t 1:1 {[a](<b}, t 2:1 {c)}"))

    def test_brackets_that_balance_inside_the_text(self):
        self._assert_table(("[a [b] c](d)", "link 1:1 (t 1:2 {a [b] c})"))

    def test_the_text_holds_other_inlines(self):
        self._assert_table(
            (
                "[a `b` <i>c](d)",
                "link 1:1 (t 1:2 {a }, code 1:4 {`b`}, t 1:7 { }, "
                "html 1:8 {<i>}, t 1:11 {c})",
            )
        )

    def test_the_text_may_cross_lines(self):
        self._assert_table(("[a\nb](c)", "link 1:1 (t 1:2 {a}, t 2:1 {b})"))

    def test_a_closing_bracket_alone_is_text(self):
        self._assert_text("a](b)", "]")

    def test_an_opening_bracket_alone_is_text(self):
        self._assert_text("[a", "![a", "[a [b")

    def test_a_link_in_an_atx_heading(self):
        self._assert_table(
            ("## a [b](c) ##", "t 1:4 {a }, link 1:6 (t 1:7 {b})")
        )

    def test_a_link_in_a_setext_heading(self):
        self._assert_table(
            ("a [b\nc](d)\n===", "t 1:1 {a }, link 1:3 (t 1:4 {b}, t 2:1 {c})")
        )


class Destinations(Table):
    """What a destination without angle brackets may hold."""

    def test_parentheses_nest_32_deep_in_a_destination(self):
        text = f"[a]({'(' * 32}b{')' * 32})"
        self._assert_table((text, "link 1:1 (t 1:2 {a})"))

    def test_parentheses_that_nest_33_deep_make_no_destination(self):
        self._assert_text(f"[a]({'(' * 33}b{')' * 33})")

    def test_the_same_limit_holds_for_a_definition(self):
        for depth, expected in ((32, {"a"}), (33, set())):
            text = f"[a]: {'(' * depth}b{')' * depth}"
            document = containers.parse(text)
            self.assertEqual(inlines.labels_of(document), expected)

    def test_a_null_character_is_no_control_in_a_destination(self):
        self._assert_table(("[a](b\x00c)", "link 1:1 (t 1:2 {a})"))
        document = containers.parse("[a]: /u\x00")
        self.assertEqual(inlines.labels_of(document), {"a"})


class Images(Table):
    """Images with their source written after them."""

    def test_an_image(self):
        self._assert_table(
            ("a ![b](c) d", "t 1:1 {a }, img 1:3 {b} (t 1:5 {b}), t 1:10 { d}")
        )

    def test_empty_alternative_text(self):
        self._assert_table(("![](c)", "img 1:1 {} ()"))

    def test_alternative_text_of_spaces(self):
        self._assert_table(("![  ](c)", "img 1:1 {  } (t 1:3 {  })"))

    def test_the_alternative_text_is_as_written(self):
        self._assert_table(
            (
                "![a `b` \\* &amp;\nc](d)",
                "img 1:1 {a `b` \\* &amp;\nc} (t 1:3 {a }, code 1:5 {`b`}, "
                "t 1:8 { \\* &amp;}, t 2:1 {c})",
            )
        )

    def test_html_inside_a_description_is_found(self):
        self._assert_table(("![<b>](c)", "img 1:1 {<b>} (html 1:3 {<b>})"))

    def test_an_image_inside_an_image(self):
        self._assert_table(
            ("![![a](b)](c)", "img 1:1 {![a](b)} (img 1:3 {a} (t 1:5 {a}))")
        )

    def test_an_image_inside_a_link(self):
        self._assert_table(
            ("[![a](b)](c)", "link 1:1 (img 1:2 {a} (t 1:4 {a}))")
        )

    def test_a_link_inside_an_image(self):
        self._assert_table(
            ("![[a](b)](c)", "img 1:1 {[a](b)} (link 1:3 (t 1:4 {a}))")
        )


class LinksInLinks(Table):
    """A link holds no other link, at any depth."""

    def test_the_inner_link_wins(self):
        self._assert_table(
            (
                "[a [b](c) d](e)",
                "t 1:1 {[a }, link 1:4 (t 1:5 {b}), t 1:10 { d](e)}",
            )
        )

    def test_every_earlier_bracket_is_out_of_use(self):
        self._assert_table(
            (
                "[x [a [b](c)](d)](e)",
                "t 1:1 {[x [a }, link 1:7 (t 1:8 {b}), t 1:13 {](d)](e)}",
            )
        )

    def test_a_bracket_after_the_link_is_in_use(self):
        self._assert_table(
            (
                "[a [b](c) [d](e)",
                "t 1:1 {[a }, link 1:4 (t 1:5 {b}), t 1:10 { }, "
                "link 1:11 (t 1:12 {d})",
            )
        )

    def test_a_new_bracket_at_the_height_of_an_old_one_is_in_use(self):
        self._assert_table(
            (
                "[[a](b)] [[c](d)",
                "t 1:1 {[}, link 1:2 (t 1:3 {a}), t 1:8 {] [}, "
                "link 1:11 (t 1:12 {c})",
            )
        )

    def test_an_image_stays_in_use(self):
        self._assert_table(
            (
                "![a [b](c)](d)",
                "img 1:1 {a [b](c)} (t 1:3 {a }, link 1:5 (t 1:6 {b}))",
            )
        )

    def test_a_link_in_an_image_puts_a_bracket_outside_out_of_use(self):
        self._assert_table(
            (
                "[x ![[a](b)](c)](d)",
                "t 1:1 {[x }, img 1:4 {[a](b)} (link 1:6 (t 1:7 {a})), "
                "t 1:16 {](d)}",
            )
        )

    def test_an_image_puts_nothing_out_of_use(self):
        self._assert_table(
            (
                "[x ![a](b) y](c)",
                "link 1:1 (t 1:2 {x }, img 1:4 {a} (t 1:6 {a}), t 1:11 { y})",
            )
        )


DEFINED = "\n\n[foo]: /url"


class References(Table):
    """Links and images by reference, full, collapsed and shortcut."""

    def test_a_full_reference(self):
        self._assert_table(
            ("[a][foo] b" + DEFINED, "link ref 1:1 (t 1:2 {a}), t 1:9 { b}")
        )

    def test_a_collapsed_reference(self):
        self._assert_table(
            ("[foo][] b" + DEFINED, "link ref 1:1 (t 1:2 {foo}), t 1:8 { b}")
        )

    def test_a_shortcut_reference(self):
        self._assert_table(
            ("[foo] b" + DEFINED, "link ref 1:1 (t 1:2 {foo}), t 1:6 { b}")
        )

    def test_images_by_reference(self):
        self._assert_table(
            ("![a][foo]" + DEFINED, "img ref 1:1 {a} (t 1:3 {a})"),
            ("![foo][]" + DEFINED, "img ref 1:1 {foo} (t 1:3 {foo})"),
            ("![foo]" + DEFINED, "img ref 1:1 {foo} (t 1:3 {foo})"),
            ("![][foo]" + DEFINED, "img ref 1:1 {} ()"),
        )

    def test_a_label_that_is_not_defined_stays_text(self):
        self._assert_text("[x][undefined]", "[x][]", "[x]", "![x][y]")

    def test_a_label_that_is_not_defined_stops_the_shortcut(self):
        self._assert_table(
            ("[foo][bar] c" + DEFINED, "t 1:1 {[foo][bar] c}")
        )

    def test_the_label_that_was_not_defined_can_open_a_link(self):
        self._assert_table(
            ("[a][b][foo]" + DEFINED, "t 1:1 {[a]}, link ref 1:4 (t 1:5 {b})")
        )

    def test_brackets_that_hold_no_label_leave_the_shortcut(self):
        self._assert_table(
            ("[foo][ ]" + DEFINED, "link ref 1:1 (t 1:2 {foo}), t 1:6 {[ ]}"),
            ("[foo][b" + DEFINED, "link ref 1:1 (t 1:2 {foo}), t 1:6 {[b}"),
        )

    def test_an_inline_destination_comes_first(self):
        self._assert_table(("[foo](c)" + DEFINED, "link 1:1 (t 1:2 {foo})"))

    def test_a_destination_that_is_not_valid_leaves_the_shortcut(self):
        self._assert_table(
            (
                "[foo](bad dest)" + DEFINED,
                "link ref 1:1 (t 1:2 {foo}), t 1:6 {(bad dest)}",
            )
        )

    def test_text_that_holds_brackets_is_no_label(self):
        self._assert_table(
            (
                "[[foo]][]" + DEFINED,
                "t 1:1 {[}, link ref 1:2 (t 1:3 {foo}), t 1:7 {][]}",
            )
        )

    def test_text_that_holds_brackets_can_take_a_full_label(self):
        self._assert_table(
            (
                "![a [b] c][foo]" + DEFINED,
                "img ref 1:1 {a [b] c} (t 1:3 {a [b] c})",
            )
        )

    def test_a_reference_link_puts_earlier_brackets_out_of_use(self):
        self._assert_table(
            (
                "[a [foo] b](c)" + DEFINED,
                "t 1:1 {[a }, link ref 1:4 (t 1:5 {foo}), t 1:9 { b](c)}",
            )
        )


class Definitions(Table):
    """Where the definition of a label may stand."""

    def test_before_the_link(self):
        self._assert_table(
            ("[foo]: /url\n\n[foo]", "link ref 3:1 (t 3:2 {foo})")
        )

    def test_in_a_block_quote(self):
        self._assert_table(
            ("[foo]\n\n> [foo]: /url", "link ref 1:1 (t 1:2 {foo})")
        )

    def test_in_a_list_item(self):
        self._assert_table(
            ("[foo]\n\n- [foo]: /url", "link ref 1:1 (t 1:2 {foo})")
        )

    def test_in_a_code_block_it_is_none(self):
        self._assert_table(
            ("[foo]\n\n```\n[foo]: /url\n```", "t 1:1 {[foo]}")
        )

    def test_for_a_link_in_a_heading(self):
        self._assert_table(
            ("# [foo]" + DEFINED, "link ref 1:3 (t 1:4 {foo})")
        )

    def test_the_labels_of_a_document(self):
        document = containers.parse("[A  b]: /x\n[a B]: /y\n\n> - [c]: /z")
        self.assertEqual(inlines.labels_of(document), {"a b", "c"})
