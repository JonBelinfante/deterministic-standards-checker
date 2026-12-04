# python-kind: test
"""Tests of the parser's components and rejections.

The tests in test_outline.py say what the tree holds. These say that
each component does its one job, that a construct can be added without
changing the dispatcher, and that each rejection reports its own message
and place.
"""
import bisect
import unittest

from bashcheck import outline
from bashcheck.outline import scanning
from bashcheck.outline.compound import Compound
from bashcheck.outline.cursor import Cursor
from bashcheck.outline.document import _data_spans, _merged
from bashcheck.outline.heredocs import HeredocReader
from bashcheck.outline.parser import Parser


def _rejected(text):
    with unittest.TestCase().assertRaises(outline.ParseError) as ctx:
        outline.parse(text)
    return ctx.exception


class Rejections(unittest.TestCase):
    """PRS-001: each broken construct fails in its own way.

    Each has its own message, at the place the message names.
    """

    CASES = (
        ("for (x); do :; done\n", 1, "expected '((' after for"),
        ("for ; do :; done\n", 1, "expected a loop variable"),
        ("case ; in\n", 1, "expected a word after case"),
        ("case x in ;; esac\n", 1, "expected a case pattern"),
        ("case x in a b) ;; esac\n", 1, "expected ')' after case pattern"),
        (
            "for x in a b; echo hi; do :; done\n",
            1,
            "expected 'do', found 'echo'",
        ),
        ("cat <<$x\n", 1, "here-document delimiter must be a plain word"),
        ("cat <<EOF", 1, "unclosed here-document `EOF`"),
        ("function f ( x\n", 1, "expected ')'"),
        ("function f\n", 1, "a function must have a body"),
        ("f(x) { :; }\n", 1, "expected ')' in function definition"),
        ("f()\n", 1, "a function must have a body"),
        ("echo a ;;\n", 1, "unexpected ';;'"),
        ("!", 1, "unexpected end of file"),
        ("echo a | ;\n", 1, "`|` must be followed by a statement"),
        ("if a; then b; fi c\n", 1, "unexpected 'c'"),
        ("echo @(a\n", 1, "unbalanced parentheses"),
        ("echo $'abc\n", 1, "unterminated $'"),
        ("if true; then :; else :; done\n", 1, "unexpected 'done'"),
    )

    def test_each_rejection_has_its_own_message_and_line(self):
        for text, line, message in self.CASES:
            with self.subTest(text=text):
                error = _rejected(text)
                self.assertEqual(error.line, line)
                self.assertIn(message, str(error))


class Acceptances(unittest.TestCase):
    """Constructs that look like something else are read rightly."""

    def test_a_subshell_inside_a_subshell_is_not_arithmetic(self):
        parsed = outline.parse("((echo a); echo b)\n")
        self.assertEqual(
            [node.kind for node in parsed.script.body], ["subshell"]
        )

    def test_a_group_of_parentheses_with_spaces_is_not_arithmetic(self):
        parsed = outline.parse("((a) )\n")
        self.assertEqual(
            [node.kind for node in parsed.script.body], ["subshell"]
        )

    def test_parentheses_inside_a_test_are_items(self):
        parsed = outline.parse("[[ ( -n a ) ]]\n")
        test = parsed.script.body[0]
        self.assertEqual(
            [
                item if isinstance(item, str) else item.text
                for item in test.items
            ],
            ["(", "-n", "a", ")"],
        )

    def test_comparison_operators_inside_a_test_are_items(self):
        parsed = outline.parse("[[ a < b && c > d ]]\n")
        items = [
            item if isinstance(item, str) else item.text
            for item in parsed.script.body[0].items
        ]
        self.assertEqual(items, ["a", "<", "b", "&&", "c", ">", "d"])

    def test_an_unmatched_closing_bracket_ends_a_regex(self):
        parsed = outline.parse("[[ ( a =~ b) ]]\n")
        self.assertEqual(parsed.script.body[0].kind, "test")

    def test_an_array_may_hold_a_continuation_and_a_comment(self):
        parsed = outline.parse("a=(\n  x \\\n  y # note\n)\n")
        self.assertEqual(
            [comment.text for comment in parsed.comments], ["# note"]
        )

    def test_quotes_inside_an_extended_glob_hide_brackets(self):
        parsed = outline.parse("echo @(a\\)|'b)'|\"c)\")\n")
        self.assertEqual(len(parsed.script.body), 1)

    def test_quotes_inside_arithmetic_hide_brackets(self):
        parsed = outline.parse(
            "(( x = \")\" + 1 ))\n(( y = ')' ))\n(( z = \\) ))\n"
        )
        self.assertEqual(
            [node.kind for node in parsed.script.body],
            ["arith", "arith", "arith"],
        )

    def test_a_redirection_may_be_the_command_after_a_pipe(self):
        parsed = outline.parse("echo a | >f\n")
        self.assertEqual(len(parsed.script.body), 1)

    def test_time_before_a_semicolon_stands_alone(self):
        parsed = outline.parse("time;\n")
        node = parsed.script.body[0]
        self.assertEqual((node.kind, node.body_node), ("time", None))

    def test_a_node_dumps_with_its_else_branch(self):
        parsed = outline.parse("if a; then b; else c; fi\n")
        self.assertIn("else", outline.dump(parsed.script))

    def test_the_small_values_describe_themselves(self):
        parsed = outline.parse('echo "a"\n')
        word = parsed.script.body[0].words_[1]
        self.assertEqual(repr(word), "Word('\"a\"')")
        self.assertEqual(repr(word.parts[0]), "Part(dq,'\"a\"')")
        self.assertEqual(repr(parsed.script.body[0]), "<simple 1:1>")


class Scanning(unittest.TestCase):
    def test_balanced_end_finds_the_matching_bracket(self):
        self.assertEqual(scanning.balanced_end("(a(b)c)d", 0), 7)

    def test_balanced_end_is_none_when_never_closed(self):
        self.assertIsNone(scanning.balanced_end("(a(b)", 0))

    def test_balanced_end_skips_quotes_and_escapes(self):
        self.assertEqual(scanning.balanced_end("(')' \")\" \\))", 0), 12)

    def test_arith_end_finds_the_closing_pair(self):
        self.assertEqual(scanning.arith_end("((1))", 0), 5)

    def test_arith_end_is_none_for_nested_parentheses_that_are_not_arithmetic(
        self,
    ):
        self.assertIsNone(scanning.arith_end("((a) )", 0))

    def test_arith_end_skips_quotes_and_escapes(self):
        self.assertEqual(scanning.arith_end("((')' \")\" \\) ))", 0), 15)


class CursorAndHeredocs(unittest.TestCase):
    def test_the_cursor_turns_offsets_into_line_and_column(self):
        cursor = Cursor("ab\ncd\n")
        self.assertEqual(cursor.pos(4), (2, 2))
        self.assertEqual(cursor.err(4, "x").line, 2)

    def test_a_nested_cursor_reports_positions_in_the_whole_file(self):
        outer = Cursor("ab\ncd\n")
        inner = Cursor("d", outer.src, 4)
        self.assertEqual(inner.pos(0), (2, 2))

    def test_a_comment_is_recorded_with_whether_it_stands_alone(self):
        cursor = Cursor("  # one\nx # two\n")
        self.assertEqual(cursor.take_comment(2), 7)
        cursor.take_comment(10)
        self.assertEqual(
            [(comment.text, comment.own_line) for comment in cursor.comments],
            [("# one", True), ("# two", False)],
        )

    def test_waiting_here_documents_can_be_set_aside_and_restored(self):
        reader = HeredocReader(Cursor(""), bodies=None)
        reader.add("first")
        saved = reader.suspend()
        self.assertEqual(saved, ["first"])
        self.assertIsNone(reader.first_unclosed())
        reader.restore(saved)
        self.assertEqual(reader.first_unclosed(), "first")


class DataSpans(unittest.TestCase):
    """A search finds data spans as a plain scan does.

    `in_data` finds a point in the quoted and here-document spans by
    search.
    """

    TEXTS = (
        (
            """echo "a 'b' c" 'd "e" f'\ncat <<EOF\nbody "x"\nEOF\n"""
            "echo $'q' \"$(echo 'z')\"\n"
        ),
        "cat <<-EOF\n\tline\n\tEOF\nx=(\"a\" 'b')\necho ${y:-\"c\"} 'd'\n",
        "echo no quotes here\n",
        "",
    )

    def test_every_offset_agrees_with_a_plain_scan(self):
        for text in self.TEXTS:
            tree = outline.parse(text)
            spans = list(_data_spans(tree))
            for offset in range(len(text) + 2):
                with self.subTest(text=text[:20], offset=offset):
                    self.assertEqual(
                        tree.in_data(offset),
                        any(low <= offset < high for low, high in spans),
                    )

    def test_overlapping_adjacent_nested_and_empty_spans_are_merged(self):
        starts, ends = _merged(
            sorted(
                [
                    (0, 5),
                    (3, 8),
                    (8, 10),
                    (12, 20),
                    (13, 15),
                    (30, 30),
                    (40, 41),
                ]
            )
        )
        self.assertEqual((starts, ends), ([0, 12, 30, 40], [10, 20, 30, 41]))

    def test_a_merged_lookup_matches_the_spans_it_came_from(self):
        spans = sorted(
            [(0, 5), (3, 8), (8, 10), (12, 20), (13, 15), (30, 30), (40, 41)]
        )
        starts, ends = _merged(spans)
        for offset in range(45):
            index = bisect.bisect_right(starts, offset) - 1
            self.assertEqual(
                index >= 0 and offset < ends[index],
                any(low <= offset < high for low, high in spans),
                offset,
            )

    def test_no_spans_means_no_data(self):
        self.assertEqual(_merged([]), ([], []))


class AddingAConstruct(unittest.TestCase):
    """Open for extension: a parser can be registered for a keyword.

    It is used for that keyword, and the dispatcher is not changed.
    """

    def test_a_registered_parser_is_used_for_its_keyword(self):
        seen = []

        class Echo:
            keywords = ("select",)

            def parse(self, keyword):
                seen.append(keyword)
                parser.stream.take()
                return parser.stream.node("echo", 0)

        parser = Parser("select\n")
        parser.commands.register(Echo())
        node = parser.commands.parse_command()
        self.assertEqual((node.kind, seen), ("echo", ["select"]))

    def test_every_keyword_of_the_grammar_has_a_parser(self):
        for keyword in (
            "if",
            "while",
            "until",
            "for",
            "select",
            "case",
            "{",
            "[[",
            "function",
            "(",
        ):
            with self.subTest(keyword=keyword):
                self.assertIn(keyword, Parser("").commands.by_keyword)
                self.assertIsInstance(
                    outline.parse(_example(keyword)), outline.Outline
                )

    def test_the_base_compound_parser_refuses_to_run(self):
        with self.assertRaises(NotImplementedError):
            Compound(None, None).parse("if")


def _example(keyword):
    return {
        "if": "if a; then b; fi\n",
        "while": "while a; do b; done\n",
        "until": "until a; do b; done\n",
        "for": "for x in a; do b; done\n",
        "select": "select x in a; do b; done\n",
        "case": "case a in b) c;; esac\n",
        "{": "{ a; }\n",
        "[[": "[[ a ]]\n",
        "function": "function f { a; }\n",
        "(": "( a )\n",
    }[keyword]
