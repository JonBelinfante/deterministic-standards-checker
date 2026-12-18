# python-kind: test
"""The same files give the same bytes, however the checker is run.

PRD AC1 (byte-identical across runs and file orders) and AC2 (locale,
folder, environment, host and time change nothing), test strategy
section 3. Every test judges real files with every built rule, in the
text and in the JSON format, and compares bytes, never a summary. A run
that finds nothing would be the same on every machine, so each set of
files here fails in many rules, and a test says so.

The runs in this process give the first answer. Runs in separate
processes, each with its own environment and working folder, must give
the same bytes as that answer. Across interpreters and systems the
`compare` job of the workflow does the same on the corpus.
"""

import io
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import NamedTuple
import unittest

from markdowncheck import cli

PACKAGE_PARENT = Path(__file__).resolve().parent.parent
GOLDEN = PACKAGE_PARENT / "testdata" / "golden"
FORMATS = ("text", "json")
SUFFIX = ".md"
TIMEOUT = 300
# A file that is not UTF-8, and a file with a byte order mark.
NOT_UTF8 = b"# Title\n\n\xff\xfe broken\n"
WITH_BOM = b"\xef\xbb\xbf# Title\r\n\r\nText.\r\n"

# Names in ASCII only, so that any output encoding can write the path.
ASCII_FILES = {
    "Zed.md": b"# A\n\nText.\n",
    "alpha.md": (
        b"Title\n=====\n\n<!-- a note -->\n\nSee http://example.com now.\n\n"
        b"## Same\n\n## Same\n\n#### Deep  \n\n\ttabbed\n"
    ),
    "docs/b.md": b"# B\n\n# Second\n\n```\ncode\n```\n\n* item\n\n![](x)\n",
    "docs/c.md": b"# C\n\n[ref]: other.md\n\n| a | b |\n| - | - |\n",
    "bad.md": NOT_UTF8,
    "bom.md": WITH_BOM,
    "empty.md": b"",
    "z.md": b"## Z\n\n    indented\n\n~~~\ntilde\n~~~\n\n\n",
}
# The same set, and a name that is not ASCII, so that byte order shows.
FILES = ASCII_FILES | {"\u00e9.md": b"# E\n\nText.  \n"}


class Run(NamedTuple):
    """The result of one run of the checker.

    Attributes:
        code: The exit code.
        out: What was written to standard output.
        err: What was written to standard error.
    """

    code: int
    out: str
    err: str


def run_here(
    root: Path, names: list[str], output_format: str, clock=None
) -> Run:
    """Run the checker in this process.

    Args:
        root: The folder that the names are relative to.
        names: The file names, in the order to give them.
        output_format: `text` or `json`.
        clock: A clock in nanoseconds, or None for the default.

    Returns:
        The exit code and both streams.
    """
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(
        ["check", "--root", str(root), "--format", output_format, *names],
        clock=clock, out=out, err=err,
    )
    return Run(code, out.getvalue(), err.getvalue())


def run_apart(
    root: str,
    names: list[str],
    output_format: str,
    folder: Path,
    environment: dict[str, str] | None = None,
) -> tuple[int, bytes, bytes]:
    """Run the checker in a new process.

    Args:
        root: The `--root` argument, as written.
        names: The file names, in the order to give them.
        output_format: `text` or `json`.
        folder: The working folder of the process.
        environment: The whole environment of the process, besides the
            path to the checker.

    Returns:
        The exit code and both streams, as bytes.
    """
    env = {"PYTHONPATH": str(PACKAGE_PARENT)} | (environment or {})
    done = subprocess.run(
        [
            sys.executable, "-B", "-m", "markdowncheck", "check",
            "--root", root, "--format", output_format, *names,
        ],
        cwd=folder, env=env, capture_output=True, check=False,
        timeout=TIMEOUT,
    )
    return done.returncode, done.stdout, done.stderr


def write_files(
    root: Path, files: dict[str, bytes], names: list[str] | None = None
) -> None:
    """Write files, in the order given, under a root.

    Args:
        root: The folder to write into.
        files: The bytes of each file, by name.
        names: The order to write them in. By default, the order of
            `files`.
    """
    for name in names or list(files):
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(files[name])


def byte_order(names: list[str]) -> list[str]:
    """Sort names the way the checker does, by their UTF-8 bytes.

    Args:
        names: The names.

    Returns:
        The names in byte order.
    """
    return sorted(names, key=lambda name: name.encode("utf-8"))


def rules_that_fired(text: str) -> set[str]:
    """Name the rules that have a finding in a JSON verdict.

    Args:
        text: The verdict in JSON.

    Returns:
        The rule identifiers.
    """
    fired = set()
    for item in json.loads(text)["files"]:
        fired.update(found["rule"] for found in item["findings"])
    return fired


class Folder(unittest.TestCase):
    """A test case with a temporary folder holding the files."""

    files = FILES

    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.holder = Path(holder.name)
        self.root = self.holder / "root"
        self.root.mkdir()
        write_files(self.root, self.files)
        self.names = list(self.files)


class TheFilesAreWorthComparing(Folder):
    """The files fail in many rules, so equal bytes say something."""

    def test_the_run_does_not_conform(self):
        done = run_here(self.root, self.names, "json")
        self.assertEqual((done.code, done.err), (1, ""))

    def test_most_rules_find_something(self):
        fired = rules_that_fired(run_here(self.root, self.names, "json").out)
        self.assertGreaterEqual(len(fired), 12)

    def test_a_conforming_file_is_among_them(self):
        self.assertEqual(run_here(self.root, ["Zed.md"], "text").code, 0)


class RepeatedRuns(Folder):
    """The same run, again, in this process."""

    def test_two_runs_give_the_same_bytes(self):
        for output_format in FORMATS:
            with self.subTest(format=output_format):
                first = run_here(self.root, self.names, output_format)
                second = run_here(self.root, self.names, output_format)
                self.assertEqual(first, second)

    def test_the_clock_does_not_change_the_verdict(self):
        for output_format in FORMATS:
            plain = run_here(self.root, self.names, output_format)
            for step in (1, 1000):
                ticks = itertools.count(0, step)
                with self.subTest(format=output_format, step=step):
                    got = run_here(
                        self.root, self.names, output_format,
                        clock=lambda: next(ticks),
                    )
                    self.assertEqual(got, plain)


class FileOrder(Folder):
    """The order of the names, and of the files on disk."""

    def test_every_order_of_some_files_gives_the_same_bytes(self):
        names = ["z.md", "Zed.md", "docs/b.md", "\u00e9.md"]
        for output_format in FORMATS:
            expected = run_here(self.root, names, output_format)
            for order in itertools.permutations(names):
                with self.subTest(format=output_format, order=order):
                    got = run_here(self.root, list(order), output_format)
                    self.assertEqual(got, expected)

    def test_reversed_and_rotated_orders_give_the_same_bytes(self):
        middle = len(self.names) // 2
        orders = (
            self.names[::-1],
            self.names[middle:] + self.names[:middle],
            self.names[::2] + self.names[1::2],
            byte_order(self.names),
        )
        for output_format in FORMATS:
            expected = run_here(self.root, self.names, output_format)
            for order in orders:
                with self.subTest(format=output_format, order=order):
                    got = run_here(self.root, order, output_format)
                    self.assertEqual(got, expected)

    def test_a_file_named_twice_is_judged_once(self):
        for output_format in FORMATS:
            with self.subTest(format=output_format):
                once = run_here(self.root, self.names, output_format)
                twice = run_here(
                    self.root, self.names + self.names[:3], output_format
                )
                self.assertEqual(twice, once)

    def test_a_file_named_in_other_spellings_is_judged_once(self):
        spellings = ["./alpha.md", "docs/./b.md", "alpha.md", "docs//b.md"]
        once = run_here(self.root, ["alpha.md", "docs/b.md"], "json")
        self.assertEqual(run_here(self.root, spellings, "json"), once)

    def test_the_files_come_in_byte_order_of_their_paths(self):
        done = run_here(self.root, self.names[::-1], "json")
        paths = [item["path"] for item in json.loads(done.out)["files"]]
        self.assertEqual(paths, byte_order(self.names))
        # A capital letter sorts before a small one, and a non-ASCII
        # name sorts last: no locale and no case folding.
        self.assertLess(paths.index("Zed.md"), paths.index("alpha.md"))
        self.assertEqual(paths[-1], "\u00e9.md")

    def test_the_text_lists_the_files_in_the_same_order(self):
        done = run_here(self.root, self.names[::-1], "text")
        verdicts = [
            line.split(":", 1)[0]
            for line in done.out.splitlines()
            if "the Markdown standard, version" in line
        ]
        self.assertEqual(verdicts, byte_order(self.names))

    def test_the_order_of_writing_and_the_file_times_do_not_matter(self):
        other = self.holder / "other"
        other.mkdir()
        write_files(other, self.files, self.names[::-1])
        for tick, name in enumerate(self.names):
            os.utime(other / name, (tick * 86_400, 10**9 - tick * 3_600))
        for output_format in FORMATS:
            with self.subTest(format=output_format):
                self.assertEqual(
                    run_here(other, self.names, output_format),
                    run_here(self.root, self.names, output_format),
                )


class WhereItRuns(Folder):
    """The folder of the files and the working folder."""

    def test_another_folder_and_another_name_for_the_root(self):
        other = self.holder / "another name" / "deeper"
        other.mkdir(parents=True)
        write_files(other, self.files)
        for output_format in FORMATS:
            with self.subTest(format=output_format):
                self.assertEqual(
                    run_here(other, self.names, output_format),
                    run_here(self.root, self.names, output_format),
                )

    def test_the_root_is_not_in_the_output(self):
        for output_format in FORMATS:
            done = run_here(self.root, self.names, output_format)
            for place in (str(self.root), self.holder.name, str(self.holder)):
                with self.subTest(format=output_format, place=place):
                    self.assertNotIn(place, done.out + done.err)

    def test_the_root_may_be_spelled_in_other_ways(self):
        link = self.holder / "link"
        link.symlink_to(self.root, target_is_directory=True)
        spellings = (
            f"{self.root}/", f"{self.root}/.", f"{self.holder}/root/../root",
            str(link),
        )
        expected = run_here(self.root, self.names, "json")
        for spelling in spellings:
            with self.subTest(root=spelling):
                got = run_here(Path(spelling), self.names, "json")
                self.assertEqual(got, expected)

    def test_another_working_folder_gives_the_same_bytes(self):
        elsewhere = self.holder / "elsewhere"
        elsewhere.mkdir()
        for output_format in FORMATS:
            with self.subTest(format=output_format):
                expected = run_here(self.root, self.names, output_format)
                far = run_apart(
                    str(self.root), self.names, output_format, elsewhere
                )
                self.assertEqual(far[0], expected.code)
                self.assertEqual(far[1].decode("utf-8"), expected.out)
                self.assertEqual(far[2], b"")

    def test_a_relative_root_from_inside_it_gives_the_same_bytes(self):
        for output_format in FORMATS:
            with self.subTest(format=output_format):
                expected = run_here(self.root, self.names, output_format)
                near = run_apart(".", self.names, output_format, self.root)
                self.assertEqual(near[1].decode("utf-8"), expected.out)

    def test_a_relative_root_from_beside_it_gives_the_same_bytes(self):
        expected = run_here(self.root, self.names, "json")
        beside = run_apart("root", self.names, "json", self.holder)
        self.assertEqual(beside[1].decode("utf-8"), expected.out)

    def test_nothing_is_written_to_the_working_folder(self):
        elsewhere = self.holder / "elsewhere"
        elsewhere.mkdir()
        run_apart(str(self.root), self.names, "text", elsewhere)
        self.assertEqual(list(elsewhere.iterdir()), [])


# Each is the whole environment of a process, besides the path to the
# checker. The values that no machine has are the point: the output
# must not depend on any of them.
ENVIRONMENTS = {
    "an empty environment": {},
    "the C locale": {"LC_ALL": "C", "LANG": "C"},
    "the POSIX locale": {"LC_ALL": "POSIX"},
    "a Turkish locale": {
        "LC_ALL": "tr_TR.UTF-8", "LANG": "tr_TR.UTF-8", "LANGUAGE": "tr",
    },
    "a German locale": {"LANG": "de_DE.UTF-8", "LC_COLLATE": "de_DE.UTF-8"},
    "a locale with Unicode": {"LC_ALL": "C.UTF-8"},
    "a locale that does not exist": {"LC_ALL": "xx_XX.nowhere"},
    "another time zone": {"TZ": "Pacific/Kiritimati"},
    "a time zone with an offset": {"TZ": "America/St_Johns"},
    "another host and home": {
        "HOME": "/nonexistent/home", "USER": "nobody", "LOGNAME": "nobody",
        "HOSTNAME": "other-host.invalid", "PWD": "/nonexistent",
    },
    "hash seed 0": {"PYTHONHASHSEED": "0"},
    "hash seed 1": {"PYTHONHASHSEED": "1"},
    "the largest hash seed": {"PYTHONHASHSEED": "4294967295"},
    "a random hash seed": {"PYTHONHASHSEED": "random"},
    "a narrow terminal": {
        "COLUMNS": "20", "LINES": "5", "TERM": "dumb", "NO_COLOR": "1",
    },
    "a colour terminal": {
        "TERM": "xterm-256color", "FORCE_COLOR": "1", "CLICOLOR_FORCE": "1",
        "COLORTERM": "truecolor",
    },
    "warnings as errors": {"PYTHONWARNINGS": "error"},
    "asserts removed": {"PYTHONOPTIMIZE": "2"},
    "UTF-8 mode": {"PYTHONUTF8": "1"},
}
# Output encodings, tried on ASCII names only: a path that is not ASCII
# comes out differently (a defect raised in A-3). Cover it once fixed.
ENCODINGS = {
    "ASCII output": {"PYTHONIOENCODING": "ascii"},
    "Latin-1 output": {"PYTHONIOENCODING": "latin-1"},
    "UTF-8 output": {"PYTHONIOENCODING": "utf-8"},
    "UTF-8 mode off": {"PYTHONUTF8": "0", "LC_ALL": "C"},
}


class EnvironmentAndProcess(Folder):
    """New processes, each with an environment of its own."""

    def setUp(self):
        super().setUp()
        self.elsewhere = self.holder / "elsewhere"
        self.elsewhere.mkdir()

    def test_each_environment_gives_the_bytes_of_this_process(self):
        for output_format in FORMATS:
            expected = run_here(self.root, self.names, output_format)
            for name, environment in ENVIRONMENTS.items():
                with self.subTest(format=output_format, environment=name):
                    code, out, err = run_apart(
                        str(self.root), self.names, output_format,
                        self.elsewhere, environment,
                    )
                    self.assertEqual(code, expected.code)
                    self.assertEqual(out.decode("utf-8"), expected.out)
                    self.assertEqual(err, b"")

    def test_each_output_encoding_gives_the_same_bytes_for_ascii_names(self):
        names = list(ASCII_FILES)
        for output_format in FORMATS:
            expected = run_here(self.root, names, output_format)
            for name, environment in ENCODINGS.items():
                with self.subTest(format=output_format, encoding=name):
                    code, out, err = run_apart(
                        str(self.root), names, output_format,
                        self.elsewhere, environment,
                    )
                    self.assertEqual(code, expected.code)
                    self.assertEqual(out, expected.out.encode("ascii"))
                    self.assertEqual(err, b"")

    def test_two_separate_processes_give_the_same_bytes(self):
        for output_format in FORMATS:
            with self.subTest(format=output_format):
                first = run_apart(
                    str(self.root), self.names, output_format, self.elsewhere
                )
                second = run_apart(
                    str(self.root), self.names, output_format, self.holder
                )
                self.assertEqual(first, second)

    def test_the_order_of_the_names_does_not_matter_across_processes(self):
        first = run_apart(
            str(self.root), self.names, "json", self.elsewhere
        )
        second = run_apart(
            str(self.root), self.names[::-1], "json", self.elsewhere,
            {"PYTHONHASHSEED": "7"},
        )
        self.assertEqual(first, second)


class TheWholeGoldenFolder(unittest.TestCase):
    """Every golden sample, in one run, in several orders."""

    @classmethod
    def setUpClass(cls):
        cls.names = sorted(
            path.relative_to(GOLDEN).as_posix()
            for path in GOLDEN.rglob(f"*{SUFFIX}")
        )

    def test_there_are_samples_to_run(self):
        self.assertGreater(len(self.names), 100)

    def test_the_orders_give_the_same_bytes(self):
        third = len(self.names) // 3
        orders = (
            self.names[::-1],
            self.names[third:] + self.names[:third],
            self.names[::2] + self.names[1::2],
        )
        for output_format in FORMATS:
            expected = run_here(GOLDEN, self.names, output_format)
            self.assertIn(expected.code, (0, 1))
            self.assertEqual(expected.err, "")
            for number, order in enumerate(orders):
                with self.subTest(format=output_format, order=number):
                    got = run_here(GOLDEN, order, output_format)
                    self.assertEqual(got, expected)

    def test_a_separate_process_gives_the_same_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            code, out, err = run_apart(
                str(GOLDEN), self.names[::-1], "json", Path(folder),
                {"LC_ALL": "C", "PYTHONHASHSEED": "3"},
            )
        expected = run_here(GOLDEN, self.names, "json")
        self.assertEqual(code, expected.code)
        self.assertEqual(out.decode("utf-8"), expected.out)
        self.assertEqual(err, b"")
