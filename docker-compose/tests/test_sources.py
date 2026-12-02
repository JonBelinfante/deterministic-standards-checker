# python-kind: test
"""The input files (P2-1, P2-2; PRD section 10).

It covers root-relative paths, byte order, repeats, the kind line, and
refusals. Each test writes into its own temporary directory.
"""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest

from composecheck import sources
from composecheck.exits import InputError


class TheSources(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def write(self, name, data=b"x\n"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return name

    def test_a_missing_file_is_an_input_error(self):
        with self.assertRaises(InputError):
            sources.load(self.root, ["nope.yaml"])

    def test_a_directory_is_not_a_file(self):
        (self.root / "dir").mkdir()
        with self.assertRaises(InputError):
            sources.load(self.root, ["dir"])

    def test_dot_dot_out_of_the_root_is_refused(self):
        self.write("inside.yaml")
        with self.assertRaises(InputError):
            sources.load(self.root, ["../outside.yaml"])

    def test_an_absolute_path_outside_the_root_is_refused(self):
        with self.assertRaises(InputError):
            sources.load(self.root, [os.path.abspath(__file__)])

    def test_a_symlink_that_leaves_the_root_is_refused(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        target = Path(outside.name) / "elsewhere.yaml"
        target.write_bytes(b"x\n")
        (self.root / "link.yaml").symlink_to(target)
        with self.assertRaises(InputError):
            sources.load(self.root, ["link.yaml"])

    def test_a_repeated_name_is_read_once(self):
        name = self.write("a.yaml")
        found = sources.load(self.root, [name, f"./{name}", name])
        self.assertEqual([source.path for source in found], ["a.yaml"])

    def test_paths_are_sorted_in_byte_order(self):
        names = ["b.yaml", "B.yaml", "é.yaml", "a.yaml"]
        for name in names:
            self.write(name)
        found = sources.load(self.root, names)
        self.assertEqual(
            [source.path for source in found],
            ["B.yaml", "a.yaml", "b.yaml", "é.yaml"]
        )

    def test_subfolder_paths_use_forward_slashes(self):
        name = self.write(os.path.join("sub", "dir", "c.yaml"))
        [source] = sources.load(self.root, [name])
        self.assertEqual(source.path, "sub/dir/c.yaml")

    def test_the_kind_is_read_from_line_one_only(self):
        cases = {
            b"# compose-kind: complete\nservices:\n": "complete",
            b"# compose-kind: component\n": "component",
            b"\n# compose-kind: complete\n": None,
            b"# compose-kind: complete\r\n": None,
            b"# compose-kind: service\n": None,
            b"services:\n# compose-kind: complete\n": None,
            b"": None,
        }
        for index, (raw, kind) in enumerate(cases.items()):
            name = self.write(f"k{index}.yaml", raw)
            [source] = sources.load(self.root, [name])
            with self.subTest(raw=raw):
                self.assertEqual(source.kind, kind)

    def test_the_env_file_must_exist_and_be_inside_the_root(self):
        self.assertEqual(
            sources.require_env_file(self.root, self.write(".env", b"A=1\n")),
            ".env"
        )
        with self.assertRaises(InputError):
            sources.require_env_file(self.root, "missing.env")
        with self.assertRaises(InputError):
            sources.require_env_file(self.root, "../elsewhere.env")

    def test_text_is_none_for_bytes_that_are_not_utf8(self):
        name = self.write("bad.yaml", b"\xff\xfe")
        [source] = sources.load(self.root, [name])
        self.assertIsNone(source.text)
