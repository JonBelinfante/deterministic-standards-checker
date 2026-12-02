"""The release pack (decision 022): the record plus the build facts, and the trail of the reference scripts."""
import json
import os
import tempfile
import unittest

from pathlib import Path

from tests.helpers import ROOT
from tools import release_pack as pack

VERSION = "9.9.9"


class TheReleasePack(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.out = os.path.join(self.folder.name, "dist")
        self.records = os.path.join(self.folder.name, "records")
        os.makedirs(self.out)
        os.makedirs(self.records)
        with open(os.path.join(self.records, f"{VERSION}.md"), "w", encoding="utf-8") as f:
            f.write(f"# Release {VERSION}\n\nThe record.\n")
        self.files = {"bashcheck.pyz": b"checker", "bashcheck.pyz.sha256": b"abc  bashcheck.pyz\n",
                      f"bash-standard-plugin-{VERSION}.tar.gz": b"plugin"}
        for name, data in self.files.items():
            with open(os.path.join(self.out, name), "wb") as f:
                f.write(data)

    def tearDown(self):
        self.folder.cleanup()

    def build(self):
        return [str(path) for path in pack.build(
            Path(ROOT), VERSION, Path(self.out), Path(self.records))]

    def test_it_writes_the_record_with_the_build_and_the_trail(self):
        written = self.build()
        self.assertEqual([os.path.basename(p) for p in written], [f"release-pack-{VERSION}.md", f"comfort-trail-{VERSION}.jsonl"])
        with open(written[0], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("The record.", text)
        self.assertIn(f"- Tag: `v{VERSION}`", text)
        self.assertIn(pack.sha256_of(Path(self.out) / "bashcheck.pyz"), text)
        self.assertIn(pack.sha256_of(
            Path(self.out) / f"bash-standard-plugin-{VERSION}.tar.gz"), text)
        self.assertNotIn("bashcheck.pyz.sha256`", text)  # the checksum file is not itself a row

    def test_the_trail_covers_the_reference_files_and_ends_with_a_result(self):
        trail = self.build()[1]
        with open(trail, encoding="utf-8") as f:
            records = [json.loads(line) for line in f]
        self.assertEqual(records[0]["record"], "run")
        self.assertEqual(sum(1 for r in records if r["record"] == "file"), 6)  # five scripts and runtime.sh
        self.assertEqual(records[-1]["record"], "result")

    def test_the_trail_is_the_same_each_time(self):
        first = self.build()[1]
        with open(first, "rb") as f:
            one = f.read()
        second = self.build()[1]
        with open(second, "rb") as f:
            self.assertEqual(f.read(), one)

    def test_a_missing_record_stops_it(self):
        os.remove(os.path.join(self.records, f"{VERSION}.md"))
        with self.assertRaises(pack.ReleaseError):
            self.build()

    def test_a_missing_build_stops_it(self):
        os.remove(os.path.join(self.out, "bashcheck.pyz"))
        with self.assertRaises(pack.ReleaseError):
            self.build()


if __name__ == "__main__":
    unittest.main()
