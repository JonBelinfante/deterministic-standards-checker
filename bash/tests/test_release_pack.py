# python-kind: test
"""Test the release pack (decision 022).

The release pack (decision 022): the record plus the build facts, and
the trail of the reference scripts.
"""
import json
import os
from pathlib import Path
import tempfile
import unittest

from tests.helpers import ROOT
from tools import release_pack as pack

VERSION = "9.9.9"


class TheReleasePack(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.out = str(Path(self.folder.name, "dist"))
        self.records = str(Path(self.folder.name, "records"))
        os.makedirs(self.out)
        os.makedirs(self.records)
        with open(
            str(Path(self.records, f"{VERSION}.md")), "w", encoding="utf-8"
        ) as handle:
            handle.write(f"# Release {VERSION}\n\nThe record.\n")
        self.files = {
            "bashcheck.pyz": b"checker",
            "bashcheck.pyz.sha256": b"abc  bashcheck.pyz\n",
            f"bash-standard-plugin-{VERSION}.tar.gz": b"plugin",
        }
        for name, data in self.files.items():
            with open(str(Path(self.out, name)), "wb") as handle:
                handle.write(data)

    def tearDown(self):
        self.folder.cleanup()

    def build(self):
        return [
            str(path)
            for path in pack.build(
                Path(ROOT), VERSION, Path(self.out), Path(self.records)
            )
        ]

    def test_it_writes_the_record_with_the_build_and_the_trail(self):
        written = self.build()
        self.assertEqual(
            [Path(path).name for path in written],
            [f"release-pack-{VERSION}.md", f"comfort-trail-{VERSION}.jsonl"],
        )
        with open(written[0], encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("The record.", text)
        self.assertIn(f"- Tag: `v{VERSION}`", text)
        self.assertIn(pack.sha256_of(Path(self.out) / "bashcheck.pyz"), text)
        self.assertIn(
            pack.sha256_of(
                Path(self.out) / f"bash-standard-plugin-{VERSION}.tar.gz"
            ),
            text,
        )
        self.assertNotIn(
            "bashcheck.pyz.sha256`", text
        )  # the checksum file is not itself a row

    def test_the_trail_covers_the_reference_files_and_ends_with_a_result(self):
        trail = self.build()[1]
        with open(trail, encoding="utf-8") as handle:
            records = [json.loads(line) for line in handle]
        self.assertEqual(records[0]["record"], "run")
        self.assertEqual(
            sum(1 for record in records if record["record"] == "file"), 8
        )  # six scripts, runtime.sh and interactive.sh
        self.assertEqual(records[-1]["record"], "result")

    def test_the_trail_is_the_same_each_time(self):
        first = self.build()[1]
        with open(first, "rb") as handle:
            one = handle.read()
        second = self.build()[1]
        with open(second, "rb") as handle:
            self.assertEqual(handle.read(), one)

    def test_a_missing_record_stops_it(self):
        os.remove(str(Path(self.records, f"{VERSION}.md")))
        with self.assertRaises(pack.ReleaseError):
            self.build()

    def test_a_missing_build_stops_it(self):
        os.remove(str(Path(self.out, "bashcheck.pyz")))
        with self.assertRaises(pack.ReleaseError):
            self.build()
