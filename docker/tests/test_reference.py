"""The reference results for the schema validator (test strategy, section 4): for 30 invalid files, the checker reports
the same failing paths as the official JSON Schema validator did in one run (tools/reference_run.py). The official run is
not repeated here; its results are recorded in testdata/reference/expected.json."""
import json
import unittest
from pathlib import Path

from composecheck.schema import pin
from composecheck.schema.validator import tree_problems
from composecheck.yaml.parser import parse

REFERENCE = Path(__file__).resolve().parent.parent / "testdata" / "reference"


def checker_paths(path: Path):
    """The failing paths as the checker reports them, with the normalisation in tools/reference_run.py."""
    tree = parse(path.read_bytes()).tree
    found = set()
    for problem in tree_problems(tree):
        if problem.message.startswith(("is not allowed here", "duplicates an earlier item")):
            found.add(problem.path.rsplit("/", 1)[0] if "/" in problem.path else "")
        else:
            found.add(problem.path)
    return sorted(found)


class TheReferenceResults(unittest.TestCase):
    def setUp(self):
        self.recorded = json.loads((REFERENCE / "expected.json").read_text(encoding="utf-8"))

    def test_the_run_used_the_pinned_schema(self):
        self.assertEqual(self.recorded["versions"]["schemaSha256"], pin.SHA256)

    def test_there_are_thirty_invalid_files_and_each_is_invalid(self):
        self.assertEqual(len(self.recorded["failingPaths"]), 30)
        for name, paths in self.recorded["failingPaths"].items():
            with self.subTest(file=name):
                self.assertTrue(paths)

    def test_the_checker_reports_the_same_failing_paths_as_the_official_validator(self):
        for name, paths in self.recorded["failingPaths"].items():
            with self.subTest(file=name):
                self.assertEqual(checker_paths(REFERENCE / "invalid" / name), paths)


if __name__ == "__main__":
    unittest.main()
