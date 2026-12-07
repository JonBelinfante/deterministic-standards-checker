# python-kind: test
"""Tests of the facts the tree records for the rules."""

import itertools
import unittest

from tests.outline.outline_support import DATA, fn, kinds, read, tree


class RecordedFacts(unittest.TestCase):
    """Facts the whitespace and layout rules read.

    They are where keywords, semicolons and tokens are.
    """

    def test_where_then_and_else_and_fi_are(self):  # WSP-002, LAY-003, LAY-004
        parsed = tree("if a\nthen\n  b\nelif c; then\n  d\nelse\n  e\nfi\n")
        node = kinds(parsed, "if")[0]
        self.assertEqual(
            [branch.then_pos for branch in node.branches], [(2, 1), (4, 9)]
        )
        self.assertEqual((node.else_pos, node.close), ((6, 1), (8, 1)))

    def test_where_do_and_done_are(self):  # WSP-002, LAY-003
        parsed = tree("while a\ndo\n  b\ndone\nfor i in 1; do\n  c\ndone\n")
        loops = [
            node for node in parsed.walk() if node.kind in ("while", "for")
        ]
        self.assertEqual(
            [(node.do_pos, node.close) for node in loops],
            [((2, 1), (4, 1)), ((5, 13), (7, 1))],
        )

    def test_the_semicolon_that_ends_a_statement(self):  # LAY-004
        parsed = tree("a; b\nc &\nd\n")
        first, second, third, fourth = (
            parsed.script.body[0],
            parsed.script.body[1],
            parsed.script.body[2],
            parsed.script.body[3],
        )
        self.assertEqual(
            (
                first.semicolon,
                second.semicolon,
                third.semicolon,
                fourth.semicolon,
            ),
            ((1, 2), None, None, None),
        )
        self.assertTrue(third.background)

    def test_semicolons_are_listed_but_not_double_semicolons(self):  # FMT-008
        self.assertEqual(
            tree("a; b\ncase x in a) : ;; esac\n").semicolons, [(1, 2)]
        )

    def test_the_position_of_the_closing_double_bracket(self):  # WSP-005
        node = kinds(tree("[[ -n x ]]\n"), "test")[0]
        self.assertEqual((node.line, node.col, node.close), (1, 1, (1, 9)))

    def test_tokens_have_file_offsets_and_nested_ones_are_in_their_own_row(
        self,
    ):  # WSP-003, WSP-006
        parsed = tree("echo a  b | cat $(date +%s)\n")
        top = [entry[3] for entry in parsed.token_rows()[0]]
        self.assertEqual(top, ["echo", "a", "b", "|", "cat", "$(date +%s)"])
        nested = itertools.chain.from_iterable(parsed.token_rows()[1:])
        inner = [entry[3] for entry in nested]
        self.assertEqual(
            inner, ["date", "+%s", ")"]
        )  # the substitution's own closing parenthesis ends its row

    def test_every_token_text_is_found_at_its_offset(self):
        text = read(DATA, "valid", "tricky.sh")
        parsed = tree(text)
        for _, start, end, token_text in parsed.tokens:
            self.assertEqual(text[start:end], token_text)

    def test_the_inside_of_arithmetic_is_parsed_for_expansions(
        self,
    ):  # QUO-002, QUO-003, BAN-002
        parsed = tree(
            "(( n = $a + ${b} ))\nx=$(( $(date) + 1 ))\n"
            "for ((i = 0; i < $n; i++)); do :; done\n"
        )
        names = sorted(
            part.text for part, _ in parsed.parts() if part.kind == "param"
        )
        self.assertEqual(names, ["$a", "$n", "${b}"])
        self.assertIn(
            "date",
            [
                node.words_[0].text
                for node in kinds(parsed, "simple")
                if node.words_
            ],
        )

    def test_every_part_of_the_file_is_found_with_whether_it_is_quoted(
        self,
    ):  # QUO-002
        parsed = tree('echo "$a" $b "$(echo $c)"\n')
        quoted = {
            part.text: is_quoted
            for part, is_quoted in parsed.parts()
            if part.kind == "param"
        }
        self.assertEqual(
            quoted, {"$a": True, "$b": False, "$c": False}
        )  # a substitution starts a new context

    def test_the_old_arithmetic_form_is_one_part(self):  # BAN-006
        parts = [
            part
            for part, _ in tree("x=$[ 1 + 2 ]\n").parts()
            if part.kind == "arith"
        ]
        self.assertEqual([part.text for part in parts], ["$[ 1 + 2 ]"])

    def test_data_includes_the_tabs_before_a_dash_here_document_closer(
        self,
    ):  # LAY-001
        parsed = tree("cat <<-EOF\n\tx\n\tEOF\n")
        self.assertTrue(
            parsed.in_data(parsed.source.text.index("\tEOF"))
        )  # the tab before EOF
        self.assertFalse(
            parsed.in_data(parsed.source.text.index("EOF\n"))
        )  # the delimiter itself

    def test_pipeline_stages_and_list_operators(
        self,
    ):  # PIP-001, PIP-002, LAY-008, LAY-009
        parsed = tree("a | b | c\nx && y || z\n")
        pipe = kinds(parsed, "pipeline")[0]
        self.assertEqual(len(pipe.stages), 3)
        lst = kinds(parsed, "andor")[0]
        self.assertEqual(lst.ops, ["&&", "||"])

    def test_background_job_flag(self):  # SUB-003
        parsed = tree("f() {\n  work &\n  pid=$!\n}\n")
        body = fn(parsed, "f").body_node.body
        self.assertTrue(body[0].background)
        self.assertFalse(body[1].background)

    def test_time_wraps_the_command_after_it(
        self,
    ):  # REQ-002 will rely on this
        node = kinds(tree("time sleep 1\n"), "time")[0]
        self.assertEqual(node.body_node.words_[0].text, "sleep")

    def test_a_declaration_with_a_negated_command(self):
        node = tree("! cmd a\n").script.body[0]
        self.assertEqual((node.kind, node.negated), ("pipeline", True))
