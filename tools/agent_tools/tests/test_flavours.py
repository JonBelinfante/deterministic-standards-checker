# python-kind: test
"""flavours.json agrees with the tables the existing tools hold."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from tools import changelog_check, ship_release, t
from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[3]
WORKFLOWS = ROOT / ".github" / "workflows"
KEYS = ("test_workflow", "release_workflow")
RECORDS = json.loads(common.FLAVOURS_FILE.read_text(encoding="utf-8"))


class TheRecords(unittest.TestCase):
    def test_names_and_folders_agree_with_t(self):
        folders = {name: rec["folder"] for name, rec in RECORDS.items()}
        self.assertEqual(folders, t.FLAVOURS)

    def test_folders_agree_with_the_changelog_check(self):
        folders = {rec["folder"] for rec in RECORDS.values()}
        self.assertEqual(folders, set(changelog_check.FLAVOURS))

    def test_tags_workflows_and_titles_agree_with_ship_release(self):
        ours = {
            rec["folder"]: (
                rec["folder"], rec["tag_prefix"], rec["release_workflow"],
                rec["title"],
            )
            for rec in RECORDS.values()
        }
        theirs = {row[0]: row for row in ship_release.FLAVOURS.values()}
        self.assertEqual(ours, theirs)

    def test_the_package_and_the_workflows_exist(self):
        present = {path.name for path in WORKFLOWS.iterdir()}
        wanted = set()
        for key in KEYS:
            wanted.update(rec[key] for rec in RECORDS.values())
        self.assertEqual(wanted - present, set())
        found = {name: (ROOT / rec["folder"] / rec["package"]).is_dir()
                 for name, rec in RECORDS.items()}
        self.assertEqual(set(found.values()), {True}, found)

    def test_the_rule_prefix_and_scope_keys_match_the_catalogue(self):
        common_keys = {
            "id", "family", "stage", "principles", "text", "why", "fix",
        }
        for name, rec in RECORDS.items():
            with self.subTest(flavour=name):
                path = (ROOT / rec["folder"] / rec["package"] / "data"
                        / "rules.json")
                rules = json.loads(path.read_text(encoding="utf-8"))["rules"]
                # A skeleton with no rules yet says nothing.
                recorded = rec["rule_scope_keys"] if rules else []
                keys = set().union(*rules)
                self.assertEqual(
                    sorted(keys - common_keys), recorded
                )

    def test_the_plugin_has_the_recorded_name(self):
        for name, rec in RECORDS.items():
            with self.subTest(flavour=name):
                path = (ROOT / rec["folder"] / "plugin" / ".claude-plugin"
                        / "plugin.json")
                plugin = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(plugin["name"], rec["plugin"])


class AProposedRecord(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.file = root / "tools" / "agent_tools" / "flavours.json"
        self.file.parent.mkdir(parents=True)
        self.proposed = root / "toy" / "docs" / "design"
        self.proposed.mkdir(parents=True)
        self.record = {**RECORDS["python"], "folder": "toy"}
        self._propose(json.dumps(self.record))

    def _propose(self, text: str) -> None:
        path = self.proposed / "flavour-record.json"
        path.write_text(text, encoding="utf-8")

    def _load(self, records: dict[str, object]) -> dict[str, object]:
        self.file.write_text(json.dumps(records), encoding="utf-8")
        return common.load_flavours(self.file)

    def test_it_is_read_by_its_folder_name(self):
        self.assertEqual(sorted(self._load({})), ["toy"])

    def test_it_is_left_out_once_its_folder_is_recorded(self):
        found = self._load({"another-name": self.record})
        self.assertEqual(sorted(found), ["another-name"])

    def test_it_is_left_out_while_it_cannot_be_read(self):
        short = {**self.record, "sample_suffixes": []}
        texts = ("{", "[]", "{}", json.dumps(short))
        for text in texts:
            with self.subTest(text=text):
                self._propose(text)
                self.assertEqual(self._load({}), {})


class TheLoader(unittest.TestCase):
    def test_each_record_becomes_a_flavour(self):
        self.assertEqual(
            common.load_flavours()["docker-compose"],
            common.Flavour(
                "docker-compose", "docker-compose", "composecheck", "python3",
                "CMP-", ".yaml", False, ("profile", "table", "tiers"),
                "# compose-kind:",
            ),
        )
