# python-kind: test
"""The numbers and lists of standard.py agree with the standard."""
import builtins
from pathlib import Path
import re
import sys
import unicodedata
import unittest

from pythoncheck import standard

HERE = Path(__file__).resolve().parent.parent
DOCUMENT = HERE / "docs" / "python-standard.md"

# What the pinned list has that a later Python has dropped (decision
# 006).
REMOVED_IN_3_13 = {
    "_crypt", "_msi", "aifc", "audioop", "cgi", "cgitb", "chunk", "crypt",
    "imghdr", "lib2to3", "mailcap", "msilib", "nis", "nntplib", "ossaudiodev",
    "pipes", "sndhdr", "spwd", "sunau", "telnetlib", "uu", "xdrlib",
}
REMOVED_IN_3_14 = {"_compression"}


def _rows():
    found = {}
    for line in DOCUMENT.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\| ([A-Z]+-\d{3}) \| (.*)$", line)
        if match:
            found[match.group(1)] = match.group(2)
    return found


class TheCharacterLists(unittest.TestCase):
    def test_a_bidi_control_is_a_format_character(self):
        for char in standard.BIDI_CONTROLS:
            with self.subTest(char=hex(ord(char))):
                self.assertIn(unicodedata.category(char), ("Cf",))

    def test_the_bidi_controls_are_the_twelve_of_the_standard(self):
        self.assertEqual(len(standard.BIDI_CONTROLS), 12)

    def test_a_confusable_is_not_ascii_and_looks_like_ascii(self):
        for char, like in standard.CONFUSABLES.items():
            with self.subTest(char=hex(ord(char))):
                self.assertGreater(ord(char), 127)
                self.assertTrue(like.isascii() and like)

    def test_a_confusable_is_a_cyrillic_or_greek_letter_or_punctuation(self):
        for char in standard.CONFUSABLES:
            name = unicodedata.name(char)
            letter = name.startswith(("CYRILLIC", "GREEK"))
            punctuation = unicodedata.category(char) in ("Pi", "Pf", "Pd",
                                                         "Po", "Sm")
            with self.subTest(name=name):
                self.assertTrue(letter or punctuation)

    def test_each_cyrillic_and_greek_letter_is_one_that_looks_like_its_match(
        self,
    ):
        for char, like in standard.CONFUSABLES.items():
            name = unicodedata.name(char)
            if name.startswith(("CYRILLIC", "GREEK")) and len(like) == 1:
                with self.subTest(name=name):
                    self.assertEqual(like.isupper(), char.isupper())

    def test_the_list_has_the_letters_and_the_punctuation(self):
        found = {
            unicodedata.name(char).split()[0] for char in standard.CONFUSABLES
        }
        self.assertLessEqual({"CYRILLIC", "GREEK"}, found)
        self.assertIn("\u201c", standard.CONFUSABLES)


class TheSuppressions(unittest.TestCase):
    def test_each_suppression_is_in_its_rule_text(self):
        text = _rows()["HDR-005"].lower().replace(" ", "")
        for marker in standard.SUPPRESSIONS:
            with self.subTest(marker=marker):
                self.assertIn(marker.replace(":", ""), text.replace(":", ""))

    def test_the_text_names_no_more_than_the_list(self):
        text = _rows()["HDR-005"].replace("`", "").lower()
        named = text.split("tool, in any letter case:")[1].split("(")[0]
        found = [part.strip().replace(" ", "") for part in named.split(",")]
        self.assertEqual(
            sorted(name.replace(":", "") for name in found if name),
            sorted(match.replace(":", "") for match in standard.SUPPRESSIONS),
        )


class TheNumbers(unittest.TestCase):
    def test_each_number_is_in_its_rule_text(self):
        text = _rows()
        expected = {
            "FUNC-001": ("at most 8", "complexity"),
            "STRUCT-005": ("at most 500 lines", "file lines"),
            "FUNC-002": ("at most 40 lines", "function lines"),
            "FUNC-003": ("At most 5 parameters", "parameters"),
            "FUNC-004": ("at most 3", "nesting"),
            "FUNC-008": ("At most 4 `return`", "returns"),
            "ERR-006": ("at most 5 statements", "try body"),
            "CLS-001": ("At most 15 methods and 10 public", "class methods"),
            "RE-005": ("longer than 40 characters", "pattern length"),
            "LAY-005": ("longer than 79", "code line"),
            "LAY-006": ("longer than 72", "comment line"),
        }
        for rule, (words, name) in expected.items():
            with self.subTest(rule=rule):
                self.assertIn(words, text[rule])
                number = int(re.search(r"\d+", words).group())
                self.assertEqual(standard.THRESHOLDS[name], number)

    def test_the_numbers_that_need_no_name(self):
        self.assertIn("`0`, `1`, `-1` and `2`", _rows()["NUM-001"])
        self.assertEqual(standard.ALLOWED_NUMBERS, (0, 1, -1, 2))

    def test_a_string_is_repeated_at_most_twice(self):
        self.assertIn("at most twice", _rows()["NUM-002"])
        self.assertEqual(standard.THRESHOLDS["repeated string"], 2)

    def test_there_is_one_number_for_each_row_above(self):
        self.assertEqual(len(standard.THRESHOLDS), 13)


class TheLists(unittest.TestCase):
    def test_the_banned_modules_are_in_their_rule(self):
        for module in standard.BANNED_MODULES:
            with self.subTest(module=module):
                self.assertIn(f"`{module}`", _rows()["IMP-006"])

    def test_the_sensitive_words_and_endings_are_in_the_definition(self):
        text = DOCUMENT.read_text(encoding="utf-8") + _rows()["SEC-006"]
        for word in standard.SENSITIVE_WORDS | standard.CHECKSUM_ENDINGS:
            with self.subTest(word=word):
                self.assertIn(word, text)


class ThePinnedLists(unittest.TestCase):
    def test_the_standard_library_is_the_list_of_python_3_12(self):
        ours = set(standard.STANDARD_LIBRARY)
        theirs = set(sys.stdlib_module_names)
        if sys.version_info[:2] == (3, 12):
            self.assertEqual(ours, theirs)
        else:
            self.assertTrue(
                REMOVED_IN_3_13 >= ours - theirs
                or REMOVED_IN_3_14 | REMOVED_IN_3_13 >= ours - theirs
            )
            self.assertLessEqual(len(theirs - ours), 20)

    def test_a_module_that_a_later_python_adds_is_not_standard_library(self):
        self.assertNotIn("annotationlib", standard.STANDARD_LIBRARY)
        self.assertNotIn("compression", standard.STANDARD_LIBRARY)

    def test_a_module_that_python_3_13_removed_still_is(self):
        for name in ("telnetlib", "cgi", "pipes", "imghdr"):
            self.assertIn(name, standard.STANDARD_LIBRARY)

    def test_the_builtins_of_3_12_are_in_the_union(self):
        self.assertLessEqual(standard.BUILTINS_3_12, standard.BUILTINS_UNION)
        added = standard.BUILTINS_UNION - standard.BUILTINS_3_12
        self.assertEqual(added, {"PythonFinalizationError",
                                 "_IncompleteInputError"})

    def test_the_builtins_of_this_python_are_in_the_union(self):
        self.assertLessEqual(set(dir(builtins)), standard.BUILTINS_UNION)

    def test_the_builtins_of_3_12_are_the_list_of_python_3_12(self):
        if sys.version_info[:2] == (3, 12):
            self.assertEqual(set(dir(builtins)), standard.BUILTINS_3_12)
        else:
            self.assertLessEqual(standard.BUILTINS_3_12, set(dir(builtins)))
