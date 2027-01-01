# python-kind: test
"""Tests of the event history and of the report."""

from __future__ import annotations

import contextlib
import datetime
import io
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock

from tools.agent_tools import events, report

ENCODING = "utf-8"
STAMP = "2026-12-31T10:{:02d}:{:02d}.000Z"
IDLE = datetime.timedelta(minutes=30)


def _line(kind: str, minute: int, second: int = 0, **content: object) -> str:
    message = {"role": kind, "content": content.get("content", "text")}
    return json.dumps(
        {"type": kind, "timestamp": STAMP.format(minute, second),
         "message": message}
    )


def _call(minute: int, command: str) -> str:
    block = [{"type": "tool_use", "name": "Bash",
              "input": {"command": command}}]
    return _line("assistant", minute, content=block)


class _Case(unittest.TestCase):
    """A test with an empty checkout and the event log switched on."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop(events.OFF, None)


class TheHistory(_Case):
    """The event history in the main checkout."""

    def test_an_event_reaches_the_main_checkout_history(self):
        events.log(self.root, "gate", events.START, gate="docs")
        found = events.read_history(self.root)
        self.assertEqual(found[0]["checkout"], self.root.name)

    def test_a_worktree_writes_to_the_main_checkout(self):
        main = self.root / "main"
        tree = self.root / "tree"
        (main / ".git" / "worktrees" / "tree").mkdir(parents=True)
        tree.mkdir()
        marker = main / ".git" / "worktrees" / "tree"
        (tree / ".git").write_text(f"gitdir: {marker}\n", encoding=ENCODING)
        events.log(tree, "gate", events.END, seconds=2.0, ok=True)
        self.assertEqual(events.main_of(tree), main)
        self.assertEqual(events.read_history(main)[0]["checkout"], "tree")

    def test_a_history_that_cannot_be_read_is_empty(self):
        self.assertEqual(events.read_history(self.root), [])

    def test_an_unreadable_git_file_leaves_the_checkout_alone(self):
        (self.root / ".git").write_text("gitdir: elsewhere", encoding=ENCODING)
        with mock.patch.object(Path, "read_text", side_effect=OSError):
            self.assertEqual(events.main_of(self.root), self.root)


class TheSplit(unittest.TestCase):
    """The split of an agent's time."""

    def _split(self, *lines: str):
        records = [json.loads(line) for line in lines]
        return report.split(records, IDLE)

    def test_a_tool_call_is_tool_time_and_a_reply_is_model_time(self):
        run = self._split(
            _line("user", 0),
            _call(1, "python3 -m tools.agent_tools.gate java"),
            _line("user", 6),
            _line("assistant", 7),
        )
        self.assertEqual((run.model, run.tool), (120, 300))
        self.assertEqual(run.kinds["gate"], 300)
        self.assertEqual(run.active, 420)

    def test_a_long_gap_is_idle(self):
        run = self._split(_line("user", 0), _line("assistant", 59))
        self.assertEqual(run.idle, 59 * 60)

    def test_kinds_of_command(self):
        for command, kind in (("sleep 5", "poll"), ("ls", "Bash"),
                              ("tools.agent_tools.mutate x", "mutate")):
            run = self._split(_call(0, command), _line("user", 1))
            self.assertEqual(list(run.kinds), [kind])

    def test_a_tool_that_is_not_bash_is_named(self):
        block = [{"type": "tool_use", "name": "Write", "input": {}}]
        run = self._split(
            _line("assistant", 0, content=block), _line("user", 1))
        self.assertEqual(list(run.kinds), ["Write"])

    def test_records_without_a_time_are_skipped(self):
        records = [{"type": "user"}, json.loads(_line("assistant", 1))]
        run = report.split(records, IDLE)
        self.assertEqual(run.active + run.idle, 0)


class TheOddRecords(unittest.TestCase):
    """Records that lack a time, a list of blocks or a tool call."""

    def test_a_time_that_is_not_a_time_is_no_time(self):
        self.assertIsNone(report._time({"timestamp": "yesterday"}))
        self.assertIsNone(report._time({}))

    def test_a_message_of_plain_text_has_no_blocks(self):
        self.assertEqual(report._blocks({"message": {"content": "hi"}}), [])
        self.assertEqual(report._blocks({}), [])

    def test_a_reply_that_calls_no_tool_has_no_kind(self):
        record = json.loads(_line("assistant", 0))
        self.assertEqual(report._call_kind(record), "")
        block = {"type": "assistant",
                 "message": {"content": [{"type": "text"}]}}
        self.assertEqual(report._call_kind(block), "")

    def test_a_meta_file_that_is_not_an_object_gives_an_unknown_role(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "agent-a.jsonl"
            path.with_suffix(".meta.json").write_text("[]", encoding=ENCODING)
            self.assertEqual(report._role(path), "unknown")

    def test_it_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["report", "--transcripts", "/no/such"]),
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(report.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 2)


class TheReport(_Case):
    """The report on transcripts and history."""

    def _folder(self) -> Path:
        agent = self.root / "session" / "subagents"
        agent.mkdir(parents=True)
        body = "\n".join([
            "not json", "[]", _line("user", 0), _call(1, "sleep 3"),
            _line("user", 3), _line("assistant", 4)])
        (agent / "agent-a.jsonl").write_text(body, encoding=ENCODING)
        meta = json.dumps({"agentType": "verifier"})
        (agent / "agent-a.meta.json").write_text(meta, encoding=ENCODING)
        (agent / "agent-b.jsonl").write_text(
            _line("user", 0), encoding=ENCODING)
        (agent / "agent-c.jsonl").write_text("", encoding=ENCODING)
        return self.root

    def _run(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = report.main(list(args))
        return code, out.getvalue()

    def test_the_roles_and_kinds_are_tabled(self):
        events.log(self.root, "gate", events.END, seconds=4.0, gate="docs")
        code, text = self._run("--transcripts", str(self._folder()))
        self.assertEqual(code, 0)
        self.assertIn("verifier", text)
        self.assertIn("poll", text)
        self.assertIn("unknown", text)

    def test_a_run_before_the_date_is_left_out(self):
        code, text = self._run("--transcripts", str(self._folder()),
                               "--since", "2027-01-01")
        self.assertEqual((code, "verifier" in text), (0, False))

    def test_a_bad_date_or_folder_is_a_usage_error(self):
        self.assertEqual(self._run("--since", "soon")[0], 2)
        self.assertEqual(self._run("--transcripts", "/no/such")[0], 2)

    def test_the_default_folder_is_named_from_the_repository(self):
        with mock.patch.object(Path, "is_dir", return_value=False):
            self.assertEqual(self._run()[0], 2)
        self.assertTrue(str(report._folder(None)).endswith(
            str(report.ROOT).replace("/", "-")))

    def test_the_history_gives_seconds_for_each_step(self):
        events.log(self.root, "gate", events.END, seconds=4.0, gate="docs")
        events.log(self.root, "gate", events.END, seconds=6.0, gate="docs")
        events.log(self.root, "gate", events.START, gate="docs")
        with (self.root / events.HISTORY).open("a", encoding=ENCODING) as out:
            out.write(json.dumps(
                {"event": "end", "tool": "x", "seconds": "bad"}) + "\n")
        (line,) = report.history(self.root)
        self.assertIn("gate docs", line)
        self.assertIn("10 s", line)
        self.assertIn("6 s max", line)
