# python-kind: test
"""Encoding (A-5; PRD AC4): every fault in the bytes is a verdict.

A byte-order mark, a carriage return, a null byte and bytes that are not
UTF-8 never crash the checker and never change between runs.
"""

import io
import json
from pathlib import Path
import tempfile
import unittest

from pythoncheck import cli

BODY = ("# python-kind: library\n\"\"\"A module.\"\"\"\n\n"
        "__all__ = []\n\nVALUE = 1\n")
BOM = b"\xef\xbb\xbf"


def _rules(data: bytes) -> tuple[int, set[str]]:
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "a.py").write_bytes(data)
        out, err = io.StringIO(), io.StringIO()
        argv = ["check", "--root", folder, "--format", "json", "a.py"]
        code = cli.main(argv, out=out, err=err)
        found = json.loads(out.getvalue())["files"][0]["findings"]
    return code, {item["rule"] for item in found}


class TheFaults(unittest.TestCase):
    def test_a_clean_file_has_no_finding(self):
        self.assertEqual(_rules(BODY.encode()), (0, set()))

    def test_a_byte_order_mark_is_a_finding_and_not_a_crash(self):
        code, rules = _rules(BOM + BODY.encode())
        self.assertEqual(code, 1)
        self.assertIn("PYT-LAY-001", rules)

    def test_a_carriage_return_is_a_finding(self):
        code, rules = _rules(BODY.replace("\n", "\r\n").encode())
        self.assertEqual(code, 1)
        self.assertIn("PYT-LAY-002", rules)

    def test_a_null_byte_is_a_finding(self):
        code, rules = _rules(BODY.encode() + b"X = 1\x00\n")
        self.assertEqual(code, 1)
        self.assertIn("PYT-STRUCT-001", rules)

    def test_bytes_that_are_not_utf_8_are_a_finding(self):
        code, rules = _rules(BODY.encode() + b"# caf\xe9\n")
        self.assertEqual(code, 1)
        self.assertIn("PYT-LAY-001", rules)

    def test_a_file_with_no_final_newline_is_a_finding(self):
        code, rules = _rules(BODY.encode().rstrip(b"\n"))
        self.assertEqual(code, 1)
        self.assertIn("PYT-LAY-004", rules)

    def test_an_empty_file_is_a_verdict(self):
        code, rules = _rules(b"")
        self.assertEqual(code, 1)
        self.assertTrue(rules)

    def test_the_same_bytes_give_the_same_verdict_twice(self):
        data = BOM + BODY.replace("\n", "\r\n").encode()
        self.assertEqual(_rules(data), _rules(data))
