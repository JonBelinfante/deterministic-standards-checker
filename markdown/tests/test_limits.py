# python-kind: test
"""Deep or large files, and the time limit (test strategy 8).

Markdown decision 010: no nesting limit and no recursion over the depth
of the input, so deep nesting is parsed and judged. The time limit of
five seconds per file is the only bound, and reaching it gives exit 3
and no verdict (PRD section 10).
"""

import io
from pathlib import Path
import tempfile
import unittest

from markdowncheck import cli, deadline

DEPTH = 10_000
LINES = 20_000
SHAPES = {
    "block quotes": "> " * DEPTH + "text\n",
    "list items": "- " * DEPTH + "item\n",
    "brackets": "[" * DEPTH + "text" + "]" * DEPTH + "\n",
    "emphasis": "*" * DEPTH + "text" + "*" * DEPTH + "\n",
    "a long file": "# Title\n\n" + "A line of text.\n\n" * (LINES // 2),
}


def check(content: str, clock=None) -> tuple[int, str, str]:
    """Check one file through the command line.

    Args:
        content: The text of the file.
        clock: A clock in nanoseconds, or None for the system's.

    Returns:
        The exit code, standard output and standard error.
    """
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "f.md").write_text(content, encoding="utf-8")
        out = io.StringIO()
        err = io.StringIO()
        code = cli.main(
            ["check", "--root", folder, "f.md"],
            clock=clock, out=out, err=err,
        )
    return code, out.getvalue(), err.getvalue()


class DeepAndLargeFilesAreJudged(unittest.TestCase):
    def test_each_shape_gives_a_verdict_and_no_recursion_error(self):
        for name, content in SHAPES.items():
            with self.subTest(shape=name):
                code, out, err = check(content)
                self.assertIn(code, (0, 1))
                self.assertIn("f.md", out)
                self.assertEqual(err, "")


class TheTimeLimit(unittest.TestCase):
    def test_a_file_that_takes_too_long_gives_exit_3_and_no_verdict(self):
        ticks = iter(range(0, 10**12, deadline.LIMIT_NANOSECONDS + 1))
        code, out, err = check("# Title\n", clock=lambda: next(ticks))
        self.assertEqual(code, 3)
        self.assertEqual(out, "")
        self.assertIn("time limit", err)

    def test_a_file_that_takes_exactly_the_limit_is_judged(self):
        ticks = iter([0] + [deadline.LIMIT_NANOSECONDS] * 100)
        code, out, _ = check("# Title\n", clock=lambda: next(ticks))
        self.assertIn(code, (0, 1))
        self.assertIn("f.md", out)
