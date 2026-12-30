# python-kind: test
"""The cursor: tokens, refusals, nesting, the memo, the deadline."""

import random
import unittest

from javacheck.deadline import Deadline, TimeLimitError
from javacheck.syntax.cursor import (
    NESTING_LIMIT,
    POLL_EVERY,
    Cursor,
    RefusalError,
)
from javacheck.syntax.errors import KINDS
from javacheck.syntax.lexer import lex


def cursor(text, **kwargs):
    """Lex a text and give a cursor over its tokens.

    Args:
        text: The Java text to lex.
        **kwargs: The options of the cursor, such as `poll`.

    Returns:
        A cursor at the first token.
    """
    return Cursor(lex(text).tokens, **kwargs)


def refuse_nesting():
    """Refuse the way a production does when nesting is too deep.

    Raises:
        RefusalError: Always, of kind nesting.
    """
    raise RefusalError("nesting")


def hostile_runs(size):
    """Read a hostile file of this many tokens, the way a parser might.

    Args:
        size: The number of tokens in the file.

    Returns:
        The result of the first speculation, and how many times the
        production ran.
    """
    reading = cursor("a " * size)
    runs = []

    def level():
        runs.append(reading.pos)
        if reading.pos >= size:
            raise RefusalError()
        reading.advance()
        if reading.speculate("one", level) is None:
            reading.speculate("two", level)
        raise RefusalError()

    return reading.speculate("one", level), len(runs)


class Reading(unittest.TestCase):
    def test_peek_looks_without_taking(self):
        reading = cursor("a ( b")
        self.assertEqual(reading.peek().text, "a")
        self.assertEqual(reading.peek(2).text, "b")
        self.assertEqual(reading.pos, 0)

    def test_past_the_end_is_an_eof_token_at_the_end(self):
        reading = cursor("ab")
        token = reading.peek(5)
        self.assertEqual((token.kind, token.text, token.start), ("eof", "", 2))

    def test_an_empty_list_has_an_eof_token_at_zero(self):
        token = cursor("").peek()
        self.assertEqual((token.kind, token.start, token.end), ("eof", 0, 0))

    def test_at_matches_keywords_operators_and_separators(self):
        reading = cursor("class + (")
        self.assertTrue(reading.at("class"))
        self.assertTrue(reading.at("+", 1))
        self.assertTrue(reading.at("(", 2))
        self.assertFalse(reading.at("class", 1))
        self.assertFalse(reading.at("x", 5))

    def test_at_never_matches_a_name_or_a_literal(self):
        reading = cursor('record "("')
        self.assertFalse(reading.at("record"))
        self.assertFalse(reading.at('"("', 1))

    def test_at_name(self):
        reading = cursor("record class")
        self.assertTrue(reading.at_name())
        self.assertTrue(reading.at_name("record"))
        self.assertFalse(reading.at_name("sealed"))
        self.assertFalse(reading.at_name(None, 1))

    def test_advance_gives_the_index_and_moves(self):
        reading = cursor("a b")
        self.assertEqual((reading.advance(), reading.advance()), (0, 1))
        self.assertEqual(reading.pos, 2)

    def test_advance_at_the_end_refuses(self):
        reading = cursor("a")
        reading.advance()
        with self.assertRaises(RefusalError) as caught:
            reading.advance()
        self.assertEqual(caught.exception.kind, "syntax")

    def test_accept(self):
        reading = cursor("; a")
        self.assertEqual(reading.accept(";"), 0)
        self.assertIsNone(reading.accept(";"))
        self.assertEqual(reading.pos, 1)

    def test_expect(self):
        reading = cursor("; a")
        self.assertEqual(reading.expect(";"), 0)
        with self.assertRaises(RefusalError):
            reading.expect(";")
        self.assertEqual(reading.pos, 1)

    def test_expect_name(self):
        reading = cursor("a if")
        self.assertEqual(reading.expect_name(), 0)
        with self.assertRaises(RefusalError):
            reading.expect_name()
        with self.assertRaises(RefusalError):
            cursor("a").expect_name("b")
        self.assertEqual(cursor("a").expect_name("a"), 0)

    def test_fail_builds_a_syntax_refusal(self):
        self.assertEqual(cursor("").fail().kind, "syntax")


class Refusals(unittest.TestCase):
    def test_the_kind_is_a_named_one(self):
        self.assertIn(RefusalError().kind, KINDS)
        self.assertIn(RefusalError("nesting").kind, KINDS)

    def test_the_message_is_only_the_kind(self):
        self.assertEqual(str(RefusalError("nesting")), "nesting")


class Nesting(unittest.TestCase):
    def climb(self, reading, levels):
        if levels == 0:
            return reading.depth
        return reading.nested(lambda: self.climb(reading, levels - 1))

    def test_the_limit_is_sixty_four(self):
        self.assertEqual(NESTING_LIMIT, 64)
        self.assertEqual(cursor("").limit, 64)

    def test_sixty_four_levels_are_read(self):
        reading = cursor("")
        self.assertEqual(self.climb(reading, 64), 64)

    def test_sixty_five_levels_are_refused(self):
        reading = cursor("")
        with self.assertRaises(RefusalError) as caught:
            self.climb(reading, 65)
        self.assertEqual(caught.exception.kind, "nesting")

    def test_the_depth_comes_back_after_a_return_and_a_refusal(self):
        reading = cursor("")
        self.climb(reading, 64)
        self.assertEqual(reading.depth, 0)
        with self.assertRaises(RefusalError):
            self.climb(reading, 65)
        self.assertEqual(reading.depth, 0)

    def test_a_smaller_limit_is_kept(self):
        reading = cursor("", limit=3)
        self.assertEqual(self.climb(reading, 3), 3)
        with self.assertRaises(RefusalError):
            self.climb(reading, 4)

    def test_nested_gives_what_the_production_gives(self):
        self.assertEqual(cursor("").nested(lambda: "x"), "x")

    def test_speculation_does_not_undo_nesting(self):
        reading = cursor("", limit=1)
        with self.assertRaises(RefusalError) as caught:
            reading.speculate("p", lambda: self.climb(reading, 2))
        self.assertEqual(caught.exception.kind, "nesting")


class Speculation(unittest.TestCase):
    def test_a_refusal_puts_the_cursor_back(self):
        reading = cursor("a b c")

        def production():
            reading.advance()
            reading.advance()
            raise RefusalError()

        self.assertIsNone(reading.speculate("p", production))
        self.assertEqual(reading.pos, 0)

    def test_a_success_keeps_the_cursor_and_the_result(self):
        reading = cursor("a b c")
        self.assertEqual(
            reading.speculate("p", lambda: (reading.advance(), "r")[1]), "r"
        )
        self.assertEqual(reading.pos, 1)

    def test_a_result_is_made_once_for_each_place(self):
        reading = cursor("a b c")
        calls = []

        def production():
            calls.append(reading.pos)
            reading.advance()
            return len(calls)

        self.assertEqual(reading.memoised("p", production), 1)
        reading.pos = 0
        self.assertEqual(reading.memoised("p", production), 1)
        self.assertEqual(reading.pos, 1)
        self.assertEqual(calls, [0])
        self.assertEqual(reading.memoised("p", production), 2)
        self.assertEqual(calls, [0, 1])

    def test_a_refusal_is_remembered_and_raised_again(self):
        reading = cursor("a")
        calls = []

        def production():
            calls.append(1)
            raise RefusalError()

        for _ in range(3):
            with self.assertRaises(RefusalError):
                reading.memoised("p", production)
        self.assertEqual(calls, [1])
        self.assertIsNone(reading.speculate("p", production))
        self.assertEqual(len(calls), 1)

    def test_names_do_not_share_a_memo(self):
        reading = cursor("a")
        self.assertEqual(reading.memoised("p", lambda: 1), 1)
        self.assertEqual(reading.memoised("q", lambda: 2), 2)

    def test_a_nesting_refusal_is_not_remembered(self):
        reading = cursor("a")
        with self.assertRaises(RefusalError):
            reading.memoised("p", refuse_nesting)
        self.assertEqual(reading.memo, {})

    def test_a_hostile_file_costs_a_number_of_steps_that_grows_slowly(self):
        # Each level tries two ways to read the rest, as a hostile file
        # makes a backtracking parser do. Without the memo this is 2**n.
        for size in (20, 40, 80):
            result, runs = hostile_runs(size)
            self.assertIsNone(result)
            self.assertLessEqual(runs, 3 * size)


class Polling(unittest.TestCase):
    def test_the_poll_is_called_every_so_many_steps(self):
        seen = []
        reading = cursor("a " * 300, poll=seen.append)
        for _ in range(POLL_EVERY * 2 - 1):
            reading.advance()
        self.assertEqual(seen, ["parsing"])
        reading.advance()
        self.assertEqual(seen, ["parsing", "parsing"])

    def test_no_poll_is_needed(self):
        reading = cursor("a " * 200)
        for _ in range(200):
            reading.advance()
        self.assertEqual(reading.pos, 200)

    def test_the_deadline_stops_the_parse_through_speculation(self):
        now = [0]
        deadline = Deadline(lambda: now[0], limit=10)
        reading = cursor("a " * 200, poll=deadline.check)
        now[0] = 11

        def production():
            while reading.pos < 200:
                reading.advance()

        with self.assertRaises(TimeLimitError):
            reading.speculate("p", production)

    def test_the_deadline_is_quiet_within_the_limit(self):
        deadline = Deadline(lambda: 0, limit=10)
        reading = cursor("a " * 200, poll=deadline.check)
        for _ in range(200):
            reading.advance()
        self.assertEqual(reading.pos, 200)


class AnyTokens(unittest.TestCase):
    def test_random_streams_give_a_result_or_a_refusal(self):
        rng = random.Random(20261223)
        words = ["a", "(", ")", "<", ">", "[", "]", "class", "+", ";", "1"]
        for _ in range(300):
            text = " ".join(
                rng.choice(words) for _ in range(rng.randint(0, 12))
            )
            reading = cursor(text)
            try:
                while rng.random() < 0.9:
                    reading.speculate(
                        "p",
                        lambda: (reading.advance(), reading.expect("a"))[1],
                    )
                    reading.accept(rng.choice(words))
            except RefusalError as refusal:
                self.assertIn(refusal.kind, KINDS)
            self.assertLessEqual(reading.pos, len(reading.tokens))
