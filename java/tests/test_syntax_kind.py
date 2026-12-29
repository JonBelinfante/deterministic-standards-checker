# python-kind: test
"""The declaration on the first line (Java decision 002)."""

import random
import unittest

from javacheck.syntax.kind import KINDS, read_kind


class TheThreeKinds(unittest.TestCase):
    def test_each_kind_is_read(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.assertEqual(
                    read_kind(f"// java-kind: {kind}\npackage a;\n"), kind
                )

    def test_the_line_may_be_the_whole_text(self):
        self.assertEqual(read_kind("// java-kind: library"), "library")

    def test_a_line_end_of_any_kind_ends_the_line(self):
        for end in ("\n", "\r", "\r\n"):
            with self.subTest(end=repr(end)):
                self.assertEqual(
                    read_kind(f"// java-kind: test{end}class A {{ }}"), "test"
                )

    def test_the_kind_wins_in_a_file_that_does_not_parse(self):
        self.assertEqual(
            read_kind("// java-kind: application\n}}} ((("), "application"
        )


class WhatIsNoDeclaration(unittest.TestCase):
    def test_each_near_miss(self):
        for text in (
            "",
            "\n// java-kind: library\n",
            " // java-kind: library\n",
            "// java-kind: library \n",
            "// java-kind: library\t\n",
            "// java-kind: library extra\n",
            "// java-kind:  library\n",
            "// java-kind:library\n",
            "//java-kind: library\n",
            "// Java-Kind: library\n",
            "// java-kind: Library\n",
            "// java-kind: LIBRARY\n",
            "// java-kind: libraries\n",
            "// java-kind: \n",
            "// java-kind:\n",
            "// java-kind: app\n",
            "/* java-kind: library */\n",
            "/// java-kind: library\n",
            "# java-kind: library\n",
            "// python-kind: library\n",
            "// java-kind: library\x0c\n",
            "// java-kind: library\u00a0\n",
            "\ufeff// java-kind: library\n",
        ):
            with self.subTest(text=text[:30]):
                self.assertIsNone(read_kind(text))

    def test_a_second_line_is_not_the_first(self):
        self.assertIsNone(read_kind("package a;\n// java-kind: library\n"))

    def test_a_kind_is_never_inferred(self):
        self.assertIsNone(
            read_kind("public class ATest { public static void main() { } }\n")
        )

    def test_random_text_gives_a_kind_or_none(self):
        generator = random.Random(2)
        pieces = (
            "// java-kind: ",
            "library",
            "test",
            "application",
            " ",
            "\n",
            "\r",
            "x",
            "//",
        )
        for _ in range(500):
            text = "".join(
                generator.choice(pieces)
                for _ in range(generator.randint(0, 8))
            )
            self.assertIn(read_kind(text), (None, *KINDS))
