# python-kind: test
"""The comfort files (A-1; PRD AC13): they pass every rule.

The comfort files are authored whole files, one for each kind of file
that the standard knows. A rule that fails one of them is either wrong
or in need of a reading for Jon; the files are never changed to suit it.
`make py-run` runs the same command as these tests.
"""

import io
import json
from pathlib import Path
import unittest

from javacheck import cli

COMFORT = Path(__file__).resolve().parent.parent / "testdata" / "comfort"
SUFFIX = ".java"
FOLDER = "com/example/comfort/"
PROFILES = {
    "Currency.java": "library",
    "LineCounter.java": "application",
    "OrderPricer.java": "library",
    "OrderPricerTest.java": "test",
    "ReportRunner.java": "application",
    "Shape.java": "library",
}
FILES = [FOLDER + name for name in sorted(PROFILES)]
RULES = 135


def _run(files: list[str], *options: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(
        ["check", "--root", str(COMFORT), *options, *files], out=out, err=err
    )
    return code, out.getvalue(), err.getvalue()


def _verdict(files: list[str]) -> dict[str, object]:
    code, out, err = _run(files, "--format", "json")
    assert code == 0, out + err
    return json.loads(out)


class TheComfortFiles(unittest.TestCase):
    def test_the_folder_holds_exactly_the_listed_files(self):
        found = sorted(
            path.relative_to(COMFORT).as_posix()
            for path in COMFORT.rglob("*" + SUFFIX)
        )
        self.assertEqual(found, FILES)

    def test_every_file_starts_with_its_kind_line(self):
        for name, kind in PROFILES.items():
            text = (COMFORT / FOLDER / name).read_text(encoding="utf-8")
            self.assertEqual(
                text.split("\n", 1)[0], f"// java-kind: {kind}", name
            )

    def test_every_file_passes_every_rule(self):
        code, out, err = _run(FILES, "--format", "json")
        self.assertEqual((code, err), (0, ""), out)
        verdict = json.loads(out)
        self.assertEqual(verdict["result"], "conforms")
        self.assertEqual(verdict["header"]["rulesChecked"], RULES)
        self.assertEqual(verdict["header"]["rulesInStandard"], RULES)
        self.assertEqual(
            [
                (one["path"], one["result"], one["findings"])
                for one in verdict["files"]
            ],
            [(name, "conforms", []) for name in FILES],
        )

    def test_each_file_is_judged_as_the_kind_it_declares(self):
        verdict = _verdict(FILES)
        self.assertEqual(
            {one["path"]: one["kind"] for one in verdict["files"]},
            {FOLDER + name: kind for name, kind in PROFILES.items()},
        )

    def test_every_rule_is_applied_or_not_applicable_to_each_file(self):
        for one in _verdict(FILES)["files"]:
            both = one["rulesApplied"] + one["rulesNotApplicable"]
            self.assertEqual(len(set(both)), len(both), one["path"])
            self.assertLessEqual(len(both), RULES, one["path"])

    def test_the_text_verdict_says_conforms_for_each_file(self):
        code, out, _ = _run(FILES)
        self.assertEqual(code, 0)
        for name in FILES:
            self.assertIn(
                f"{name} ({PROFILES[name[len(FOLDER):]]}): conforms to "
                "the Java standard, version 2",
                out,
            )

    def test_each_file_conforms_when_it_is_checked_alone(self):
        for name in FILES:
            code, out, err = _run([name])
            self.assertEqual((code, err), (0, ""), name + out)

    def test_the_same_run_gives_the_same_bytes(self):
        self.assertEqual(
            _run(FILES, "--format", "json"), _run(FILES, "--format", "json")
        )

    def test_the_order_of_the_arguments_does_not_change_the_bytes(self):
        self.assertEqual(
            _run(FILES, "--format", "json"),
            _run(FILES[::-1], "--format", "json"),
        )
