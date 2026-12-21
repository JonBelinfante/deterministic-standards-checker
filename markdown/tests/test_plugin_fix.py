# python-kind: test
"""The fixer of the plugin changes only what has one right answer.

The fixer runs in a separate process, as Claude Code runs it, on a copy
of the built plugin. What it must still refuse is tested as well as
what it fixes.
"""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import build_plugin

SECONDS = 120
ENCODING = "utf-8"
NAME = "page.md"
FILE_NAME = "page.md"
BEFORE = (
    "# Title\n\n* one\n* two\n  + deep\n\n```\nplain\n```\n\n"
    "See https://example.com/a, and (http://x.org/p).\n"
)
AFTER = (
    "# Title\n\n- one\n- two\n  - deep\n\n```text\nplain\n```\n\n"
    "See <https://example.com/a>, and (<http://x.org/p>).\n"
)


class Runs(unittest.TestCase):
    """The built fixer, run on files in a folder of its own."""

    @classmethod
    def setUpClass(cls):
        cls._plugin = tempfile.TemporaryDirectory()
        build_plugin.build(Path(cls._plugin.name) / "out")
        cls.bin = Path(cls._plugin.name) / "out" / "markdown-standard" / "bin"

    @classmethod
    def tearDownClass(cls):
        cls._plugin.cleanup()

    def setUp(self):
        self._work = tempfile.TemporaryDirectory()
        self.root = Path(self._work.name).resolve()

    def tearDown(self):
        self._work.cleanup()

    def fix(self, *names: str, program: Path | None = None):
        """Run the fixer in the work folder.

        Args:
            *names: The file names.
            program: The fixer to run. The built one by default.

        Returns:
            The finished process.
        """
        script = program or self.bin / "fix.py"
        return subprocess.run(
            [sys.executable, "-B", str(script), "--root", str(self.root),
             *names],
            capture_output=True, text=True, check=False, timeout=SECONDS,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})

    def write(self, text: str, name: str = FILE_NAME) -> Path:
        """Write a file in the work folder.

        Args:
            text: Its text.
            name: Its name.

        Returns:
            Its path.
        """
        path = self.root / name
        path.write_bytes(text.encode(ENCODING))
        return path


class Fixing(Runs):
    """What the fixer changes."""

    def test_it_fixes_bullets_fences_and_urls_and_the_file_conforms(self):
        path = self.write(BEFORE)
        done = self.fix(NAME)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(path.read_text(encoding=ENCODING), AFTER)
        self.assertIn("MKD-BODY-002: 3", done.stdout)

    def test_a_second_run_changes_nothing(self):
        path = self.write(BEFORE)
        self.fix(NAME)
        again = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING), AFTER)
        self.assertIn("Nothing could be fixed", again.stdout)

    def test_it_writes_atx_for_a_one_line_setext_heading(self):
        path = self.write("Title\n=====\n\nSub\n---\n\ntext\n")
        self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING),
                         "# Title\n\n## Sub\n\ntext\n")

    def test_it_removes_a_mark_crlf_and_trailing_space(self):
        path = self.write("\ufeff# T\r\n\r\ntext \r\n\r\n\r\n")
        done = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING), "# T\n\ntext\n")
        self.assertEqual(done.returncode, 0)

    def test_it_keeps_one_blank_line_of_a_run(self):
        path = self.write("# T\n\n\n\ntext\n\n\nmore\n")
        done = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING),
                         "# T\n\ntext\n\nmore\n")
        self.assertEqual(done.returncode, 0)

    def test_it_leaves_blank_lines_inside_a_fence(self):
        text = "# T\n\n```text\na\n\n\nb\n```\n"
        path = self.write(text)
        done = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING), text)
        self.assertEqual(done.returncode, 0)

    def test_it_writes_a_bare_email_address_as_an_autolink(self):
        text = "# T\n\nMail jon@example.com. Or ann+x@mail.example.org.\n"
        path = self.write(text)
        done = self.fix(NAME)
        self.assertEqual(
            path.read_text(encoding=ENCODING),
            "# T\n\nMail <jon@example.com>. Or <ann+x@mail.example.org>.\n",
        )
        self.assertEqual(done.returncode, 0)

    def test_it_writes_blank_lines_around_a_table(self):
        path = self.write("# T\n| a |\n| - |\n| 1 |\n> q\n")
        done = self.fix(NAME)
        self.assertEqual(
            path.read_text(encoding=ENCODING),
            "# T\n\n| a |\n| - |\n| 1 |\n\n> q\n",
        )
        self.assertEqual(done.returncode, 0)

    def test_it_leaves_a_table_in_a_list_item_for_a_person(self):
        text = "# T\n\n- item\n  | a |\n  | - |\n"
        path = self.write(text)
        done = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING), text)
        self.assertEqual(done.returncode, 1)
        self.assertIn("MKD-BODY-005", done.stdout)

    def test_it_writes_a_compact_table_row_in_the_compact_style(self):
        path = self.write(
            "# T\n\n| Name | Role |\n|---|:-:|\n| Ann | Lead |\n"
            "|Bob|  |\n"
        )
        done = self.fix(NAME)
        self.assertEqual(
            path.read_text(encoding=ENCODING),
            "# T\n\n| Name | Role |\n| --- | :-: |\n| Ann | Lead |\n"
            "| Bob | |\n",
        )
        self.assertEqual(done.returncode, 0)

    def test_it_writes_a_tight_table_row_in_the_tight_style(self):
        path = self.write(
            "# T\n\n|Name|Role|\n|----|----|\n|Ann|Lead|\n| Bob | Dev |\n"
        )
        done = self.fix(NAME)
        self.assertEqual(
            path.read_text(encoding=ENCODING),
            "# T\n\n|Name|Role|\n|----|----|\n|Ann|Lead|\n|Bob|Dev|\n",
        )
        self.assertEqual(done.returncode, 0)

    def test_it_writes_a_table_row_in_a_block_quote_and_keeps_the_marker(
        self,
    ):
        path = self.write("# T\n\n> | Name | Role |\n> |---|---|\n")
        self.fix(NAME)
        self.assertEqual(
            path.read_text(encoding=ENCODING),
            "# T\n\n> | Name | Role |\n> | --- | --- |\n",
        )

    def test_it_leaves_an_aligned_table_for_a_person(self):
        text = (
            "# T\n\n| Name  | Role |\n| ----- | ---- |\n| Ann   | Lead |\n"
            "| Bob | Dev |\n"
        )
        path = self.write(text)
        done = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING), text)
        self.assertEqual(done.returncode, 1)
        self.assertIn("MKD-BODY-006", done.stdout)

    def test_a_possible_hard_break_is_left_and_reported(self):
        path = self.write("# T\n\none  \ntwo\n")
        done = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING),
                         "# T\n\none  \ntwo\n")
        self.assertEqual(done.returncode, 1)
        self.assertIn("MKD-FILE-004", done.stdout)

    def test_a_thematic_break_is_not_taken_for_a_bullet(self):
        path = self.write("# T\n\n* a\n\n* * *\n\n* b\n")
        self.fix(NAME)
        self.assertIn("* * *", path.read_text(encoding=ENCODING))


class Refusing(Runs):
    """What the fixer leaves alone."""

    def test_a_decision_is_left_to_the_person(self):
        text = "# T\n\n#### Skipped\n\n<div>x</div>\n"
        path = self.write(text)
        done = self.fix(NAME)
        self.assertEqual(path.read_text(encoding=ENCODING), text)
        self.assertEqual(done.returncode, 1)
        self.assertIn("MKD-HEAD-003", done.stdout)

    def test_a_file_that_is_not_utf8_is_not_touched(self):
        path = self.root / NAME
        path.write_bytes(b"# T\n\n\xff\xfe\n")
        self.fix(NAME)
        self.assertEqual(path.read_bytes(), b"# T\n\n\xff\xfe\n")

    def test_a_file_outside_the_root_is_refused(self):
        with tempfile.TemporaryDirectory() as other:
            outside = Path(other) / NAME
            outside.write_text("# T\n\n* a\n", encoding=ENCODING)
            link = self.root / "link.md"
            link.symlink_to(outside)
            done = self.fix("link.md")
            self.assertEqual(outside.read_text(encoding=ENCODING),
                             "# T\n\n* a\n")
        self.assertEqual(done.returncode, 2)

    def test_a_file_that_is_not_markdown_is_not_changed(self):
        path = self.root / "notes.txt"
        path.write_text("# T\n\n* a\n", encoding=ENCODING)
        self.fix("notes.txt")
        self.assertEqual(path.read_text(encoding=ENCODING), "# T\n\n* a\n")

    def test_no_file_name_is_a_usage_error(self):
        done = self.fix()
        self.assertEqual(done.returncode, 2)
        self.assertIn("usage", done.stderr)

    def test_a_missing_file_is_a_usage_error(self):
        self.assertEqual(self.fix("none.md").returncode, 2)

    def test_a_damaged_checker_stops_the_fixer(self):
        copy = self.root / "copy"
        copy.mkdir()
        for path in self.bin.iterdir():
            (copy / path.name).write_bytes(path.read_bytes())
        (copy / "markdowncheck.pyz").write_bytes(b"damaged")
        path = self.write("# T\n\n* a\n")
        done = self.fix(NAME, program=copy / "fix.py")
        self.assertEqual(done.returncode, 3)
        self.assertEqual(path.read_text(encoding=ENCODING), "# T\n\n* a\n")
