# python-kind: test
"""Tests of the hook .claude/hooks/trace.py."""

from __future__ import annotations

import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import events

REPOSITORY = Path(__file__).resolve().parents[3]
HOOK = runpy.run_path(str(REPOSITORY / ".claude" / "hooks" / "call_trace.py"))


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        patch = mock.patch.dict("os.environ", {events.OFF: ""})
        patch.start()
        self.addCleanup(patch.stop)

    def call(self, **fields: object) -> None:
        HOOK["record"]({"cwd": str(self.root), "tool_use_id": "u1",
                        **fields})

    def logged(self) -> list[dict[str, object]]:
        return events.read(self.root)


class TracingACall(_Case):
    """A command that starts and ends."""

    def test_the_start_and_the_end_of_a_command(self):
        given = {"command": "make py-test\nsecond line"}
        self.call(hook_event_name="PreToolUse", tool_name="Bash",
                  tool_input=given)
        self.call(hook_event_name="PostToolUse", tool_name="Bash",
                  tool_input=given)
        start, end = self.logged()
        self.assertEqual(start["event"], "start")
        self.assertEqual(start["what"], "Bash: make py-test")
        self.assertEqual(end["event"], "end")
        self.assertTrue(end["ok"])
        self.assertEqual(end["id"], "u1")
        self.assertGreaterEqual(end["seconds"], 0)

    def test_a_failed_command_and_the_agent(self):
        self.call(hook_event_name="PostToolUseFailure", tool_name="Edit",
                  tool_input={"file_path": "a.py"}, agent_type="verifier")
        end = self.logged()[0]
        self.assertFalse(end["ok"])
        self.assertEqual(end["agent"], "verifier")
        self.assertEqual(end["what"], "Edit: a.py")
        self.assertEqual(end["seconds"], 0)

    def test_a_read_is_not_logged(self):
        self.call(hook_event_name="PreToolUse", tool_name="Read",
                  tool_input={"file_path": "a.py"})
        self.assertEqual(self.logged(), [])

    def test_an_input_with_nothing_to_say_is_named_by_its_tool(self):
        for given in ("text", {"command": ""}):
            self.call(hook_event_name="PreToolUse", tool_name="Agent",
                      tool_input=given)
        self.assertEqual([found["what"] for found in self.logged()],
                         ["Agent", "Agent"])


    def test_an_end_passes_over_other_calls_to_find_its_start(self):
        for identity in ("u0", "u1"):
            HOOK["record"]({
                "cwd": str(self.root), "tool_use_id": identity,
                "hook_event_name": "PreToolUse", "tool_name": "Bash",
                "tool_input": {"command": "ls"},
            })
        HOOK["record"]({
            "cwd": str(self.root), "tool_use_id": "u0",
            "hook_event_name": "PostToolUse", "tool_name": "Bash",
            "tool_input": {"command": "ls"},
        })
        self.assertEqual(self.logged()[-1]["event"], "end")


class Waiting(_Case):
    """A notification is a wait."""

    def test_a_notification_becomes_a_wait_event(self):
        self.call(hook_event_name="Notification",
                  message="Claude needs your permission to use Bash")
        found = self.logged()[0]
        self.assertEqual(found["event"], "wait")
        self.assertIn("permission", found["message"])


class AsAScript(_Case):
    """The hook never blocks."""

    def test_it_runs_as_a_script(self):
        path = REPOSITORY / ".claude" / "hooks" / "call_trace.py"
        with (
            mock.patch("sys.stdin") as stdin,
            self.assertRaises(SystemExit) as stopped,
        ):
            stdin.read.return_value = "not json"
            runpy.run_path(str(path), run_name="__main__")
        self.assertEqual(stopped.exception.code, 0)

    def test_bad_input_exits_zero(self):
        with mock.patch("sys.stdin") as stdin:
            stdin.read.return_value = "not json"
            self.assertEqual(HOOK["main"](), 0)

    def test_good_input_exits_zero_and_writes(self):
        text = json.dumps({
            "cwd": str(self.root), "hook_event_name": "PreToolUse",
            "tool_name": "Bash", "tool_input": {"command": "ls"},
        })
        with mock.patch("sys.stdin") as stdin:
            stdin.read.return_value = text
            self.assertEqual(HOOK["main"](), 0)
        self.assertEqual(len(self.logged()), 1)
