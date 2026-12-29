# python-kind: test
"""What the tests of tools/parse_files.py share (P-12, A-6)."""

import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from tools import parse_files

GOOD = b"// java-kind: library\nclass A { }\n"
MAKEFILE = Path(__file__).resolve().parent.parent / "Makefile"


def run(folder):
    """Run the value.

    Args:
        folder: The folder.

    Returns:
        The result.
    """
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err):
        code = parse_files.run(Path(folder), out)
    return code, out.getvalue(), err.getvalue()


class Fixtures(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.top = Path(holder.name)
        self.root = self.top / "root"
        self.root.mkdir()

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def snapshot(self):
        return sorted(
            (
                path.relative_to(self.top).as_posix(),
                path.read_bytes() if path.is_file() else None,
            )
            for path in self.top.rglob("*")
        )
