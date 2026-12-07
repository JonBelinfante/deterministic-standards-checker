# python-kind: test
"""The release tools (Dockerfile decision 007).

bump_version, release_pack, release and plugin_install. They are tested
without git, gh or claude: the tools take the folder to work in, and the
commands are run against fakes.
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import mock
import unittest

from tools import bump_version, release_common, release_pack, release_text

DOCKER = Path(bump_version.ROOT)
CURRENT = bump_version.current_version(DOCKER)
# a version above the current one, whatever it is
NEXT = str(int(CURRENT.split(".")[0]) + 1) + ".0.0"


def make_root(directory: Path) -> Path:
    """Make a small copy of docker/ with what the bump reads and writes.

    Args:
        directory: Where to make the copy.

    Returns:
        The folder of the copy.
    """
    for relative, _, _ in bump_version.PLACES + bump_version.README_PLACES:
        target = directory / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DOCKER / relative, target)
    (directory / "dockerfilecheck" / "data").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        DOCKER / "dockerfilecheck/data/rules.json",
        directory / "dockerfilecheck/data/rules.json",
    )
    golden = directory / "testdata/golden/CMP-ENV-001"
    golden.mkdir(parents=True)
    (golden / "clauses.txt").write_text(
        "a\tb\tc\td\n\ne\tf\tg\th\n", encoding="utf-8"
    )
    (directory / "CHANGELOG.md").write_text(
        "# Changelog\n\n## Unreleased\n\n- Something changed.\n\n## "
        + CURRENT + " (1 January 2026)\n\nOld.\n",
        encoding="utf-8",
    )
    return directory


class TheRootReadme(unittest.TestCase):
    """The root README states the Dockerfile version in three places.

    The bump raises them (they are places of its own, and the plan test
    above proves it), so this test fails if a place is missing or out of
    date.
    """

    def test_it_names_the_current_compose_release_and_example_output(self):
        text = (DOCKER.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"`dockerfile-v{CURRENT}`", text)
        self.assertIn(f"dockerfilecheck {CURRENT};", text)


class _BumpCase(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        # beside a copy of the root README
        self.root = make_root(Path(self._dir.name) / "flavour")

    def tearDown(self):
        self._dir.cleanup()


class TheBump(_BumpCase):
    """The bump of the version."""

    def test_the_plan_raises_the_root_readme_and_the_date_of_its_release_row(
        self
    ):
        readme = bump_version.plan(self.root, NEXT, "2026-12-01", 7, "")[
            "../README.md"
        ]
        self.assertIn(f"`dockerfile-v{NEXT}` (1 December 2026)", readme)
        self.assertIn(f"dockerfilecheck {NEXT};", readme)
        self.assertIn(
            f"`dockerfile-v{NEXT}` (Dockerfile standard version", readme
        )

    def test_a_first_release_dates_its_heading_and_keeps_the_version(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## "
            + CURRENT + " (in preparation; the date is set later)\n\nFirst.\n",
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
            changes["CHANGELOG.md"],
        )
        self.assertIn(
            "Previous release: none", changes[f"docs/releases/{CURRENT}.md"]
        )

    def test_a_first_release_is_refused_after_one_or_at_another_version(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## " + CURRENT + " (in preparation)\n\nFirst.\n",
            encoding="utf-8",
        )
        for version, tag in ((CURRENT, "dockerfile-v0.0.1"), (NEXT, "")):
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
            changes["CHANGELOG.md"],
        )
        record = changes[f"docs/releases/{NEXT}.md"]
        self.assertIn("Previous release: none", record)
        self.assertIn("- Something changed.", record)
        self.assertIn("52 rules · 2 clauses · 7 tests", record)
        self.assertIn("- None.", record)

    def test_a_version_that_is_not_higher_or_not_three_numbers_is_refused(
        self
    ):
        for bad in (CURRENT, "0.0.9", "1.0", "x"):
            with self.assertRaises(bump_version.ReleaseError, msg=bad):
                bump_version.plan(self.root, bad, "2026-12-01", 1, "")


class TheBumpEdges(_BumpCase):
    """What the bump refuses and keeps."""

    def test_an_empty_unreleased_section_is_refused(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\nNothing yet.\n\n## "
            + CURRENT + " (x)\n",
            encoding="utf-8",
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_two_unreleased_sections_or_an_existing_heading_are_refused(self):
        with self.assertRaises(bump_version.ReleaseError):
            release_text.roll_changelog(
                "## Unreleased\n\nx\n\n## Unreleased\n\ny\n",
                NEXT,
                "2026-12-01",
            )
        with self.assertRaises(bump_version.ReleaseError):
            release_text.roll_changelog(
                f"## Unreleased\n\nx\n\n## {NEXT} (d)\n", NEXT, "2026-12-01"
            )

    def test_an_existing_record_is_refused(self):
        (self.root / "docs/releases").mkdir(parents=True)
        (self.root / f"docs/releases/{NEXT}.md").write_text(
            "x", encoding="utf-8"
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_disagreeing_places_stop_the_plan(self):
        path = self.root / "dockerfilecheck/version.py"
        path.write_text(
            f'__version__ = "{CURRENT}"\n# again: __version__ = "{CURRENT}"\n',
            encoding="utf-8",
        )
        with self.assertRaises(bump_version.ReleaseError):
            bump_version.plan(self.root, NEXT, "2026-12-01", 1, "")

    def test_a_dev_version_is_not_a_release(self):
        (self.root / "dockerfilecheck/version.py").write_text(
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
        done = subprocess.run(
            [sys.executable, "-B", "-m", "tools.bump_version", "--check"],
            cwd=DOCKER,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(
            (done.returncode, done.stdout.strip()),
            (0, f"every place states {bump_version.current_version(DOCKER)}"),
        )
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "tools.bump_version",
                "--version",
                "0.0.1",
                "--dry-run",
            ],
            cwd=DOCKER,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(done.returncode, 1)
        self.assertIn("not higher", done.stderr)

    def test_the_dates_read_in_words(self):
        self.assertEqual(
            release_text.long_date("2026-11-20"), "20 November 2026"
        )


class ThePack(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.out = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def test_the_pack_text_lists_the_files_and_the_build(self):
        text = release_pack.pack_text(
            "# Release 9.9.9\n",
            "9.9.9",
            {
                "files": [("a.pyz", "abc")],
                "commit": "",
                "python": "3.9",
                "platform": "test",
            },
        )
        self.assertIn("dockerfile-v9.9.9", text)
        self.assertIn("| `a.pyz` | `abc` |", text)
        self.assertIn("Commit: `unknown`", text)

    def test_a_missing_record_or_build_is_named(self):
        with self.assertRaises(release_pack.ReleaseError) as caught:
            release_pack.build(DOCKER, "9.9.9", self.out)
        self.assertIn("9.9.9.md is missing", str(caught.exception))
        records = self.out / "records"
        records.mkdir()
        (records / "9.9.9.md").write_text(
            "# Release 9.9.9\n", encoding="utf-8"
        )
        with self.assertRaises(release_pack.ReleaseError) as caught:
            release_pack.build(DOCKER, "9.9.9", self.out, records)
        self.assertIn("not built yet", str(caught.exception))

    def test_the_pack_is_written_with_a_trail(self):
        records = self.out / "records"
        records.mkdir()
        (records / "9.9.9.md").write_text(
            "# Release 9.9.9\n", encoding="utf-8"
        )
        for name in (
            "dockerfilecheck.pyz",
            "dockerfilecheck.pyz.sha256",
            "dockerfile-standard-plugin-9.9.9.tar.gz",
        ):
            (self.out / name).write_bytes(b"x")
        pack, trail = release_pack.build(DOCKER, "9.9.9", self.out, records)
        self.assertIn("## The build", Path(pack).read_text(encoding="utf-8"))
        self.assertEqual(
            json.loads(Path(trail).read_text(encoding="utf-8"))["result"],
            "conforms",
        )

    def test_a_trail_that_does_not_conform_stops_the_pack(self):
        root = self.out / "root"
        (root / "testdata/comfort").mkdir(parents=True)
        (root / "testdata/comfort/bad.Dockerfile").write_bytes(
            b"services: [\n"
        )
        with mock.patch.object(release_pack.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess(
                [], 1, "findings", ""
            )
            with self.assertRaises(release_pack.ReleaseError):
                release_pack.write_trail(root, self.out / "t.json")

    def test_the_command_line_reports_a_problem(self):
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "tools.release_pack",
                "--version",
                "9.9.9",
                "--out",
                self._dir.name,
            ],
            cwd=DOCKER,
            capture_output=True,
            text=True,
         check=False, timeout=120)
        self.assertEqual(done.returncode, 1)
        self.assertIn("release_pack:", done.stderr)

    def test_run_gives_nothing_when_a_command_fails(self):
        done = release_common.git(DOCKER, "no-such-command")
        self.assertNotEqual(done.returncode, 0)
