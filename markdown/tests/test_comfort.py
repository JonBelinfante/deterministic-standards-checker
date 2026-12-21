# python-kind: test
"""The comfort files pass every rule (AC13; test strategy section 6).

The first file is the example of the standard's section "What good looks
like", word for word. `make py-run` checks the same files.
"""

import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from markdowncheck import cli

ROOT = Path(__file__).resolve().parent.parent
COMFORT = ROOT / "testdata" / "comfort"
STANDARD = ROOT / "docs" / "markdown-standard.md"
ENCODING = "utf-8"
FILES = ["count-lines.md", "project-guide.md"]
RULE_COUNT = 17
OPENING_FENCE = "````markdown\n"
CLOSING_FENCE = "````\n"


def _run(root: Path, *options: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(
        ["check", "--root", str(root), *options, *FILES], out=out, err=err
    )
    return code, out.getvalue(), err.getvalue()


def _example_of_the_standard() -> str:
    text = STANDARD.read_text(encoding=ENCODING)
    start = text.index(OPENING_FENCE) + len(OPENING_FENCE)
    return text[start:text.index(CLOSING_FENCE, start)]


class _Copy(unittest.TestCase):
    """A test that works on a copy of the comfort files."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in FILES:
            shutil.copy(COMFORT / name, self.root / name)


class TheComfortFiles(unittest.TestCase):
    def test_the_folder_holds_exactly_the_listed_files(self):
        self.assertEqual(sorted(path.name for path in COMFORT.glob("*")),
                         FILES)

    def test_every_file_passes_every_rule(self):
        code, out, err = _run(COMFORT, "--format", "json")
        self.assertEqual(code, 0, out + err)
        verdict = json.loads(out)
        self.assertEqual(verdict["result"], "conforms")
        self.assertEqual(verdict["header"]["rulesChecked"], RULE_COUNT)
        self.assertEqual(
            [item["path"] for item in verdict["files"]], FILES
        )

    def test_no_file_has_a_finding(self):
        verdict = json.loads(_run(COMFORT, "--format", "json")[1])
        for item in verdict["files"]:
            with self.subTest(file=item["path"]):
                self.assertEqual(item["result"], "conforms")
                self.assertEqual(item["findings"], [])

    def test_every_rule_is_applied_or_not_applicable_on_each_file(self):
        verdict = json.loads(_run(COMFORT, "--format", "json")[1])
        for item in verdict["files"]:
            with self.subTest(file=item["path"]):
                judged = item["rulesApplied"] + item["rulesNotApplicable"]
                self.assertEqual(len(judged), RULE_COUNT)
                self.assertEqual(len(set(judged)), RULE_COUNT)

    def test_the_text_verdict_says_conforms_for_each_file(self):
        code, out, _ = _run(COMFORT)
        self.assertEqual(code, 0)
        for name in FILES:
            self.assertIn(
                f"{name}: conforms to the Markdown standard", out
            )

    def test_the_same_run_gives_the_same_bytes(self):
        self.assertEqual(
            _run(COMFORT, "--format", "json"),
            _run(COMFORT, "--format", "json"),
        )

    def test_the_first_file_is_the_example_of_the_standard(self):
        text = (COMFORT / FILES[0]).read_text(encoding=ENCODING)
        self.assertEqual(text, _example_of_the_standard())


class AComfortFileThatIsChanged(_Copy):
    """A fault written into a comfort file gives its finding."""

    def test_the_copy_passes_before_it_is_changed(self):
        self.assertEqual(_run(self.root)[0], 0)

    def test_a_trailing_space_gives_a_finding(self):
        path = self.root / FILES[0]
        text = path.read_text(encoding=ENCODING)
        path.write_text(text.replace("# Count lines", "# Count lines "),
                        encoding=ENCODING, newline="")
        code, out, _ = _run(self.root, "--format", "json")
        self.assertEqual(code, 1)
        verdict = json.loads(out)
        self.assertEqual(verdict["result"], "does-not-conform")
        self.assertEqual(verdict["files"][1]["result"], "conforms")
        self.assertEqual(
            [found["rule"] for found in verdict["files"][0]["findings"]],
            ["MKD-FILE-004"],
        )

    def test_a_skipped_heading_level_gives_a_finding(self):
        path = self.root / FILES[0]
        text = path.read_text(encoding=ENCODING)
        path.write_text(text.replace("## Use", "#### Use"),
                        encoding=ENCODING, newline="")
        code, out, _ = _run(self.root, "--format", "json")
        self.assertEqual(code, 1)
        found = json.loads(out)["files"][0]["findings"]
        self.assertEqual([item["rule"] for item in found], ["MKD-HEAD-003"])
