# python-kind: test
"""How the oracle tool runs: its inputs, its pins and its exit codes.

cmark is a fake that answers with XML written here by hand, and every
file the tool reads is in a temporary folder, except the committed pins.
"""

from collections.abc import Sequence
import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from tools import compare_cmark


def _document(inline: str) -> str:
    return (
        '<document sourcepos="1:1-1:3">'
        f'<paragraph sourcepos="1:1-1:3">{inline}</paragraph>'
        "</document>\n"
    )


def _paragraph_of(literal: str) -> str:
    return _document(f"<text>{literal}</text>")


_OTHER = _document("<code>x</code>")


class _Cmark:
    """A fake cmark: it answers with a version, and with XML by input.

    Attributes:
        answers: The XML it writes, by the bytes it is given.
        version: The version it says it is.
        calls: Each command it was asked to run, with the options.
    """

    def __init__(self, answers: dict[bytes, str], version: str = "0.31.2"):
        """Make a cmark that has not been asked anything.

        Args:
            answers: The XML to write, by the bytes that are given.
            version: The version to say it is.
        """
        self.answers = answers
        self.version = version
        self.calls: list[tuple[list[str], dict[str, object]]] = []

    def __call__(
        self, command: list[str], **options: object
    ) -> subprocess.CompletedProcess[bytes]:
        self.calls.append((command, options))
        if command[1:] == ["--version"]:
            said = f"cmark {self.version} - CommonMark converter\n"
        else:
            said = self.answers[options["input"]]
        return subprocess.CompletedProcess(command, 0, said.encode("utf-8"))


def _found(_name: str) -> str:
    return "/opt/bin/cmark"


def _missing(name: str) -> None:
    del name


def _silent(
    command: list[str], **_options: object
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.CompletedProcess(command, 0, b"")


def _latin(
    command: list[str], **_options: object
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.CompletedProcess(command, 0, b"\xff")


def _broken(command: list[str], **_options: object) -> None:
    raise PermissionError(f"{command[0]} is not allowed")


def _failing(command: list[str], **_options: object) -> None:
    raise subprocess.CalledProcessError(1, command)


def _slow(command: list[str], **_options: object) -> None:
    raise subprocess.TimeoutExpired(command, 60)


class _Flavour(unittest.TestCase):
    """A temporary flavour folder, with pins and two examples."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        (self.root / "tools").mkdir()
        (self.root / ".oracle").mkdir()
        self.pins = self.root / "tools" / "oracle-pins.json"
        self.spec = self.root / ".oracle" / "spec.json"
        patcher = mock.patch.multiple(
            compare_cmark, ROOT=self.root, PINS=self.pins, SPEC=self.spec
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.cmark = _Cmark(
            {b"one\n": _paragraph_of("one"), b"two\n": _paragraph_of("two")}
        )
        self.examples(["one\n", "two\n"])

    def pin(self, data: object) -> None:
        self.pins.write_text(json.dumps(data), encoding="utf-8")

    def examples(self, texts: Sequence[str]) -> None:
        entries = [
            {"example": number, "markdown": text}
            for number, text in enumerate(texts, start=1)
        ]
        self.raw(json.dumps(entries).encode("utf-8"), len(entries))

    def raw(self, data: bytes, count: int) -> None:
        self.spec.write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        self.pin(
            {"cmark": "0.31.2", "spec": {"sha256": digest, "examples": count}}
        )

    def sample(self, name: str, data: bytes) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def _run(self, which=_found, run=None) -> tuple[int, str, str]:
        output, errors = io.StringIO(), io.StringIO()
        with (
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(errors),
        ):
            code = compare_cmark.main([], run=run or self.cmark, which=which)
        return code, output.getvalue(), errors.getvalue()

    def _not_run(self, message: str, **options: object) -> None:
        code, output, errors = self._run(**options)
        self.assertEqual((code, output), (3, ""))
        self.assertIn("compare_cmark:", errors)
        self.assertIn(message, errors)


class WithoutCmark(_Flavour):
    """Nothing is compared without the pinned cmark."""

    def test_cmark_is_not_installed(self):
        self._not_run("cmark is not installed", which=_missing)
        self.assertEqual(self.cmark.calls, [])

    def test_cmark_is_another_version(self):
        for version in ("0.31.1", "0.30.0", "0.31.20"):
            with self.subTest(version):
                self.cmark.version = version
                self._not_run(f"and cmark {version} answered")

    def test_cmark_says_nothing(self):
        self._not_run("and nothing answered", run=_silent)

    def test_cmark_cannot_be_started(self):
        self._not_run("is not allowed", run=_broken)

    def test_cmark_fails(self):
        self._not_run("cmark failed", run=_failing)

    def test_cmark_takes_too_long(self):
        self._not_run("timed out", run=_slow)

    def test_cmark_does_not_write_utf8(self):
        self._not_run("cmark failed", run=_latin)

    def test_cmark_writes_what_is_no_xml(self):
        self.cmark.answers[b"one\n"] = "not finished <"
        code, _output, errors = self._run()
        self.assertEqual(code, 3)
        self.assertIn("cmark's XML cannot be read", errors)


class WithoutTheExamples(_Flavour):
    """Nothing is compared without the pins and the pinned examples."""

    def test_the_pins_are_missing(self):
        self.pins.unlink()
        self._not_run("oracle-pins.json cannot be read")

    def test_the_pins_are_not_json(self):
        self.pins.write_bytes(b"{")
        self._not_run("oracle-pins.json cannot be read")

    def test_the_pins_are_of_another_shape(self):
        cases = ([], {}, {"cmark": "0.31.2"}, {"spec": {}}, {"cmark": 31})
        for data in cases:
            with self.subTest(data=data):
                self.pin(data)
                self._not_run("does not pin cmark and the examples")

    def test_the_examples_are_missing(self):
        self.spec.unlink()
        self._not_run(".oracle/spec.json cannot be read")

    def test_no_hash_is_pinned_yet(self):
        self.pin({"cmark": "0.31.2", "spec": {"sha256": None, "examples": 2}})
        digest = hashlib.sha256(self.spec.read_bytes()).hexdigest()
        self._not_run(f"The file here has {digest}")

    def test_the_examples_are_not_the_pinned_ones(self):
        self.spec.write_bytes(b"[]")
        self._not_run(".oracle/spec.json has the SHA-256")

    def test_the_examples_are_not_json(self):
        self.raw(b"[", 1)
        self._not_run(".oracle/spec.json is not JSON")

    def test_the_examples_are_no_list(self):
        self.raw(b"{}", 0)
        self._not_run(".oracle/spec.json does not hold 0 examples")

    def test_there_are_too_few_examples(self):
        self.raw(b"[]", 652)
        self._not_run(".oracle/spec.json does not hold 652 examples")

    def test_an_entry_is_no_example(self):
        entries = ([1], [{}], [{"example": 1}], [{"markdown": "a"}])
        for data in entries:
            with self.subTest(data=data):
                self.raw(json.dumps(data).encode("utf-8"), 1)
                self._not_run(".oracle/spec.json holds what is no example")


class Comparing(_Flavour):
    """With the oracle, the exit code says whether the two agree."""

    def test_readings_that_agree(self):
        code, output, errors = self._run()
        self.assertEqual((code, errors), (0, ""))
        self.assertEqual(
            output,
            "compare_cmark: 2 alike, 0 with a known difference,"
            " 0 not compared, 0 differing\n",
        )

    def test_how_cmark_is_run(self):
        self._run()
        command, options = self.cmark.calls[1]
        self.assertEqual(
            command, ["/opt/bin/cmark", "--to", "xml", "--sourcepos"]
        )
        self.assertEqual(
            options,
            {
                "input": b"one\n",
                "capture_output": True,
                "check": True,
                "timeout": 60,
            },
        )

    def test_a_difference_that_is_not_known_fails(self):
        self.cmark.answers[b"two\n"] = _OTHER
        code, output, _errors = self._run()
        self.assertEqual(code, 1)
        self.assertIn("example 2: differs at block 1", output)
        self.assertIn("1 alike", output)
        self.assertIn("1 differing", output)

    def test_a_known_difference_does_not_fail(self):
        self.examples(["one\n", "a\rb\n"])
        self.cmark.answers[b"a\rb\n"] = _OTHER
        code, output, _errors = self._run()
        self.assertEqual(code, 0)
        self.assertIn("example 2: known difference: a lone CR", output)
        self.assertIn("1 alike, 1 with a known difference", output)

    def test_an_input_that_can_differ_and_does_not_is_alike(self):
        self.examples(["a\rb\n"])
        self.cmark.answers[b"a\rb\n"] = _paragraph_of("a b")
        code, output, _errors = self._run()
        self.assertEqual(code, 0)
        self.assertIn("1 alike, 0 with a known difference", output)

    def test_cmark_reads_the_decoded_text(self):
        self.examples([])
        self.sample("corpus/good/windows.md", b"\xef\xbb\xbfone\r\n")
        code, output, _errors = self._run()
        self.assertEqual(code, 0)
        self.assertIn("1 alike", output)
        self.assertEqual(self.cmark.calls[1][1]["input"], b"one\n")

    def test_a_file_that_is_not_utf8_is_not_compared(self):
        self.sample("corpus/failures/latin.md", b"caf\xe9\n")
        code, output, _errors = self._run()
        self.assertEqual(code, 0)
        self.assertIn(
            "corpus/failures/latin.md: not compared: not UTF-8", output
        )
        self.assertIn("2 alike, 0 with a known difference, 1 not", output)
        self.assertEqual(len(self.cmark.calls), 3)

    def test_the_flavours_files_are_inputs(self):
        self.examples([])
        names = [
            "testdata/comfort/first.md",
            "corpus/good/deep/second.md",
            "testdata/golden/MKD-HEAD-001/pass/third.md",
            "testdata/golden/MKD-HEAD-001/fail/fourth.md",
        ]
        for name in names:
            self.sample(name, b"one\n")
        self.sample("corpus/intent.json", b"{}")
        self.sample("docs/elsewhere.md", b"not an input\n")
        found = [source.name for source in compare_cmark.samples()]
        self.assertEqual(found, sorted(names))

    def test_a_file_that_cannot_be_read(self):
        (self.root / "corpus" / "folder.md").mkdir(parents=True)
        code, output, errors = self._run()
        self.assertEqual((code, output), (2, ""))
        self.assertIn("compare_cmark:", errors)

    def test_an_argument_is_refused(self):
        with (
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as refused,
        ):
            compare_cmark.main(["--all"], run=self.cmark, which=_found)
        self.assertEqual(refused.exception.code, 2)


class ThePins(unittest.TestCase):
    """The pins that are committed name the oracle of decision 007."""

    def test_the_version_and_the_number_of_examples(self):
        version, spec = compare_cmark.pins()
        self.assertEqual(version, "0.31.2")
        self.assertEqual(spec["examples"], 652)

    def test_a_hash_is_pinned_in_full_or_not_at_all(self):
        _version, spec = compare_cmark.pins()
        pinned = spec["sha256"]
        if pinned is not None:
            self.assertRegex(pinned, r"\A[0-9a-f]{64}\Z")
