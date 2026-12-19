# python-kind: test
"""List items and lists: markers, indentation and what interrupts.

The rows are read as in `test_syntax_containers`.
"""

from markdowncheck.syntax import containers
from tests.test_syntax_containers import Table



class ListMarkers(Table):
    """What opens a list item, and where its content starts."""

    def test_each_bullet(self):
        self._assert_table(
            ("- one", "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] ) )"),
            ("+ one", "+ 1:1 ( li 1:1 ( p 1:3 [1:3 one] ) )"),
            ("* one", "* 1:1 ( li 1:1 ( p 1:3 [1:3 one] ) )"),
        )

    def test_each_delimiter_of_an_ordered_item(self):
        self._assert_table(
            ("1. one", "ol1 1:1 ( li 1:1 ( p 1:4 [1:4 one] ) )"),
            ("1) one", "ol1 1:1 ( li 1:1 ( p 1:4 [1:4 one] ) )"),
        )

    def test_the_start_number(self):
        self._assert_table(
            ("0. one", "ol0 1:1 ( li 1:1 ( p 1:4 [1:4 one] ) )"),
            ("42. one", "ol42 1:1 ( li 1:1 ( p 1:5 [1:5 one] ) )"),
            ("007. one", "ol7 1:1 ( li 1:1 ( p 1:6 [1:6 one] ) )"),
        )

    def test_nine_digits_and_one_beyond(self):
        self._assert_table(
            ("999999999. a", "ol999999999 1:1 ( li 1:1 ( p 1:12 [1:12 a] ) )"),
            ("1000000000. a", "p 1:1 [1:1 1000000000. a]"),
        )

    def test_a_space_a_tab_or_the_end_must_follow_the_marker(self):
        self._assert_table(
            ("-one", "p 1:1 [1:1 -one]"),
            ("1.one", "p 1:1 [1:1 1.one]"),
            ("-\xa0one", "p 1:1 [1:1 -\xa0one]"),
            ("-\tone", "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] ) )"),
            ("-", "- 1:1 ( li 1:1 )"),
            ("1.", "ol1 1:1 ( li 1:1 )"),
        )

    def test_what_is_no_marker(self):
        self._assert_table(
            ("a. one", "p 1:1 [1:1 a. one]"),
            ("1: one", "p 1:1 [1:1 1: one]"),
            ("٣. one", "p 1:1 [1:1 ٣. one]"),
            ("\\- one", "p 1:1 [1:1 \\- one]"),
        )

    def test_indentation_of_the_marker_up_to_three_and_one_beyond(self):
        self._assert_table(
            ("   - one", "- 1:4 ( li 1:4 ( p 1:6 [1:6 one] ) )"),
            ("    - one", "code 1:5 [1:5 - one]"),
            ("   1. one", "ol1 1:4 ( li 1:4 ( p 1:7 [1:7 one] ) )"),
            ("\t1. one", "code 1:2 [1:2 1. one]"),
        )

    def test_a_thematic_break_comes_before_an_item(self):
        self._assert_table(
            ("- - -", "hr 1:1"),
            ("* * *", "hr 1:1"),
            ("- * * *", "- 1:1 ( li 1:1 ( hr 1:3 ) )"),
        )


class ItemIndentation(Table):
    """How far a later line must be indented to belong to an item."""

    def _assert_width(self, first: str, width: int) -> None:
        inside = containers.parse(f"{first}\n\n{' ' * width}z")
        short = containers.parse(f"{first}\n\n{' ' * (width - 1)}z")
        self.assertEqual(len(inside.children), 1, first)
        self.assertEqual(len(short.children), 2, first)

    def test_one_to_four_columns_after_a_bullet(self):
        for gap in range(1, 5):
            self._assert_width(f"-{' ' * gap}a", 1 + gap)

    def test_five_columns_after_a_bullet_give_one_and_indented_code(self):
        self._assert_width("-     a", 2)
        self._assert_table(
            (
                "-     a",
                "- 1:1 ( li 1:1 ( code 1:7 [1:7 a] ) )",
            ),
        )

    def test_six_columns_leave_one_in_the_code(self):
        self._assert_table(
            ("-      a", "- 1:1 ( li 1:1 ( code 1:8 [1:7  a] ) )")
        )

    def test_the_width_of_an_ordered_marker_counts(self):
        self._assert_width("1. a", 3)
        self._assert_width("10. a", 4)
        self._assert_width("10)    a", 7)

    def test_the_indentation_of_the_marker_counts(self):
        self._assert_width("  - a", 4)
        self._assert_width("   1.  a", 7)

    def test_a_tab_after_the_marker_fills_to_the_next_stop(self):
        self._assert_width("-\ta", 4)
        self._assert_width(" -\ta", 4)

    def test_an_item_that_opens_empty_takes_one_column(self):
        self._assert_table(
            ("-\n  a", "- 1:1 ( li 1:1 ( p 2:3 [2:3 a] ) )"),
            ("-      \n  a", "- 1:1 ( li 1:1 ( p 2:3 [2:3 a] ) )"),
            ("-\n a", "- 1:1 ( li 1:1 ) | p 2:2 [2:2 a]"),
        )

    def test_the_width_is_counted_inside_the_container(self):
        self._assert_table(
            (
                "> - a\n>\n>   b",
                "quote 1:1 ( - 1:3 ( li 1:3 ( p 1:5 [1:5 a] | p 3:5 [3:5 b] "
                ") ) )",
            ),
            (
                "> - a\n>\n>  b",
                "quote 1:1 ( - 1:3 ( li 1:3 ( p 1:5 [1:5 a] ) ) | p 3:4 [3:4 "
                "b] )",
            ),
        )


class Lists(Table):
    """Which items make one list."""

    def test_items_of_one_bullet_are_one_list(self):
        self._assert_table(
            (
                "- a\n- b",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] ) | li 2:1 ( p 2:3 [2:3 b] ) "
                ")",
            ),
        )

    def test_blank_lines_between_items_leave_them_in_one_list(self):
        self._assert_table(
            (
                "- a\n\n\n- b",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] ) | li 4:1 ( p 4:3 [4:3 b] ) "
                ")",
            ),
        )

    def test_another_bullet_starts_another_list(self):
        self._assert_table(
            (
                "- a\n* b\n+ c",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] ) )"
                " | * 2:1 ( li 2:1 ( p 2:3 [2:3 b] ) )"
                " | + 3:1 ( li 3:1 ( p 3:3 [3:3 c] ) )",
            )
        )

    def test_another_delimiter_starts_another_list(self):
        self._assert_table(
            (
                "1. a\n5. b\n3) c",
                "ol1 1:1 ( li 1:1 ( p 1:4 [1:4 a] ) | li 2:1 ( p 2:4 [2:4 b] "
                ") ) | ol3 3:1 ( li 3:1 ( p 3:4 [3:4 c] ) )",
            ),
        )

    def test_bullets_and_numbers_are_two_lists(self):
        self._assert_table(
            (
                "- a\n1. b",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] ) )"
                " | ol1 2:1 ( li 2:1 ( p 2:4 [2:4 b] ) )",
            )
        )

    def test_the_list_is_at_the_marker_of_its_first_item(self):
        self._assert_table(
            (
                "  - a\n- b",
                "- 1:3 ( li 1:3 ( p 1:5 [1:5 a] ) | li 2:1 ( p 2:3 [2:3 b] ) "
                ")",
            ),
        )

    def test_another_block_ends_the_list(self):
        item = "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] ) )"
        self._assert_table(
            ("- a\n\nb", f"{item} | p 3:1 [3:1 b]"),
            ("- a\n# b", f"{item} | atx1 2:1 [2:3 b]"),
            ("- a\n> b", f"{item} | quote 2:1 ( p 2:3 [2:3 b] )"),
            ("- a\n```", f"{item} | fence 2:1 ` {{}}"),
            ("- a\n<div>", f"{item} | html 2:1 [2:1 <div>]"),
            ("- a\n***", f"{item} | hr 2:1"),
            ("- a\n- - -", f"{item} | hr 2:1"),
            ("- a\n\n[b]: /u", f"{item} | def 3:1 {{b}}"),
        )

    def test_indented_code_ends_a_list_whose_items_are_wider(self):
        self._assert_table(
            (
                "10000. a\n\n    b",
                "ol10000 1:1 ( li 1:1 ( p 1:8 [1:8 a] ) ) | code 3:5 [3:5 b]",
            )
        )


class Interruptions(Table):
    """Which items can end a paragraph."""

    def test_an_item_with_content_interrupts(self):
        self._assert_table(
            (
                "one\n- two",
                "p 1:1 [1:1 one] | - 2:1 ( li 2:1 ( p 2:3 [2:3 two] ) )",
            ),
        )

    def test_an_empty_item_does_not(self):
        self._assert_table(
            ("one\n*", "p 1:1 [1:1 one] [2:1 *]"),
            ("one\n+   ", "p 1:1 [1:1 one] [2:1 +]"),
            ("one\n1.", "p 1:1 [1:1 one] [2:1 1.]"),
        )

    def test_an_ordered_item_interrupts_only_at_one(self):
        self._assert_table(
            (
                "one\n1. a",
                "p 1:1 [1:1 one] | ol1 2:1 ( li 2:1 ( p 2:4 [2:4 a] ) )",
            ),
            (
                "one\n01) a",
                "p 1:1 [1:1 one] | ol1 2:1 ( li 2:1 ( p 2:5 [2:5 a] ) )",
            ),
            ("one\n0. a", "p 1:1 [1:1 one] [2:1 0. a]"),
            ("one\n2. a", "p 1:1 [1:1 one] [2:1 2. a]"),
        )

    def test_an_item_of_indented_code_interrupts(self):
        self._assert_table(
            (
                "one\n-     a",
                "p 1:1 [1:1 one] | - 2:1 ( li 2:1 ( code 2:7 [2:7 a] ) )",
            ),
        )

    def test_the_same_holds_inside_a_container(self):
        self._assert_table(
            ("> one\n> 2. a", "quote 1:1 ( p 1:3 [1:3 one] [2:3 2. a] )"),
            (
                "> one\n> 1. a",
                "quote 1:1 ( p 1:3 [1:3 one] | ol1 2:3 ( li 2:3 ( p 2:6 [2:6 "
                "a] ) ) )",
            ),
        )

    def test_any_item_follows_a_paragraph_of_a_container_that_ended(self):
        self._assert_table(
            (
                "> one\n2. a",
                "quote 1:1 ( p 1:3 [1:3 one] ) | ol2 2:1 ( li 2:1 ( p 2:4 "
                "[2:4 a] ) )",
            ),
            ("> one\n*", "quote 1:1 ( p 1:3 [1:3 one] ) | * 2:1 ( li 2:1 )"),
            (
                "- one\n2. a",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 one] ) )"
                " | ol2 2:1 ( li 2:1 ( p 2:4 [2:4 a] ) )",
            ),
        )

    def test_a_paragraph_of_definitions_alone_is_still_a_paragraph(self):
        self._assert_table(
            ("[a]: /u\n2. b", "def 1:1 {a} | p 2:1 [2:1 2. b]"),
            ("[a]: /u\n-", "def 1:1 {a} | p 2:1 [2:1 -]"),
        )


class BlankLinesInItems(Table):
    """An item can begin with at most one blank line."""

    def test_an_item_that_began_empty_ends_at_a_blank_line(self):
        self._assert_table(
            ("-\n\n  a", "- 1:1 ( li 1:1 ) | p 3:3 [3:3 a]"),
            ("-\n      \n  a", "- 1:1 ( li 1:1 ) | p 3:3 [3:3 a]"),
            (
                "> -\n>\n>   a",
                "quote 1:1 ( - 1:3 ( li 1:3 ) | p 3:5 [3:5 a] )",
            ),
        )

    def test_the_list_goes_on_after_it(self):
        self._assert_table(
            (
                "-\n\n- b",
                "- 1:1 ( li 1:1 | li 3:1 ( p 3:3 [3:3 b] ) )",
            ),
        )

    def test_an_item_with_content_takes_any_number_of_blank_lines(self):
        self._assert_table(
            (
                "- a\n\n\n\n  b",
                "- 1:1 ( li 1:1 ( p 1:3 [1:3 a] | p 5:3 [5:3 b] ) )",
            ),
        )

    def test_a_definition_is_content(self):
        self._assert_table(
            (
                "- [a]: /u\n\n\n  b",
                "- 1:1 ( li 1:1 ( def 1:3 {a} | p 4:3 [4:3 b] ) )",
            ),
        )

    def test_a_container_is_content(self):
        self._assert_table(
            ("- >\n\n  b", "- 1:1 ( li 1:1 ( quote 1:3 | p 3:3 [3:3 b] ) )")
        )
