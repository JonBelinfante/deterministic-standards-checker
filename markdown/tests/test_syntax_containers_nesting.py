# python-kind: test
"""Containers inside containers, and lazy lines.

The rows are read as in `test_syntax_containers`.
"""

from tests.test_syntax_containers import Table



class Nesting(Table):
    """Containers inside containers."""

    def test_on_one_line(self):
        self._assert_table(
            (
                "> - > # a",
                "quote 1:1 ( - 1:3 ( li 1:3 ( quote 1:5 ( atx1 1:7 [1:9 a] ) "
                ") ) )",
            ),
            (
                "1. - a",
                "ol1 1:1 ( li 1:1 ( - 1:4 ( li 1:4 ( p 1:6 [1:6 a] ) ) ) )",
            ),
            ("- > a", "- 1:1 ( li 1:1 ( quote 1:3 ( p 1:5 [1:5 a] ) ) )"),
            ("- - ***", "- 1:1 ( li 1:1 ( - 1:3 ( li 1:3 ( hr 1:5 ) ) ) )"),
        )

    def test_a_list_inside_an_item(self):
        self._assert_table(
            (
                "- a\n  - b\n  - c\n- d",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] | - 2:3 ( li 2:3 ( p 2:5 "
                "[2:5 b] ) | li 3:3 ( p 3:5 [3:5 c] ) ) ) | li 4:1 ( p 4:3 "
                "[4:3 d] ) )",
            ),
        )

    def test_indentation_short_of_the_content_makes_a_sibling(self):
        self._assert_table(
            (
                "- a\n - b",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] ) | li 2:2 ( p 2:4 [2:4 b] ) "
                ")",
            ),
        )

    def test_a_marker_indented_four_inside_an_item(self):
        self._assert_table(
            (
                "-   a\n\n    - b",
                "- 1:1 ( li 1:1 ( p 1:5 [1:5 a] | - 3:5 ( li 3:5 ( p 3:7 "
                "[3:7 b] ) ) ) )",
            ),
        )

    def test_a_marker_indented_four_outside_every_item(self):
        self._assert_table(
            ("- a\n\n> b\n\n    - c", "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] ) )"
             " | quote 3:1 ( p 3:3 [3:3 b] ) | code 5:5 [5:5 - c]"),
        )

    def test_a_marker_indented_four_does_not_continue_a_list(self):
        self._assert_table(
            (
                "   - a\n\n    - b",
                "- 1:4 ( li 1:4 ( p 1:6 [1:6 a] ) ) | code 3:5 [3:5 - b]",
            ),
        )

    def test_several_close_at_once(self):
        self._assert_table(
            (
                "> - > - a\n# b",
                "quote 1:1 ( - 1:3 ( li 1:3 ( quote 1:5 ( - 1:7 ( li 1:7"
                " ( p 1:9 [1:9 a] ) ) ) ) ) ) | atx1 2:1 [2:3 b]",
            )
        )


class Laziness(Table):
    """A line of text continues a paragraph in a container it left."""

    def test_in_a_quote(self):
        self._assert_table(
            ("> one\ntwo", "quote 1:1 ( p 1:3 [1:3 one] [2:1 two] )"),
            (
                "> one\ntwo\nthree",
                "quote 1:1 ( p 1:3 [1:3 one] [2:1 two] [3:1 three] )",
            ),
            (
                "> one\ntwo\n> three",
                "quote 1:1 ( p 1:3 [1:3 one] [2:1 two] [3:3 three] )",
            ),
        )

    def test_in_an_item(self):
        self._assert_table(
            ("- one\ntwo", "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] [2:1 two] ) )"),
            (
                "10. one\n two",
                "ol10 1:1 ( li 1:1 ( p 1:5 [1:5 one] [2:2 two] ) )",
            ),
        )

    def test_in_nested_containers(self):
        self._assert_table(
            (
                "> - a\n> b",
                "quote 1:1 ( - 1:3 ( li 1:3 ( p 1:5 [1:5 a] [2:3 b] ) ) )",
            ),
            (
                "> > a\n> b",
                "quote 1:1 ( quote 1:3 ( p 1:5 [1:5 a] [2:3 b] ) )",
            ),
            ("> > a\nb", "quote 1:1 ( quote 1:3 ( p 1:5 [1:5 a] [2:1 b] ) )"),
            (
                "- > a\n  b",
                "- 1:1 ( li 1:1 ( quote 1:3 ( p 1:5 [1:5 a] [2:3 b] ) ) )",
            ),
        )

    def test_a_blank_line_is_never_lazy(self):
        self._assert_table(
            (
                "> one\n\ntwo",
                "quote 1:1 ( p 1:3 [1:3 one] ) | p 3:1 [3:1 two]",
            ),
            (
                "> one\n>\ntwo",
                "quote 1:1 ( p 1:3 [1:3 one] ) | p 3:1 [3:1 two]",
            ),
        )

    def test_only_a_paragraph_has_lazy_lines(self):
        self._assert_table(
            (
                "> # one\ntwo",
                "quote 1:1 ( atx1 1:3 [1:5 one] ) | p 2:1 [2:1 two]",
            ),
            ("> ***\ntwo", "quote 1:1 ( hr 1:3 ) | p 2:1 [2:1 two]"),
            (">\ntwo", "quote 1:1 | p 2:1 [2:1 two]"),
            ("-\ntwo", "- 1:1 ( li 1:1 ) | p 2:1 [2:1 two]"),
        )

    def test_indented_code_cannot_start_on_a_lazy_line(self):
        self._assert_table(
            ("> one\n    two", "quote 1:1 ( p 1:3 [1:3 one] [2:5 two] )"),
            (
                "- one\n\n> two\n      three",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] ) ) | quote 3:1 ( p 3:3 "
                "[3:3 two] [4:7 three] )",
            ),
        )

    def test_a_marker_indented_four_is_a_lazy_line(self):
        self._assert_table(
            ("> one\n    - two", "quote 1:1 ( p 1:3 [1:3 one] [2:5 - two] )"),
            ("> one\n    > two", "quote 1:1 ( p 1:3 [1:3 one] [2:5 > two] )"),
        )

    def test_html_under_condition_7_cannot_start_on_a_lazy_line(self):
        self._assert_table(
            ("> one\n<span>", "quote 1:1 ( p 1:3 [1:3 one] [2:1 <span>] )"),
            (
                "- one\n</span>",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] [2:1 </span>] ) )",
            ),
        )

    def test_html_under_condition_7_starts_in_a_new_container(self):
        self._assert_table(
            (
                "> one\n- <span>",
                "quote 1:1 ( p 1:3 [1:3 one] ) | - 2:1 ( li 2:1 ( html 2:3 "
                "[2:3 <span>] ) )",
            ),
        )

    def test_html_under_condition_7_starts_where_no_paragraph_is_open(self):
        self._assert_table(
            (
                "> # one\n<span>",
                "quote 1:1 ( atx1 1:3 [1:5 one] ) | html 2:1 [2:1 <span>]",
            ),
        )

    def test_a_block_that_interrupts_a_paragraph_is_not_lazy(self):
        quote = "quote 1:1 ( p 1:3 [1:3 one] )"
        self._assert_table(
            ("> one\n# two", f"{quote} | atx1 2:1 [2:3 two]"),
            ("> one\n***", f"{quote} | hr 2:1"),
            ("> one\n```", f"{quote} | fence 2:1 ` {{}}"),
            ("> one\n<div>", f"{quote} | html 2:1 [2:1 <div>]"),
            (
                "> one\n- two",
                f"{quote} | - 2:1 ( li 2:1 ( p 2:3 [2:3 two] ) )",
            ),
        )

    def test_an_underline_is_never_lazy(self):
        self._assert_table(
            ("> one\n---", "quote 1:1 ( p 1:3 [1:3 one] ) | hr 2:1"),
            ("- one\n---", "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] ) ) | hr 2:1"),
            ("> one\n===", "quote 1:1 ( p 1:3 [1:3 one] [2:1 ===] )"),
        )

    def test_a_definition_takes_lazy_lines(self):
        self._assert_table(
            ("> [a]: /u\ntwo", "quote 1:1 ( def 1:3 {a} | p 2:1 [2:1 two] )"),
            ("> [a]:\n/u", "quote 1:1 ( def 1:3 {a} )"),
        )
