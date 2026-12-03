# python-kind: test
"""Test the shared facts behind NAM-006, NAM-007 and FUN-004.

The shared facts behind NAM-006, NAM-007 and FUN-004: the word lists
(bashcheck/names.py) and what a function visibly does
(bashcheck/effects.py). See decision 018.
"""
import re
import unittest

from bashcheck import effects, names, outline
from bashcheck.catalogue import Catalogue

CATALOGUE = Catalogue.load()


def tree(text):
    """Parse a script into its tree.

    Args:
        text: The script.

    Returns:
        The tree.
    """
    return outline.parse(text)


def fn(text, name):
    """Give one function of a script.

    Args:
        text: The script.
        name: The function name.

    Returns:
        The function.
    """
    return effects.local_functions(tree(text))[name]


class TheWordLists(unittest.TestCase):
    def test_the_lists_are_fixed_and_can_not_be_changed_at_run_time(self):
        for words in (names.SHORT_WORDS, names.VAGUE_WORDS, names.READ_VERBS):
            self.assertIsInstance(words, frozenset)

    def test_the_short_words(self):
        self.assertEqual(
            sorted(names.SHORT_WORDS),
            sorted("at as by db id in ip is no of ok on or to up".split()),
        )

    def test_the_read_verbs(self):
        self.assertEqual(len(names.READ_VERBS), 13)

    def test_no_word_is_in_two_lists(self):
        self.assertFalse(names.SHORT_WORDS & names.VAGUE_WORDS)
        self.assertFalse(names.READ_VERBS & names.VAGUE_WORDS)

    def test_the_vague_words_are_lower_case_whole_words_and_not_tmp_or_temp(
        self,
    ):
        for word in names.VAGUE_WORDS:
            self.assertRegex(word, r"^[a-z]{2,}$")
        self.assertNotIn("tmp", names.VAGUE_WORDS)
        self.assertNotIn("temp", names.VAGUE_WORDS)
        self.assertNotIn("data", names.VAGUE_WORDS)


class TheListsMatchTheRuleTexts(unittest.TestCase):
    """Check the words the standard prints against the checker's.

    The standard prints the words; the checker holds them. They must be
    the same words.
    """

    @staticmethod
    def words_in(text):
        return re.findall(r"`([^`]+)`", text)

    def test_nam_006_lists_exactly_the_short_words(self):
        text = CATALOGUE.rule("NAM-006").text
        listed = {
            word
            for word in self.words_in(text)
            if re.fullmatch(r"[a-z]{2}", word)
        }
        self.assertEqual(listed, set(names.SHORT_WORDS))

    def test_nam_007_lists_exactly_the_vague_words(self):
        text = CATALOGUE.rule("NAM-007").text
        self.assertEqual(set(self.words_in(text)), set(names.VAGUE_WORDS))

    def test_fun_004_lists_exactly_the_read_verbs(self):
        text = CATALOGUE.rule("FUN-004").text
        inside = text[text.index("(") + 1 : text.index(")")]
        self.assertEqual(set(self.words_in(inside)), set(names.READ_VERBS))

    def test_fun_004_lists_exactly_the_commands_it_treats_as_effects(self):
        text = CATALOGUE.rule("FUN-004").text
        for command in effects.DELETERS | effects.STOPPERS | effects.RUNNERS:
            self.assertIn(f"`{command}`", text)


class TheWordsOfAName(unittest.TestCase):
    def test_parts_of_a_library_name(self):
        self.assertEqual(
            names.name_parts("strings::trim_text"), ["strings", "trim_text"]
        )
        self.assertEqual(names.name_parts("trim_text"), ["trim_text"])

    def test_words_across_parts(self):
        self.assertEqual(
            names.name_words("strings::trim_text"), ["strings", "trim", "text"]
        )
        self.assertEqual(names.name_words("read_config"), ["read", "config"])

    def test_empty_pieces_are_not_words(self):
        self.assertEqual(names.name_words("_ts"), ["ts"])
        self.assertEqual(names.name_words("get__value"), ["get", "value"])

    def test_the_read_verb_is_the_first_word_of_the_last_part(self):
        self.assertEqual(names.read_verb("check_cache"), "check")
        self.assertEqual(names.read_verb("report"), "report")
        self.assertEqual(names.read_verb("strings::get_total"), "get")
        self.assertIsNone(names.read_verb("strings::remove_files"))
        self.assertIsNone(names.read_verb("get::remove_files"))
        self.assertIsNone(names.read_verb("checkout_files"))
        self.assertIsNone(names.read_verb("remove_check"))


class WhatAFunctionVisiblyDoes(unittest.TestCase):
    def kinds(self, body):
        found = effects.direct_effects(fn(f"f() {{\n  {body}\n}}\n", "f"))
        return [(effect.kind, effect.what) for effect in found]

    def test_deleting(self):
        self.assertEqual(self.kinds("rm -rf x"), [(effects.DELETES, "rm")])
        self.assertEqual(
            self.kinds("find . -delete"), [(effects.DELETES, "find -delete")]
        )
        self.assertEqual(
            self.kinds("find . -exec rm {} +"),
            [(effects.DELETES, "find -exec rm")],
        )

    def test_both_find_flags_in_one_command_are_both_reported(self):
        self.assertEqual(len(self.kinds("find . -delete -exec rm {} +")), 2)

    def test_stopping(self):
        self.assertEqual(self.kinds("pkill x"), [(effects.STOPS, "pkill")])
        self.assertEqual(self.kinds("kill -0 1"), [])

    def test_running_code_it_cannot_see(self):
        self.assertEqual(self.kinds("eval x"), [(effects.RUNS_UNSEEN, "eval")])
        self.assertEqual(
            self.kinds("source x"), [(effects.RUNS_UNSEEN, "source")]
        )
        self.assertEqual(
            self.kinds('"${cmd[@]}"'), [(effects.RUNS_UNSEEN, '"${cmd[@]}"')]
        )

    def test_what_only_reads_is_nothing(self):
        for body in (
            "cat x",
            "wc -l x",
            "grep a b",
            "printf '%s\\n' x",
            "command -v x",
            "x=1",
            "local y",
            "find . -print",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.kinds(body), [])

    def test_the_effect_points_at_the_command(self):
        found = effects.direct_effects(fn("f() {\n  :\n  rm x\n}\n", "f"))
        self.assertEqual((found[0].node.line, found[0].node.col), (3, 3))


class TheFunctionsOfAFile(unittest.TestCase):
    def test_a_name_defined_twice_keeps_the_first_definition(self):
        found = effects.local_functions(
            tree("f() {\n  :\n}\nf() {\n  rm x\n}\n")
        )
        self.assertEqual(found["f"].line, 1)

    def test_calls_to_other_functions_of_the_file(self):
        parsed = tree("a() {\n  b\n  wc x\n}\nb() {\n  :\n}\n")
        functions = effects.local_functions(parsed)
        self.assertEqual(
            [
                (node.line, name)
                for node, name in effects.local_calls(
                    functions["a"], functions
                )
            ],
            [(2, "b")],
        )

    def test_a_call_to_itself_is_not_a_call_to_another_function(self):
        parsed = tree("a() {\n  a\n}\n")
        functions = effects.local_functions(parsed)
        self.assertEqual(effects.local_calls(functions["a"], functions), [])

    def test_reached_effects_follow_calls_and_stop_at_read_verbs(self):
        parsed = tree("step() {\n  get_x\n  rm a\n}\nget_x() {\n  rm b\n}\n")
        functions = effects.local_functions(parsed)
        found = effects.reached_effects("step", functions)
        self.assertEqual(
            [(effect.node.line, effect.what) for effect in found], [(3, "rm")]
        )  # get_x is judged on its own

    def test_reached_effects_of_an_unknown_name_is_nothing(self):
        self.assertEqual(effects.reached_effects("nothing", {}), [])
