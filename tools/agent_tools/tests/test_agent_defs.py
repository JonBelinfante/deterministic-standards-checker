# python-kind: test
"""Tests of agent_defs, and the drift of the agent definitions."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import agent_defs, common, roles

REPOSITORY = Path(__file__).resolve().parents[3]
ENCODING = "utf-8"
ROLE = "rule-implementer"


class TheRepository(unittest.TestCase):
    def test_every_definition_and_document_is_in_order(self):
        self.assertEqual(agent_defs.run(REPOSITORY, apply=False), [])

    def test_the_shared_rules_exist_and_name_no_flavour(self):
        text = (REPOSITORY / agent_defs.SHARED).read_text(encoding=ENCODING)
        for flavour in common.load_flavours().values():
            with self.subTest(flavour=flavour.name):
                self.assertNotIn(flavour.package, text)
                self.assertNotIn(flavour.rule_prefix, text)

    def test_the_two_blind_authors_are_the_only_ones_left_out(self):
        left = {
            name for name, role in roles.load().items()
            if not role.shared_rules
        }
        self.assertEqual(left, {"clause-author", "corpus-author"})


class Problems(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(REPOSITORY / ".claude/agents",
                        self.root / ".claude/agents")
        shutil.copytree(REPOSITORY / "docs/agents", self.root / "docs/agents",
                        ignore=shutil.ignore_patterns("*.png"))
        shutil.copytree(REPOSITORY / "tools/agent_tools/schemas",
                        self.root / "tools/agent_tools/schemas")

    def _edit(self, name, old, new):
        path = self.root / ".claude/agents" / f"{name}.md"
        text = path.read_text(encoding=ENCODING)
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding=ENCODING)

    def _problems(self):
        return agent_defs.run(self.root, apply=False)

    def test_the_copy_is_in_order(self):
        self.assertEqual(self._problems(), [])

    def test_a_tool_map_that_was_edited(self):
        self._edit(ROLE, "| check a rule |", "| look at a rule |")
        self.assertEqual(self._problems(), [
            f"{ROLE}: the tool map is missing or out of date"
        ])

    def test_a_missing_tool_map_is_written_by_apply(self):
        path = self.root / ".claude/agents" / f"{ROLE}.md"
        text = path.read_text(encoding=ENCODING)
        path.write_text(agent_defs.BLOCK.sub("", text), encoding=ENCODING)
        self.assertEqual(len(self._problems()), 1)
        self.assertEqual(agent_defs.run(self.root, apply=True), [])
        again = path.read_text(encoding=ENCODING)
        self.assertEqual(agent_defs.run(self.root, apply=True), [])
        self.assertEqual(path.read_text(encoding=ENCODING), again)

    def test_the_old_comment_markers_are_replaced_by_apply(self):
        path = self.root / ".claude/agents" / f"{ROLE}.md"
        text = path.read_text(encoding=ENCODING)
        old = text.replace(
            "## Tool map",
            "<!-- tool-map:start (generated) -->\n## Tool map",
        ).replace("## Your report", "<!-- tool-map:end -->\n\n## Your report")
        path.write_text(old, encoding=ENCODING)
        self.assertEqual(agent_defs.run(self.root, apply=True), [])
        self.assertNotIn("tool-map", path.read_text(encoding=ENCODING))

    def test_a_definition_that_leaves_out_a_tool(self):
        path = self.root / ".claude/agents" / f"{ROLE}.md"
        text = agent_defs.BLOCK.sub("", path.read_text(encoding=ENCODING))
        path.write_text(
            text.replace("golden_one", "the checker"), encoding=ENCODING
        )
        found = self._problems()
        self.assertIn(f"{ROLE}: does not name the tool golden_one", found)
        self.assertIn(f"{ROLE}: the tool map is missing or out of date", found)

    def test_a_test_command_run_by_hand(self):
        self._edit(
            ROLE, "## Never", "Run pytest and make py-test.\n\n## Never"
        )
        found = self._problems()
        self.assertIn(
            f"{ROLE}: runs pytest by hand, which a gate does", found
        )
        self.assertIn(
            f"{ROLE}: runs make py-test by hand, which a gate does", found
        )

    def test_a_definition_that_skips_the_shared_rules(self):
        self._edit(ROLE, "docs/agents/shared-rules.md", "elsewhere")
        self.assertEqual(self._problems(), [
            f"{ROLE}: does not send the agent to docs/agents/shared-rules.md"
        ])

    def test_a_report_example_that_differs_from_its_schema(self):
        self._edit(ROLE, '"readings": [', '"notes": [')
        self.assertEqual(self._problems(), [
            f"{ROLE}: the report example does not match its schema"
        ])

    def test_a_design_document_that_leaves_out_a_tool(self):
        path = next((self.root / "docs/agents").glob(f"*-{ROLE}.md"))
        text = path.read_text(encoding=ENCODING).replace("golden_one", "x")
        path.write_text(text, encoding=ENCODING)
        self.assertIn(
            f"{ROLE}: its design document does not name the tool golden_one",
            self._problems(),
        )

    def test_a_role_with_no_design_document(self):
        next((self.root / "docs/agents").glob(f"*-{ROLE}.md")).unlink()
        self.assertIn(
            f"{ROLE}: no design document in docs/agents/", self._problems()
        )

    def test_a_definition_with_no_role(self):
        path = self.root / ".claude/agents/cook.md"
        path.write_text("x\n", encoding=ENCODING)
        self.assertEqual(self._problems(), ["cook: a definition with no role"])

    def test_a_definition_that_cannot_be_read(self):
        (self.root / ".claude/agents" / f"{ROLE}.md").unlink()
        with self.assertRaises(common.UsageError):
            self._problems()


class TheCommand(unittest.TestCase):
    def _main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = agent_defs.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_the_repository_passes(self):
        self.assertEqual(self._main(), (0, "", ""))

    def test_a_root_with_no_definitions(self):
        with tempfile.TemporaryDirectory() as folder:
            code, out, err = self._main("--root", folder)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("cannot read", err)

    def test_problems_are_listed(self):
        with mock.patch.object(agent_defs, "run", return_value=["a: b"]):
            self.assertEqual(self._main(), (1, "a: b\n", ""))

    def test_run_as_a_script(self):
        with (
            mock.patch("sys.argv", ["agent_defs"]),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(agent_defs.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 0)
