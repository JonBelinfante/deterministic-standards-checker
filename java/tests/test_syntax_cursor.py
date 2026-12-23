# python-kind: test
"""The cursor: tokens, refusals, nesting, the memo and the deadline poll."""

import random
import unittest

from javacheck.deadline import Deadline, TimeLimitError
from javacheck.syntax.cursor import NESTING_LIMIT, POLL_EVERY, Cursor, Refusal
from javacheck.syntax.errors import KINDS
from javacheck.syntax.lexer import lex


def cursor(text, **kwargs):
    return Cursor(lex(text).tokens, **kwargs)


class Reading(unittest.TestCase):
    def test_peek_looks_without_taking(self):
        c = cursor("a ( b")
        self.assertEqual(c.peek().text, "a")
        self.assertEqual(c.peek(2).text, "b")
        self.assertEqual(c.pos, 0)

    def test_past_the_end_is_an_eof_token_at_the_end(self):
        c = cursor("ab")
        token = c.peek(5)
        self.assertEqual((token.kind, token.text, token.start), ("eof", "", 2))

    def test_an_empty_list_has_an_eof_token_at_zero(self):
        token = cursor("").peek()
        self.assertEqual((token.kind, token.start, token.end), ("eof", 0, 0))

    def test_at_matches_keywords_operators_and_separators(self):
        c = cursor("class + (")
        self.assertTrue(c.at("class"))
        self.assertTrue(c.at("+", 1))
        self.assertTrue(c.at("(", 2))
        self.assertFalse(c.at("class", 1))
        self.assertFalse(c.at("x", 5))

    def test_at_never_matches_a_name_or_a_literal(self):
        c = cursor('record "("')
        self.assertFalse(c.at("record"))
        self.assertFalse(c.at('"("', 1))

    def test_at_name(self):
        c = cursor("record class")
        self.assertTrue(c.at_name())
        self.assertTrue(c.at_name("record"))
        self.assertFalse(c.at_name("sealed"))
        self.assertFalse(c.at_name(None, 1))

    def test_advance_gives_the_index_and_moves(self):
        c = cursor("a b")
        self.assertEqual((c.advance(), c.advance()), (0, 1))
        self.assertEqual(c.pos, 2)

    def test_advance_at_the_end_refuses(self):
        c = cursor("a")
        c.advance()
        with self.assertRaises(Refusal) as caught:
            c.advance()
        self.assertEqual(caught.exception.kind, "syntax")

    def test_accept(self):
        c = cursor("; a")
        self.assertEqual(c.accept(";"), 0)
        self.assertIsNone(c.accept(";"))
        self.assertEqual(c.pos, 1)

    def test_expect(self):
        c = cursor("; a")
        self.assertEqual(c.expect(";"), 0)
        with self.assertRaises(Refusal):
            c.expect(";")
        self.assertEqual(c.pos, 1)

    def test_expect_name(self):
        c = cursor("a if")
        self.assertEqual(c.expect_name(), 0)
        with self.assertRaises(Refusal):
            c.expect_name()
        with self.assertRaises(Refusal):
            cursor("a").expect_name("b")
        self.assertEqual(cursor("a").expect_name("a"), 0)

    def test_fail_builds_a_syntax_refusal(self):
        self.assertEqual(cursor("").fail().kind, "syntax")


class Refusals(unittest.TestCase):
    def test_the_kind_is_a_named_one(self):
        self.assertIn(Refusal().kind, KINDS)
        self.assertIn(Refusal("nesting").kind, KINDS)

    def test_the_message_is_only_the_kind(self):
        self.assertEqual(str(Refusal("nesting")), "nesting")


class Nesting(unittest.TestCase):
    def climb(self, c, levels):
        if levels == 0:
            return c.depth
        return c.nested(lambda: self.climb(c, levels - 1))

    def test_the_limit_is_one_hundred(self):
        self.assertEqual(NESTING_LIMIT, 100)
        self.assertEqual(cursor("").limit, 100)

    def test_one_hundred_levels_are_read(self):
        c = cursor("")
        self.assertEqual(self.climb(c, 100), 100)

    def test_one_hundred_and_one_levels_are_refused(self):
        c = cursor("")
        with self.assertRaises(Refusal) as caught:
            self.climb(c, 101)
        self.assertEqual(caught.exception.kind, "nesting")

    def test_the_depth_comes_back_after_a_return_and_a_refusal(self):
        c = cursor("")
        self.climb(c, 100)
        self.assertEqual(c.depth, 0)
        with self.assertRaises(Refusal):
            self.climb(c, 101)
        self.assertEqual(c.depth, 0)

    def test_a_smaller_limit_is_kept(self):
        c = cursor("", limit=3)
        self.assertEqual(self.climb(c, 3), 3)
        with self.assertRaises(Refusal):
            self.climb(c, 4)

    def test_nested_gives_what_the_production_gives(self):
        self.assertEqual(cursor("").nested(lambda: "x"), "x")

    def test_speculation_does_not_undo_nesting(self):
        c = cursor("", limit=1)
        with self.assertRaises(Refusal) as caught:
            c.speculate("p", lambda: self.climb(c, 2))
        self.assertEqual(caught.exception.kind, "nesting")


class Speculation(unittest.TestCase):
    def test_a_refusal_puts_the_cursor_back(self):
        c = cursor("a b c")

        def production():
            c.advance()
            c.advance()
            raise Refusal()

        self.assertIsNone(c.speculate("p", production))
        self.assertEqual(c.pos, 0)

    def test_a_success_keeps_the_cursor_and_the_result(self):
        c = cursor("a b c")
        self.assertEqual(c.speculate("p", lambda: (c.advance(), "r")[1]), "r")
        self.assertEqual(c.pos, 1)

    def test_a_result_is_made_once_for_each_place(self):
        c = cursor("a b c")
        calls = []

        def production():
            calls.append(c.pos)
            c.advance()
            return len(calls)

        self.assertEqual(c.memoised("p", production), 1)
        c.pos = 0
        self.assertEqual(c.memoised("p", production), 1)
        self.assertEqual(c.pos, 1)
        self.assertEqual(calls, [0])
        self.assertEqual(c.memoised("p", production), 2)
        self.assertEqual(calls, [0, 1])

    def test_a_refusal_is_remembered_and_raised_again(self):
        c = cursor("a")
        calls = []

        def production():
            calls.append(1)
            raise Refusal()

        for _ in range(3):
            with self.assertRaises(Refusal):
                c.memoised("p", production)
        self.assertEqual(calls, [1])
        self.assertIsNone(c.speculate("p", production))
        self.assertEqual(len(calls), 1)

    def test_names_do_not_share_a_memo(self):
        c = cursor("a")
        self.assertEqual(c.memoised("p", lambda: 1), 1)
        self.assertEqual(c.memoised("q", lambda: 2), 2)

    def test_a_nesting_refusal_is_not_remembered(self):
        c = cursor("a")

        def production():
            raise Refusal("nesting")

        with self.assertRaises(Refusal):
            c.memoised("p", production)
        self.assertEqual(c.memo, {})

    def test_a_hostile_file_costs_a_number_of_steps_that_grows_slowly(self):
        # Each level tries two ways to read the rest, as a hostile file
        # makes a backtracking parser do. Without the memo this is 2**n.
        for size in (20, 40, 80):
            c = cursor("a " * size)
            runs = []

            def level():
                runs.append(c.pos)
                if c.pos >= size:
                    raise Refusal()
                c.advance()
                if c.speculate("one", level) is None:
                    c.speculate("two", level)
                raise Refusal()

            self.assertIsNone(c.speculate("one", level))
            self.assertLessEqual(len(runs), 3 * size)


class Polling(unittest.TestCase):
    def test_the_poll_is_called_every_so_many_steps(self):
        seen = []
        c = cursor("a " * 300, poll=seen.append)
        for _ in range(POLL_EVERY * 2 - 1):
            c.advance()
        self.assertEqual(seen, ["parsing"])
        c.advance()
        self.assertEqual(seen, ["parsing", "parsing"])

    def test_no_poll_is_needed(self):
        c = cursor("a " * 200)
        for _ in range(200):
            c.advance()
        self.assertEqual(c.pos, 200)

    def test_the_deadline_stops_the_parse_through_speculation(self):
        now = [0]
        deadline = Deadline(lambda: now[0], limit=10)
        c = cursor("a " * 200, poll=deadline.check)
        now[0] = 11

        def production():
            while True:
                c.advance()

        with self.assertRaises(TimeLimitError):
            c.speculate("p", production)

    def test_the_deadline_is_quiet_within_the_limit(self):
        deadline = Deadline(lambda: 0, limit=10)
        c = cursor("a " * 200, poll=deadline.check)
        for _ in range(200):
            c.advance()
        self.assertEqual(c.pos, 200)


class AnyTokens(unittest.TestCase):
    def test_random_streams_give_a_result_or_a_refusal(self):
        rng = random.Random(20261223)
        words = ["a", "(", ")", "<", ">", "[", "]", "class", "+", ";", "1"]
        for _ in range(300):
            text = " ".join(rng.choice(words) for _ in range(rng.randint(0, 12)))
            c = cursor(text)
            try:
                while rng.random() < 0.9:
                    c.speculate("p", lambda: (c.advance(), c.expect("a"))[1])
                    c.accept(rng.choice(words))
            except Refusal as refusal:
                self.assertIn(refusal.kind, KINDS)
            self.assertLessEqual(c.pos, len(c.tokens))
