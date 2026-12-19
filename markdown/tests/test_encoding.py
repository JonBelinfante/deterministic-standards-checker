# python-kind: test
"""Bytes that are not plain text each give a verdict (test strategy 4).

PRD AC4: line endings and encodings are handled by a documented rule.
The checker runs as a user runs it, through the command line, on files
made of the bytes below. None may crash, and each gives exit 0 or 1 and
a verdict that names the file.
"""

import io
import json
from pathlib import Path
import tempfile
import unittest

from markdowncheck import cli

BYTES = {
    "a byte order mark": b"\xef\xbb\xbf# Title\n\nText.\n",
    "a CR LF": b"# Title\r\n\r\nText.\r\n",
    "a lone CR": b"# Title\r\rText.\r",
    "a null byte": b"# Title\n\nText\x00 more.\n",
    "invalid UTF-8": b"# Title\n\nText \xff\xfe more.\n",
    "a lone continuation byte": b"# Title\n\n\x80\n",
    "a UTF-16 byte order mark": b"\xff\xfe#\x00 \x00T\x00\n\x00",
    "a missing final newline": b"# Title\n\nText.",
    "an empty file": b"",
    "only a newline": b"\n",
    "only a CR LF": b"\r\n",
    "only a byte order mark": b"\xef\xbb\xbf",
    "a non-ASCII title": "# T\u00edtulo\n\nTexto.\n".encode("utf-8"),
    "a character beyond the first plane": "# \U0001f600\n\nText.\n".encode(),
    "mixed line endings": b"# Title\r\n\nText.\rMore.\n",
}


def check(content: bytes, output_format: str) -> tuple[int, str, str]:
    """Check one file through the command line.

    Args:
        content: The bytes of the file.
        output_format: `text` or `json`.

    Returns:
        The exit code, standard output and standard error.
    """
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "f.md").write_bytes(content)
        out = io.StringIO()
        err = io.StringIO()
        code = cli.main(
            ["check", "--root", folder, "--format", output_format, "f.md"],
            out=out, err=err,
        )
    return code, out.getvalue(), err.getvalue()


class EveryInputGivesAVerdict(unittest.TestCase):
    """No byte sequence is a crash."""

    def test_the_text_verdict_names_the_file(self):
        for name, content in BYTES.items():
            with self.subTest(content=name):
                code, out, err = check(content, "text")
                self.assertIn(code, (0, 1))
                self.assertIn("f.md", out)
                self.assertEqual(err, "")

    def test_the_json_verdict_is_a_document(self):
        for name, content in BYTES.items():
            with self.subTest(content=name):
                code, out, err = check(content, "json")
                self.assertIn(code, (0, 1))
                self.assertIsInstance(json.loads(out), dict)
                self.assertEqual(err, "")

    def test_the_same_bytes_give_the_same_verdict(self):
        for name, content in BYTES.items():
            with self.subTest(content=name):
                self.assertEqual(
                    check(content, "text"), check(content, "text")
                )


class TheOutputIsPlainUtf8(unittest.TestCase):
    """The verdict can be written as UTF-8 whatever the input was."""

    def test_the_verdict_encodes_as_utf_8(self):
        for name, content in BYTES.items():
            for output_format in ("text", "json"):
                with self.subTest(content=name, format=output_format):
                    out = check(content, output_format)[1]
                    out.encode("utf-8")
