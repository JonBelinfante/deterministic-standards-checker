# python-kind: test
"""The second mode of the tool that parses files: every rule (A-6)."""

import contextlib
import inspect
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from javacheck.rules import base
from tests.test_parse_files_support import GOOD, Fixtures
from tools import parse_files


def judge(folder, rules=None, clock=None):
    """Run the second mode on a folder.

    Args:
        folder: The folder.
        rules: The rules, or None for every rule.
        clock: The clock, or None.

    Returns:
        The exit code, the report and the standard error.
    """
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err):
        code = parse_files.run(
            Path(folder), out, parse_files.Judge(rules, clock)
        )
    return code, out.getvalue(), err.getvalue()


def raise_line():
    """Find the line of the `raise` in the rule that raises.

    Returns:
        The line number.
    """
    lines, first = inspect.getsourcelines(Raises.check)
    return first + next(
        number for number, line in enumerate(lines) if "raise " in line
    )


class Spy:
    """A rule that records the files it is given.

    Attributes:
        seen: The path, kind and bytes of each file it was given.
    """

    rule_id = "JAV-LAY-002"

    def __init__(self):
        """Start with nothing seen."""
        self.seen = []

    def check(self, source):
        """Record a file and find nothing.

        Args:
            source: The file.

        Returns:
            An outcome with no finding.
        """
        self.seen.append((source.path, source.profile, source.data))
        return base.Outcome(True, ())


class Raises:
    """A rule that raises."""

    rule_id = "JAV-LAY-002"

    def check(self, source):
        """Raise, with the text of the file in the message.

        Args:
            source: The file.

        Raises:
            RuntimeError: Always.
        """
        raise RuntimeError("boom " + source.text)


class Wrong:
    """A rule that answers with something that is not an outcome."""

    rule_id = "JAV-LAY-002"

    def check(self, source):
        """Answer with a string.

        Args:
            source: The file.

        Returns:
            A string.
        """
        return "no outcome" + source.path[:0]


class KindChoice(unittest.TestCase):
    """The kind line that the tool chooses."""

    def test_a_main_method_makes_an_application(self):
        data = b"class A { public static void main(String[] a) { } }"
        self.assertEqual(parse_files.kind_of("A.java", data), "application")

    def test_an_application_in_a_test_folder_is_an_application(self):
        data = b"class A { static void main(String[] a) { } }"
        path = "src/test/A.java"
        self.assertEqual(parse_files.kind_of(path, data), "application")

    def test_a_folder_named_test_or_tests_makes_a_test(self):
        paths = ("test/A.java", "src/tests/java/A.java", "a/test/b/C.java")
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(parse_files.kind_of(path, b""), "test")

    def test_look_alikes_make_a_library(self):
        for path in (
            "contest/A.java",
            "tests.java",
            "test.java",
            "Test/A.java",
            "TESTS/A.java",
            "src/testing/A.java",
            "A.java",
        ):
            with self.subTest(path=path):
                self.assertEqual(parse_files.kind_of(path, b""), "library")

    def test_a_main_look_alike_makes_a_library(self):
        data = (
            b"class A { void main(String[] a) { } "
            b"int static_void_main() { } }"
        )
        self.assertEqual(parse_files.kind_of("A.java", data), "library")

    def test_the_kind_line_is_added_first(self):
        self.assertEqual(
            parse_files.with_kind(b"class A { }\n", "library"),
            b"// java-kind: library\nclass A { }\n",
        )

    def test_the_line_ending_of_the_kind_line_is_lf(self):
        self.assertEqual(
            parse_files.with_kind(b"class A { }\r\n", "test"),
            b"// java-kind: test\nclass A { }\r\n",
        )

    def test_an_empty_file_gets_a_kind_line(self):
        self.assertEqual(
            parse_files.with_kind(b"", "library"), b"// java-kind: library\n"
        )

    def test_a_byte_order_mark_stays_first(self):
        self.assertEqual(
            parse_files.with_kind(b"\xef\xbb\xbfclass A { }", "library"),
            b"\xef\xbb\xbf// java-kind: library\nclass A { }",
        )

    def test_bytes_that_are_not_utf8_are_kept(self):
        self.assertEqual(
            parse_files.with_kind(b"\xff\xfe", "library"),
            b"// java-kind: library\n\xff\xfe",
        )


class Judging(Fixtures):
    """The second mode: every rule on a copy with a kind line."""

    def test_the_checker_sees_the_chosen_kind_and_the_bytes(self):
        self.put("src/test/ATest.java", b"class ATest { }\n")
        self.put("Main.java", b"class Main { static void main() { } }\n")
        self.put("Lib.java", b"class Lib { }\n")
        spy = Spy()
        code, out, _ = judge(self.root, [spy])
        self.assertEqual(code, 0)
        self.assertEqual(
            sorted(spy.seen),
            [
                (
                    "Lib.java",
                    "library",
                    b"// java-kind: library\nclass Lib { }\n",
                ),
                (
                    "Main.java",
                    "application",
                    b"// java-kind: application\n"
                    b"class Main { static void main() { } }\n",
                ),
                (
                    "src/test/ATest.java",
                    "test",
                    b"// java-kind: test\nclass ATest { }\n",
                ),
            ],
        )
        self.assertEqual(
            out, "files: 3\njudged: 3\nnot judged: 0\nskipped: 0\n"
        )

    def test_a_file_that_breaks_rules_is_still_judged(self):
        self.put("A.java", b"class a{int X;}\n")
        code, out, err = judge(self.root)
        self.assertEqual(
            (code, out, err),
            (0, "files: 1\njudged: 1\nnot judged: 0\nskipped: 0\n", ""),
        )

    def test_files_that_do_not_parse_or_decode_are_judged(self):
        self.put("Syntax.java", b"class A { int; }\n")
        self.put("Bytes.java", b"class A { } \xff\n")
        self.put("Newer.java", b"class A { void f() { int _ = 1; } }\n")
        self.put("Empty.java", b"")
        self.put("Bom.java", b"\xef\xbb\xbfclass A { }\n")
        self.put("Crlf.java", b"class A {\r\n}\r\n")
        code, out, _ = judge(self.root)
        self.assertEqual(
            (code, out),
            (0, "files: 6\njudged: 6\nnot judged: 0\nskipped: 0\n"),
        )

    def test_a_rule_that_raises_is_named_with_its_place_and_no_value(self):
        self.put("a/B.java", b"class B { }\n")
        self.put("b/C.java", b"class C { }\n")
        code, out, _ = judge(self.root, [Raises()])
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertEqual(
            lines[0],
            "a/B.java: exit 3: rule JAV-LAY-002 failed on a/B.java "
            f"(RuntimeError) [test_parse_files_rules.py:{raise_line()} check]",
        )
        self.assertTrue(
            lines[1].startswith("b/C.java: exit 3: rule JAV-LAY-002")
        )
        self.assertEqual(
            lines[2:], ["files: 2", "judged: 0", "not judged: 2", "skipped: 0"]
        )
        self.assertNotIn("class", out)

    def test_a_rule_that_gives_no_outcome_is_named(self):
        self.put("A.java", b"class A { }\n")
        code, out, _ = judge(self.root, [Wrong()])
        self.assertEqual(code, 1)
        self.assertEqual(
            out.splitlines()[0],
            "A.java: exit 3: rule JAV-LAY-002 did not return an outcome "
            "for A.java",
        )

    def test_the_time_limit_is_exit_3(self):
        self.put("A.java", b"class A { }\n")
        ticks = iter(range(0, 10**12, 6 * 10**9))
        code, out, _ = judge(self.root, [Spy()], lambda: next(ticks))
        self.assertEqual(code, 1)
        self.assertEqual(
            out.splitlines()[0],
            "A.java: exit 3: the time limit of 5 seconds was reached "
            "at A.java",
        )

    def test_the_folder_and_what_is_around_it_are_not_written(self):
        self.put("A.java", GOOD)
        self.put("b/test/B.java", b"class B { static void main() { } }\n")
        (self.top / "outside.java").write_bytes(b"{")
        before = self.snapshot()
        judge(self.root)
        self.assertEqual(self.snapshot(), before)

    def test_the_copy_is_made_in_a_temporary_folder_and_removed(self):
        self.put("a/A.java", GOOD)
        made = []
        real = tempfile.TemporaryDirectory

        def spy(*args, **kwargs):
            holder = real(*args, **kwargs)
            made.append(Path(holder.name))
            return holder

        with mock.patch.object(tempfile, "TemporaryDirectory", spy):
            judge(self.root)
        self.assertEqual(len(made), 1)
        self.assertFalse(made[0].exists())
        self.assertNotIn(self.top, made[0].parents)

    def test_only_files_under_the_folder_are_read_from_it(self):
        (self.top / "outside.java").write_bytes(b"{")
        self.put("A.java", GOOD)
        opened = []
        real = Path.read_bytes

        def spy(path):
            opened.append(path)
            return real(path)

        with mock.patch.object(Path, "read_bytes", spy):
            judge(self.root)
        self.assertEqual(
            [path for path in opened if self.top in path.parents],
            [self.root / "A.java"],
        )

    def test_a_link_is_not_followed(self):
        outside = self.top / "outside"
        outside.mkdir()
        (outside / "O.java").write_bytes(b"{")
        self.put("A.java", GOOD)
        os.symlink(outside / "O.java", self.root / "L.java")
        code, out, _ = judge(self.root)
        self.assertEqual(
            (code, out.splitlines()),
            (
                0,
                [
                    "L.java: skipped: symbolic link",
                    "files: 1",
                    "judged: 1",
                    "not judged: 0",
                    "skipped: 1",
                ],
            ),
        )

    def test_an_unreadable_file_is_exit_2(self):
        self.put("A.java", GOOD)
        with mock.patch.object(
            Path, "read_bytes", side_effect=PermissionError(13, "denied")
        ):
            code, out, err = judge(self.root)
        self.assertEqual((code, out, err), (2, "", "A.java: denied\n"))

    def test_the_report_does_not_depend_on_the_run(self):
        for name in ("z/Z.java", "b/B.java", "A.java"):
            self.put(name, b"class X { }\n")
        first = judge(self.root, [Raises()])
        second = judge(self.root, [Raises()])
        self.assertEqual(first, second)
        paths = [line.split(":")[0] for line in first[1].splitlines()[:3]]
        self.assertEqual(paths, ["A.java", "b/B.java", "z/Z.java"])

    def test_a_suppression_comment_is_not_honoured(self):
        text = b'// NOSONAR\n@SuppressWarnings("all") class a{}\n'
        self.put("A.java", text)
        spy = Spy()
        code, out, _ = judge(self.root, [spy])
        self.assertEqual((code, len(spy.seen)), (0, 1))
        self.assertIn("judged: 1", out)

    def test_a_folder_that_is_not_a_folder(self):
        code, out, err = judge(self.top / "none")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("not a folder", err)


class RulesEntry(Fixtures):
    """The command line of the second mode."""

    def test_main_runs_every_rule_with_the_flag(self):
        self.put("A.java", GOOD)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = parse_files.main(["--rules", str(self.root)])
        self.assertEqual(code, 0)
        self.assertEqual(
            out.getvalue(),
            "files: 1\njudged: 1\nnot judged: 0\nskipped: 0\n",
        )

    def test_the_default_mode_runs_no_rule(self):
        self.put("A.java", GOOD)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            parse_files.main([str(self.root)])
        self.assertIn("parsed: 1", out.getvalue())
        self.assertNotIn("judged", out.getvalue())
