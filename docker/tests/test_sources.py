# python-kind: test
"""The input files (P2-1; PRD section 10, AC3, AC12).

Read once, sorted, relative to the root, parsed once.
"""
import tempfile
import unittest
from pathlib import Path

from dockerfilecheck import sources
from dockerfilecheck.deadline import Deadline
from dockerfilecheck.exits import DidNotRunError, InputError
from tests.fakes import FakeClock


class TheSources(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)

    def tearDown(self):
        self._dir.cleanup()

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def test_files_are_sorted_in_byte_order_and_read_once(self):
        for name in ("b.Dockerfile", "B.Dockerfile", "a.Dockerfile"):
            self.write(name, b"FROM a\n")
        loaded = sources.load(
            self.root,
            ["b.Dockerfile", "a.Dockerfile", "B.Dockerfile", "./a.Dockerfile"],
        )
        self.assertEqual(
            [item.path for item in loaded],
            ["B.Dockerfile", "a.Dockerfile", "b.Dockerfile"],
        )

    def test_paths_are_relative_to_the_root_with_slashes(self):
        self.write("app/Dockerfile", b"FROM a\n")
        self.assertEqual(
            sources.load(self.root, ["app/Dockerfile"])[0].path,
            "app/Dockerfile",
        )

    def test_a_readable_file_has_a_tree_and_its_bytes(self):
        self.write("a.Dockerfile", b"FROM a\n")
        [source] = sources.load(self.root, ["a.Dockerfile"])
        self.assertEqual(source.raw, b"FROM a\n")
        self.assertEqual(len(source.tree.stages), 1)
        self.assertIsNone(source.parse_error)

    def test_a_file_that_does_not_parse_has_the_error_and_no_tree(self):
        self.write("a.Dockerfile", b"FROM a\nRUM x\n")
        [source] = sources.load(self.root, ["a.Dockerfile"])
        self.assertIsNone(source.tree)
        self.assertEqual(
            (source.parse_error.line, source.parse_error.column), (2, 1)
        )

    def test_bytes_that_are_not_utf_8_still_parse(self):
        self.write("a.Dockerfile", b"FROM a\n# \xff\xfe\n")
        [source] = sources.load(self.root, ["a.Dockerfile"])
        self.assertIsNotNone(source.tree)
        self.assertIn("�", source.text)

    def test_a_missing_file_or_a_directory_is_an_input_error(self):
        (self.root / "dir").mkdir()
        for name in ("missing.Dockerfile", "dir"):
            with self.subTest(name=name), self.assertRaises(InputError):
                sources.load(self.root, [name])

    def test_a_file_outside_the_root_is_an_input_error(self):
        with self.assertRaises(InputError):
            sources.load(self.root, ["../outside.Dockerfile"])

    def test_an_unreadable_file_is_an_input_error(self):
        self.write("a.Dockerfile", b"FROM a\n")
        path = self.root / "a.Dockerfile"
        path.chmod(0)
        try:
            with self.assertRaises(InputError):
                sources.load(self.root, ["a.Dockerfile"])
        finally:
            path.chmod(0o644)

    def test_a_slow_parse_is_exit_three(self):
        self.write("a.Dockerfile", b"FROM a\nRUN x\n")
        clock = FakeClock()
        calls = []

        def factory():
            deadline = Deadline(clock)
            real = deadline.check

            def check(where):
                calls.append(where)
                clock.now += 3_000_000_000
                real(where)

            deadline.check = check
            return deadline

        with self.assertRaises(DidNotRunError):
            sources.load(self.root, ["a.Dockerfile"], factory)
        self.assertEqual(calls[0], "a.Dockerfile")


if __name__ == "__main__":
    unittest.main()
