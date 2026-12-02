# python-kind: test
"""The version bump of the release tools (Compose decision 015).

It is tested without git: the tool takes the folder to work in.
"""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from tools import bump_version, release_text

DOCKER = Path(bump_version.ROOT)
CURRENT = bump_version.current_version(DOCKER)
# A version above the current one, whatever it is.
NEXT = str(int(CURRENT.split(".")[0]) + 1) + ".0.0"
TIMEOUT = 120


def _make_root(directory: Path) -> Path:
    # A small copy of docker-compose/ with what the bump touches.
    for relative, _, _ in bump_version.PLACES + bump_version.README_PLACES:
        target = directory / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DOCKER / relative, target)
    (directory / "composecheck" / "data").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        DOCKER / "composecheck/data/rules.json",
        directory / "composecheck/data/rules.json"
    )
    golden = directory / "testdata/golden/CMP-ENV-001"
    golden.mkdir(parents=True)
    (golden / "clauses.txt").write_text(
        "a\tb\tc\td\n\ne\tf\tg\th\n", encoding="utf-8"
    )
    (
        directory / "CHANGELOG.md"
    ).write_text(
        "# Changelog\n\n## Unreleased\n\n- Something changed.\n\n## "
        + CURRENT
        + " (1 January 2026)\n\nOld.\n",
                                           encoding="utf-8")
    return directory


def _run_tool(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-B", "-m", *arguments],
        cwd=DOCKER,
        capture_output=True,
        text=True,
        check=False,
        timeout=TIMEOUT,
    )


class TheRootReadme(unittest.TestCase):
    """The root README states the Compose version in three places.

    The bump raises them (they are places of its own, and the plan test
    above proves it), so this test fails if a place is missing or out of
    date.
    """

    def test_it_names_the_current_compose_release_and_example_output(self):
        text = (DOCKER.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"`compose-v{CURRENT}`", text)
        self.assertIn(f"composecheck {CURRENT};", text)


class _RootCopy(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        # beside a copy of the root README
        self.root = _make_root(Path(self._dir.name) / "flavour")

    def tearDown(self):
        self._dir.cleanup()


class TheFirstRelease(_RootCopy):
    """A first release."""

    def test_the_plan_raises_the_readme_and_its_release_date(self):
        readme = bump_version.plan(
            self.root, NEXT, "2026-12-01", 7, ""
        )["../README.md"]
        self.assertIn(f"`compose-v{NEXT}` (1 December 2026)", readme)
        self.assertIn(f"composecheck {NEXT};", readme)
        self.assertIn(f"`compose-v{NEXT}` (Compose standard version", readme)

    def test_a_first_release_dates_its_heading_and_keeps_the_version(self):
        heading = f"## {CURRENT} (in preparation; the date is set later)"
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n"
            f"{heading}\n\nFirst.\n",
            encoding="utf-8",
        )
        changes = bump_version.plan(
            self.root, CURRENT, "2026-12-01", 7, "", first=True
        )
        self.assertEqual(
            sorted(changes), ["CHANGELOG.md", f"docs/releases/{CURRENT}.md"]
        )
        self.assertIn(
            f"## {CURRENT} (1 December 2026)\n\nFirst.",
            changes["CHANGELOG.md"]
        )
        self.assertIn(
            "Previous release: none", changes[f"docs/releases/{CURRENT}.md"]
        )

    def test_a_first_release_is_refused_when_not_the_first(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## " + CURRENT + " (in preparation)\n\nFirst.\n",
            encoding="utf-8"
        )
        for version, tag in ((CURRENT, "compose-v0.0.1"), (NEXT, "")):
            with self.assertRaises(
                bump_version.ReleaseError, msg=(version, tag)
            ):
                bump_version.plan(
                    self.root, version, "2026-12-01", 7, tag, first=True
                )

    def test_a_first_release_needs_its_in_preparation_heading(self):
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(
                self.root, CURRENT, "2026-12-01", 7, "", first=True
            )


class ThePlaces(_RootCopy):
    """The places that state the version."""

    def test_the_real_places_agree(self):
        self.assertEqual(bump_version.check(DOCKER), [])

    def test_a_place_that_disagrees_is_named(self):
        path = self.root / "plugin/.claude-plugin/plugin.json"
        path.write_text(
            path.read_text(encoding="utf-8").replace(CURRENT, "0.0.9"),
            encoding="utf-8",
        )
        [problem] = bump_version.check(self.root)
        self.assertIn(f"says 0.0.9, not {CURRENT}", problem)

    def test_a_missing_changelog_heading_is_named(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n", encoding="utf-8"
        )
        self.assertIn(
            f"no heading for {CURRENT}", bump_version.check(self.root)[0]
        )

    def test_the_plan_changes_every_place_and_rolls_the_changelog(self):
        changes = bump_version.plan(self.root, NEXT, "2026-12-01", 7, "")
        for relative, _, _ in bump_version.PLACES:
            self.assertIn(NEXT, changes[relative])
        self.assertIn(
            f"## Unreleased\n\nNothing yet.\n\n## {NEXT} (1 December 2026)",
            changes["CHANGELOG.md"]
        )
        record = changes[f"docs/releases/{NEXT}.md"]
        self.assertIn("Previous release: none", record)
        self.assertIn("- Something changed.", record)
        self.assertIn("43 rules · 2 clauses · 7 tests", record)
        self.assertIn("- None.", record)

    def test_a_version_not_higher_or_not_three_numbers_fails(self):
        for bad in (CURRENT, "0.0.9", "1.0", "x"):
            with self.assertRaises(bump_version.ReleaseError, msg=bad):
                bump_version.plan(self.root, bad, "2026-12-01", 1, "")


class TheBumpRefusals(_RootCopy):
    """What the bump refuses, and what it writes."""

    def test_an_empty_unreleased_section_is_refused(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## "
            + CURRENT
            + " (x)\n",
            encoding="utf-8"
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_two_unreleased_sections_or_an_existing_heading_are_refused(self):
        with self.assertRaises(bump_version.ReleaseError):
            release_text.roll_changelog(
                "## Unreleased\n\nx\n\n## Unreleased\n\ny\n",
                NEXT,
                "2026-12-01"
            )
        with self.assertRaises(bump_version.ReleaseError):
            release_text.roll_changelog(
                f"## Unreleased\n\nx\n\n## {NEXT} (d)\n", NEXT, "2026-12-01"
            )

    def test_an_existing_record_is_refused(self):
        (self.root / "docs/releases").mkdir(parents=True)
        (
            self.root / f"docs/releases/{NEXT}.md"
        ).write_text("x", encoding="utf-8")
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_disagreeing_places_stop_the_plan(self):
        path = self.root / "composecheck/version.py"
        path.write_text(
            f'__version__ = "{CURRENT}"\n# again: __version__ = "{CURRENT}"\n',
            encoding="utf-8"
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_a_dev_version_is_not_a_release(self):
        (self.root / "composecheck/version.py").write_text(
            f'__version__ = "{NEXT}-dev"\n', encoding="utf-8"
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.current_version(self.root)

    def test_write_all_writes_every_file(self):
        bump_version.write_all(self.root, {"a/b.txt": "x", "c.txt": "y"})
        self.assertEqual(
            (self.root / "a/b.txt").read_text(encoding="utf-8"), "x"
        )
        self.assertEqual(
            (self.root / "c.txt").read_text(encoding="utf-8"), "y"
        )
        self.assertFalse((self.root / "c.txt.bump").exists())

    def test_write_all_leaves_nothing_when_a_write_fails(self):
        (self.root / "blocked").write_text(
            "a file, not a folder", encoding="utf-8"
        )
        with self.assertRaises(OSError):
            bump_version.write_all(
                self.root, {"first.txt": "x", "blocked/second.txt": "y"}
            )
        self.assertFalse((self.root / "first.txt.bump").exists())

    def test_the_command_line_checks_and_dry_runs(self):
        done = _run_tool("tools.bump_version", "--check")
        self.assertEqual(
            (done.returncode, done.stdout.strip()),
            (0, f"every place states {bump_version.current_version(DOCKER)}")
        )
        done = _run_tool(
            "tools.bump_version", "--version", "0.0.1", "--dry-run"
        )
        self.assertEqual(done.returncode, 1)
        self.assertIn("not higher", done.stderr)

    def test_the_dates_read_in_words(self):
        self.assertEqual(
            release_text.long_date("2026-11-20"), "20 November 2026"
        )
