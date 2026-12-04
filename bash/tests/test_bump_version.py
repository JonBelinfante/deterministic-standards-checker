# python-kind: test
"""Test the version bump (decision 022).

The version bump (decision 022): every place that states the version
moves together, or nothing moves.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

from bashcheck.version import VERSION
from tools import bump_version as bump

REPO = bump.REPO


class EveryPlaceStatesTheCurrentVersion(unittest.TestCase):
    def test_the_repository_is_consistent(self):
        self.assertEqual(bump.check(REPO), [])

    def test_the_plugin_and_the_checker_agree(self):
        self.assertEqual(bump.current_version(REPO), VERSION)


def leftovers(root):
    """Find the temporary files of a bump under a folder.

    Args:
        root: The folder.

    Returns:
        Their names.
    """
    found = []
    for walked in os.walk(root):
        found.extend(name for name in walked[2] if name.endswith(".bump"))
    return found


class _BumpCase(unittest.TestCase):
    """Work on a copy of the repository set to version 1.2.3.

    Works on a copy of the repository's files set to version 1.2.3, so
    it never depends on the real version.
    """

    OLD = "1.2.3"
    NEW = "1.3.0"
    CHANGELOG_BODY = "**A change.**\n\n- One thing.\n"

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        files = {
            relative for relative, _, _ in bump.PLACES + bump.README_PLACES
        } | {bump.CHANGELOG, "bash/bashcheck/data/rules.json"}
        for relative in files:
            target = str(Path(self.root, relative))
            Path(target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(str(Path(REPO, relative)), target)
        for relative, pattern, _ in bump.PLACES + bump.README_PLACES:
            text = bump.read(self.root, relative)
            with open(
                str(Path(self.root, relative)), "w", encoding="utf-8"
            ) as handle:
                handle.write(
                    bump.rewrite(text, pattern, self.OLD, "2026-11-13")
                )
        os.makedirs(str(Path(self.root, "bash/testdata/golden/BSH-X-001")))
        with open(
            str(Path(self.root, "bash/testdata/golden/BSH-X-001/clauses.txt")),
            "w",
            encoding="utf-8",
        ) as handle:
            handle.write("a\nb\n")
        self.set_changelog(
            "# Changelog\n\n## Unreleased\n\n"
            + self.CHANGELOG_BODY
            + f"\n## {self.OLD} (13 November 2026)\n\nOld.\n"
        )

    def tearDown(self):
        self.folder.cleanup()

    def set_changelog(self, text):
        with open(
            str(Path(self.root, bump.CHANGELOG)), "w", encoding="utf-8"
        ) as handle:
            handle.write(text)

    def plan(self, version=None, tests=1000, tag="v1.2.3"):
        return bump.plan(
            self.root,
            self.NEW if version is None else version,
            "2026-11-14",
            tests,
            tag,
        )

    def apply(self, changes):
        for relative, text in changes.items():
            target = str(Path(self.root, relative))
            Path(target).parent.mkdir(parents=True, exist_ok=True)
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(text)


class TheBump(_BumpCase):
    """Move the copy to a new version, and check what is written."""

    def test_every_place_moves_to_the_new_version_and_stays_consistent(self):
        """Check every place moves to the new version and stays.

        Check that every place moves to the new version and the tree is
        consistent again.
        """
        self.apply(self.plan())
        self.assertEqual(bump.current_version(self.root), self.NEW)
        self.assertEqual(bump.check(self.root), [])

    def test_the_release_row_of_the_root_readme_gets_the_new_version_and_date(
        self,
    ):
        self.assertIn(
            f"| Bash | `v{self.NEW}` (14 November 2026)",
            self.plan()["README.md"],
        )

    def test_a_first_release_dates_its_heading_and_keeps_the_version(self):
        self.set_changelog(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## "
            f"{self.OLD} (in preparation; the date is set "
            "later)\n\nFirst.\n"
        )
        changes = bump.plan(
            self.root, self.OLD, "2026-11-14", 5, "", first=True
        )
        self.assertEqual(
            sorted(changes), [bump.CHANGELOG, f"{bump.RELEASES}/{self.OLD}.md"]
        )
        self.assertIn(
            f"## {self.OLD} (14 November 2026)\n\nFirst.",
            changes[bump.CHANGELOG],
        )
        self.assertIn(
            "Previous release: none", changes[f"{bump.RELEASES}/{self.OLD}.md"]
        )

    def test_a_first_release_is_refused_if_released_or_versions_differ(self):
        """Check a first release is refused if released or versions.

        Check that a first release is refused when a release exists or
        the version differs.
        """
        self.set_changelog(
            f"# Changelog\n\n## {self.OLD} (in preparation)\n\nFirst.\n"
        )
        for version, tag in ((self.OLD, "v1.0.0"), (self.NEW, "")):
            with self.assertRaises(bump.ReleaseError, msg=(version, tag)):
                bump.plan(self.root, version, "2026-11-14", 5, tag, first=True)

    def test_a_first_release_needs_its_in_preparation_heading(self):
        with self.assertRaises(bump.ReleaseError):
            bump.plan(self.root, self.OLD, "2026-11-14", 5, "", first=True)

    def test_the_changelog_is_rolled_and_keeps_what_was_under_unreleased(self):
        text = self.plan()[bump.CHANGELOG]
        self.assertIn(
            f"## Unreleased\n\nNothing yet.\n\n## {self.NEW} (14 "
            "November 2026)\n\n**A change.**",
            text,
        )
        self.assertEqual(text.count("## Unreleased"), 1)
        self.assertIn(f"## {self.OLD} (13 November 2026)", text)

    def test_the_release_record_states_the_facts(self):
        record = self.plan(tests=1294)[f"bash/docs/releases/{self.NEW}.md"]
        self.assertIn(f"# Release {self.NEW}", record)
        self.assertIn("Previous release: v1.2.3", record)
        self.assertIn("2 clauses · 1,294 tests", record)
        self.assertIn("**A change.**", record)
        self.assertIn(f"release-pack-{self.NEW}.md", record)

    def test_writing_creates_the_releases_folder_and_leaves_no_temporary_file(
        self,
    ):
        bump.write_all(self.root, self.plan())
        self.assertTrue(
            Path(self.root, f"bash/docs/releases/{self.NEW}.md").is_file()
        )
        left = leftovers(self.root)
        self.assertEqual(left, [])
        self.assertEqual(bump.check(self.root), [])

    def test_a_write_that_fails_part_way_changes_nothing(self):
        changes = self.plan()
        before = bump.read(self.root, "README.md")
        blocker = str(
            Path(self.root, "bash/docs/releases")
        )  # a file where a folder is needed: the last write cannot be made
        with open(blocker, "w", encoding="utf-8") as handle:
            handle.write("not a folder")
        with self.assertRaises(OSError):
            bump.write_all(self.root, changes)
        self.assertEqual(bump.read(self.root, "README.md"), before)
        self.assertEqual(bump.current_version(self.root), self.OLD)
        left = leftovers(self.root)
        self.assertEqual(left, [])

    def test_a_plan_changes_nothing_on_disk(self):
        before = bump.read(self.root, "bash/bashcheck/version.py")
        self.plan()
        self.assertEqual(
            bump.read(self.root, "bash/bashcheck/version.py"), before
        )


class TheBumpRefusals(_BumpCase):
    """Check what the bump refuses, and what it reads from the tags."""

    def test_a_version_that_is_not_higher_is_refused(self):
        for version in ("1.2.3", "1.2.2", "1.1.9", "0.9.9"):
            with (
                self.subTest(version=version),
                self.assertRaises(bump.ReleaseError),
            ):
                self.plan(version)

    def test_numbers_are_compared_as_numbers_not_text(self):
        self.assertTrue(bump.as_tuple("1.10.0") > bump.as_tuple("1.9.0"))
        self.apply(self.plan("1.10.0"))
        self.assertEqual(bump.current_version(self.root), "1.10.0")

    def test_a_malformed_version_is_refused(self):
        for version in ("1", "1.2", "v1.2.3", "1.2.3.4", "one.two.three", ""):
            with (
                self.subTest(version=version),
                self.assertRaises(bump.ReleaseError),
            ):
                self.plan(version)

    def test_a_changelog_with_nothing_to_release_is_refused(self):
        self.set_changelog(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## "
            f"{self.OLD} (13 November 2026)\n\nOld.\n"
        )
        with self.assertRaises(bump.ReleaseError):
            self.plan()

    def test_a_changelog_without_an_unreleased_section_is_refused(self):
        self.set_changelog(
            f"# Changelog\n\n## {self.OLD} (13 November 2026)\n\nOld.\n"
        )
        with self.assertRaises(bump.ReleaseError):
            self.plan()

    def test_a_heading_for_the_new_version_is_refused(self):
        self.set_changelog(
            f"# Changelog\n\n## Unreleased\n\nX.\n\n## {self.NEW} "
            f"(1 January 2026)\n\n## {self.OLD} (13 November "
            "2026)\n"
        )
        with self.assertRaises(bump.ReleaseError):
            self.plan()

    def test_places_that_already_disagree_stop_the_bump(self):
        path = str(Path(self.root, "bash/plugin/.claude-plugin/plugin.json"))
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text.replace(self.OLD, "1.1.0"))
        with self.assertRaises(bump.ReleaseError) as caught:
            self.plan()
        self.assertIn("disagree", str(caught.exception))

    def test_a_place_that_no_longer_matches_stops_the_bump(self):
        path = str(Path(self.root, "README.md"))
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(
                re.sub(
                    r"\| Latest release \| `v\d+\.\d+\.\d+`",
                    "| Latest release | none",
                    text,
                )
            )
        with self.assertRaises(bump.ReleaseError):
            self.plan()

    def test_an_existing_record_is_refused(self):
        record = str(Path(self.root, f"bash/docs/releases/{self.NEW}.md"))
        Path(record).parent.mkdir(parents=True)
        with open(record, "w", encoding="utf-8") as handle:
            handle.write("x")
        with self.assertRaises(bump.ReleaseError):
            self.plan()

    def test_long_dates_do_not_depend_on_the_locale(self):
        self.assertEqual(
            bump.release_text.long_date("2026-01-05"), "5 January 2026"
        )
        self.assertEqual(
            bump.release_text.long_date("2026-11-14"), "14 November 2026"
        )

    def test_without_a_previous_tag_there_are_no_decisions_to_list(self):
        self.assertEqual(bump.decisions_since(self.root, ""), [])

    def test_the_previous_tag_is_a_bash_tag_not_that_of_another_flavour(self):
        root = Path(self.root)
        steps = (
            ["init", "-q"],
            ["add", "."],
            [
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@example.com",
                "commit",
                "-q",
                "-m",
                "x",
            ],
            ["tag", "v1.0.0"],
            ["tag", "compose-v1.0.0"],
        )
        for step in steps:
            subprocess.run(
                ["git", *step],
                cwd=root,
                check=True,
                capture_output=True,
                timeout=600,
            )
        self.assertEqual(bump.previous_tag(root), "v1.0.0")
