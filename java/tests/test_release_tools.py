# python-kind: test
"""The release tools: bump_version and release_text.

They are tested without git: the tools take the folder to work in,
and the commands are run against fakes.
"""

import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

from tools import bump_version, release_facts, release_text
from tools.release_common import ReleaseError, reference_files

ROOT = bump_version.ROOT
CURRENT = bump_version.current_version(ROOT)
NEXT = f"{int(CURRENT.split('.')[0]) + 1}.0.0"
DATE = "2026-12-01"
CHANGELOG = (f"# Changelog\n\n## Unreleased\n\n- Something changed.\n\n"
             f"## {CURRENT} (1 January 2026)\n\nOld.\n")


def make_root(folder: Path) -> Path:
    """Copy what the bump reads and writes into a folder.

    Args:
        folder: The folder.

    Returns:
        The folder.
    """
    for relative, _, _ in bump_version.PLACES:
        target = folder / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    data = folder / "javacheck" / "data"
    data.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / bump_version.RULES_FILE,
                    folder / bump_version.RULES_FILE)
    golden = folder / "testdata" / "golden" / "JAV-FAKE-001"
    golden.mkdir(parents=True)
    (golden / "clauses.txt").write_text("a\n\nb\n", encoding="utf-8")
    (folder / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    return folder


class TheText(unittest.TestCase):
    def test_a_date_is_written_in_words(self):
        self.assertEqual(release_text.long_date(DATE), "1 December 2026")

    def test_the_unreleased_section_becomes_the_release(self):
        text, body = release_text.roll_changelog(CHANGELOG, NEXT, DATE)
        self.assertEqual(body, "- Something changed.")
        self.assertIn(f"## Unreleased\n\nNothing yet.\n\n## {NEXT} "
                      "(1 December 2026)\n\n- Something changed.", text)

    def test_an_empty_or_missing_section_is_refused(self):
        for text in (CHANGELOG.replace("- Something changed.",
                                       "Nothing yet."),
                     CHANGELOG.replace("## Unreleased", "## Later"),
                     CHANGELOG + "\n## Unreleased\n"):
            with self.subTest(text=text), self.assertRaises(ReleaseError):
                release_text.roll_changelog(text, NEXT, DATE)

    def test_a_version_that_has_a_heading_is_refused(self):
        with self.assertRaises(ReleaseError):
            release_text.roll_changelog(CHANGELOG, CURRENT, DATE)

    def test_a_first_release_dates_its_heading(self):
        text = (f"# Changelog\n\n## {CURRENT} (in preparation; later)\n\n"
                "First.\n")
        rolled, body = release_text.date_first_heading(text, CURRENT, DATE)
        self.assertIn(f"## {CURRENT} (1 December 2026)\n\nFirst.", rolled)
        self.assertEqual(body, "First.")

    def test_a_first_release_needs_one_heading_in_preparation(self):
        with self.assertRaises(ReleaseError):
            release_text.date_first_heading(CHANGELOG, CURRENT, DATE)

    def test_the_record_lists_the_decisions_or_none(self):
        numbers = {"standard": 1, "constitution": 1, "rules": 2,
                   "clauses": 3, "tests": 4}
        full = release_text.Release(NEXT, DATE, "java-v1.0.0", "Body.",
                                    numbers, [("001-a.md", "Title")])
        empty = release_text.Release(NEXT, DATE, "", "Body.", numbers, [])
        self.assertIn("[Title](../decisions/001-a.md)",
                      release_text.record(full))
        text = release_text.record(empty)
        self.assertIn("Previous release: none", text)
        self.assertIn("- None.", text)
        self.assertIn("Decisions since the start", text)


class TheBump(unittest.TestCase):
    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.root = make_root(Path(self._folder.name))

    def tearDown(self):
        self._folder.cleanup()

    def test_the_real_places_agree(self):
        self.assertEqual(bump_version.place_problems(ROOT, CURRENT), [])

    def test_the_plan_raises_every_place_and_writes_the_record(self):
        changes = bump_version.plan(self.root, NEXT, DATE, 7, "")
        self.assertIn(f'__version__ = "{NEXT}"',
                      changes[bump_version.VERSION_FILE])
        self.assertIn("## Unreleased", changes["CHANGELOG.md"])
        self.assertIn("rules", changes[f"docs/releases/{NEXT}.md"])

    def test_a_place_that_disagrees_is_refused(self):
        path = self.root / bump_version.VERSION_FILE
        path.write_text('__version__ = "9.9.9"\n', encoding="utf-8")
        with self.assertRaises(ReleaseError):
            bump_version.plan(self.root, "10.0.0", DATE, 7, "")

    def test_a_version_that_is_not_higher_or_not_numbers_is_refused(self):
        for version in (CURRENT, "x", "1.2"):
            with (
                self.subTest(version=version),
                self.assertRaises(ReleaseError),
            ):
                bump_version.plan(self.root, version, DATE, 7, "")

    def test_a_first_release_keeps_the_version(self):
        text = f"# Changelog\n\n## {CURRENT} (in preparation)\n\nFirst.\n"
        (self.root / "CHANGELOG.md").write_text(text, encoding="utf-8")
        changes = bump_version.plan(self.root, CURRENT, DATE, 7, "",
                                    first=True)
        self.assertEqual(sorted(changes),
                         ["CHANGELOG.md", f"docs/releases/{CURRENT}.md"])

    def test_a_first_release_is_refused_after_another_or_with_a_new_version(
        self,
    ):
        text = f"# Changelog\n\n## {CURRENT} (in preparation)\n\nFirst.\n"
        (self.root / "CHANGELOG.md").write_text(text, encoding="utf-8")
        for version, tag in ((CURRENT, "java-v0.0.1"), (NEXT, "")):
            with (
                self.subTest(version=version),
                self.assertRaises(ReleaseError),
            ):
                bump_version.plan(self.root, version, DATE, 7, tag,
                                  first=True)

    def test_an_existing_record_is_refused(self):
        record = self.root / "docs" / "releases" / f"{NEXT}.md"
        record.parent.mkdir(parents=True)
        record.write_text("x", encoding="utf-8")
        with self.assertRaises(ReleaseError):
            bump_version.plan(self.root, NEXT, DATE, 7, "")

    def test_the_facts_count_rules_and_clauses(self):
        found = bump_version.facts(self.root)
        self.assertEqual(found["clauses"], 2)
        data = json.loads((self.root / bump_version.RULES_FILE).read_text(
            encoding="utf-8"))
        self.assertEqual(found["standard"], data["standard"]["version"])

    def test_a_missing_changelog_heading_and_a_wrong_count_are_seen(self):
        (self.root / "CHANGELOG.md").write_text("# Changelog\n",
                                                encoding="utf-8")
        path = self.root / bump_version.VERSION_FILE
        path.write_text("", encoding="utf-8")
        with self.assertRaises(ReleaseError):
            bump_version.check(self.root)
        (self.root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
        path.write_text(f'__version__ = "{CURRENT}"\n__version__ = "0.0.1"\n',
                        encoding="utf-8")
        self.assertEqual(len(bump_version.check(self.root)), 2)

    def test_a_place_that_states_another_version_is_named(self):
        other = self.root / "other.txt"
        other.write_text(f'__version__ = "{CURRENT}"\n'.replace(
            CURRENT, "0.0.1"), encoding="utf-8")
        places = (*bump_version.PLACES,
                  ("other.txt", bump_version.IN_PACKAGE, 1))
        with mock.patch.object(bump_version, "PLACES", places):
            found = bump_version.check(self.root)
        self.assertTrue(any("says 0.0.1" in line for line in found))

    def test_all_files_are_written_or_none(self):
        changes = {"a/one.txt": "1", "two.txt": "2"}
        bump_version.write_all(self.root, changes)
        written = self.root / "a" / "one.txt"
        self.assertEqual(written.read_text(encoding="utf-8"), "1")
        with (
            mock.patch.object(Path, "write_text",
                              side_effect=OSError("full")),
            self.assertRaises(OSError),
        ):
            bump_version.write_all(self.root, {"x.txt": "x"})
        self.assertFalse((self.root / "x.txt.bump").exists())

    def test_the_tests_are_counted(self):
        self.assertGreater(bump_version.count_tests(ROOT), 1000)


class TheReferenceFiles(unittest.TestCase):
    def test_they_are_listed_below_their_folders_in_order(self):
        with tempfile.TemporaryDirectory() as folder:
            deep = Path(folder) / "com" / "example"
            deep.mkdir(parents=True)
            (deep / "B.java").write_text("b", encoding="utf-8")
            (Path(folder) / "A.java").write_text("a", encoding="utf-8")
            (Path(folder) / "note.txt").write_text("n", encoding="utf-8")
            found = reference_files(Path(folder), ".java")
        self.assertEqual(found, ["A.java", "com/example/B.java"])

    def test_the_comfort_files_of_the_project_are_found(self):
        found = reference_files(ROOT / "testdata" / "comfort", ".java")
        self.assertIn("com/example/comfort/Shape.java", found)


class TheGitSteps(unittest.TestCase):
    def test_a_tree_without_git_is_not_clean_and_has_no_previous_tag(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertFalse(bump_version.clean_tree(Path(folder)))
            self.assertEqual(bump_version.previous_tag(Path(folder)), "")
            self.assertEqual(
                bump_version.decisions_since(Path(folder), ""), [])

    def test_the_decisions_added_since_a_tag_are_listed(self):
        diff = mock.Mock(stdout="java/docs/decisions/001-a.md\n")
        top = mock.Mock(stdout="/top\n")
        with tempfile.TemporaryDirectory() as folder:
            note = Path(folder) / "java" / "docs" / "decisions"
            note.mkdir(parents=True)
            (note / "001-a.md").write_text("# A title\n\nText.\n",
                                           encoding="utf-8")
            top = mock.Mock(stdout=folder + "\n")
            with mock.patch.object(release_facts, "git",
                                   side_effect=[diff, top]):
                found = bump_version.decisions_since(ROOT, "java-v1.0.0")
        self.assertEqual(found, [("001-a.md", "A title")])


class TheBumpCommand(unittest.TestCase):
    def run_tool(self, *arguments: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
            mock.patch.object(sys, "argv", ["bump", *arguments]),
        ):
            code = bump_version.main()
        return code, out.getvalue(), err.getvalue()

    def test_check_reports_the_current_version(self):
        with mock.patch.object(bump_version, "check", return_value=[]):
            code, out, _ = self.run_tool("--check")
        self.assertEqual((code, out), (0, f"every place states {CURRENT}\n"))

    def test_check_reports_a_fault(self):
        with mock.patch.object(bump_version, "check",
                               return_value=["a fault"]):
            code, out, _ = self.run_tool("--check")
        self.assertEqual((code, out), (1, "a fault\n"))

    def test_a_missing_version_is_refused(self):
        code, _, err = self.run_tool()
        self.assertEqual(code, 1)
        self.assertIn("--version is required", err)

    def test_a_dirty_tree_is_refused(self):
        with mock.patch.object(bump_version, "clean_tree",
                               return_value=False):
            code, _, err = self.run_tool("--version", NEXT)
        self.assertEqual(code, 1)
        self.assertIn("not clean", err)

    def test_a_dry_run_names_the_files_and_writes_nothing(self):
        planned = {"b.txt": "b", "a.txt": "a"}
        with (
            mock.patch.object(bump_version, "plan", return_value=planned),
            mock.patch.object(bump_version, "count_tests",
                              return_value=1),
            mock.patch.object(bump_version, "write_all") as write,
        ):
            code, out, _ = self.run_tool("--version", NEXT, "--dry-run")
        self.assertEqual((code, out),
                         (0, "would change a.txt\nwould change b.txt\n"))
        write.assert_not_called()

    def test_the_files_are_written_when_it_is_not_a_dry_run(self):
        with (
            mock.patch.object(bump_version, "plan",
                              return_value={"a.txt": "a"}),
            mock.patch.object(bump_version, "count_tests",
                              return_value=1),
            mock.patch.object(bump_version, "clean_tree",
                              return_value=True),
            mock.patch.object(bump_version, "write_all") as write,
        ):
            code, out, _ = self.run_tool("--version", NEXT)
        self.assertEqual((code, out), (0, "changed a.txt\n"))
        write.assert_called_once()

    def test_a_failed_write_is_reported(self):
        with (
            mock.patch.object(bump_version, "plan",
                              return_value={"a.txt": "a"}),
            mock.patch.object(bump_version, "count_tests",
                              return_value=1),
            mock.patch.object(bump_version, "clean_tree",
                              return_value=True),
            mock.patch.object(bump_version, "write_all",
                              side_effect=OSError("full")),
        ):
            code, _, err = self.run_tool("--version", NEXT)
        self.assertEqual(code, 1)
        self.assertIn("full", err)
