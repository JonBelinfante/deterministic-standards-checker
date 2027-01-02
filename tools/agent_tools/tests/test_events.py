# python-kind: test
"""Tests of the event log and of status."""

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

from tools.agent_tools import common, events, gate, progress, status

ENCODING = "utf-8"
NOW = "2026-12-31T12:00:00Z"
GATE = "gate"


def _at(minutes_ago: int) -> str:
    base = datetime.datetime.strptime(NOW, events.STAMP)
    return (base - datetime.timedelta(minutes=minutes_ago)).strftime(
        events.STAMP
    )


def _record(
    minutes_ago: int, event: str, **fields: object
) -> dict[str, object]:
    return {"time": _at(minutes_ago), "tool": GATE, "event": event, **fields}


class _Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop(events.OFF, None)

    def _write(self, root: Path, records: list[dict[str, object]]) -> None:
        path = events.path_of(root)
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(record) for record in records]
        path.write_text("\n".join(lines) + "\n", encoding=ENCODING)


class Logging(_Case):
    """Writing and reading events."""

    def test_an_event_is_one_json_line_with_the_time_and_the_tool(self):
        events.log(self.root, GATE, events.START, gate="test")
        (record,) = events.read(self.root)
        self.assertEqual(
            (record["tool"], record["event"], record["gate"]),
            (GATE, "start", "test"),
        )
        self.assertRegex(str(record["time"]), r"^\d{4}-\d\d-\d\dT[\d:]+Z$")

    def test_events_are_appended_in_order(self):
        events.log(self.root, GATE, events.START)
        events.log(self.root, GATE, events.END)
        kinds = [record["event"] for record in events.read(self.root)]
        self.assertEqual(kinds, ["start", "end"])

    def test_nothing_is_written_when_the_log_is_off(self):
        os.environ[events.OFF] = "1"
        events.log(self.root, GATE, events.START)
        self.assertFalse(events.path_of(self.root).exists())

    def test_a_log_that_cannot_be_written_does_not_stop_the_tool(self):
        (self.root / ".agent").write_text("a file", encoding=ENCODING)
        events.log(self.root, GATE, events.START)
        self.assertEqual(events.read(self.root), [])

    def test_a_line_that_is_not_an_object_is_skipped(self):
        path = events.path_of(self.root)
        path.parent.mkdir()
        path.write_text('oops\n[1]\n{"event": "end"}\n', encoding=ENCODING)
        self.assertEqual(events.read(self.root), [{"event": "end"}])

    def test_timed_writes_start_then_end_with_seconds_and_ok(self):
        with events.timed(self.root, GATE, gate="test"):
            pass
        start, end = events.read(self.root)
        self.assertEqual(start["event"], "start")
        self.assertEqual(
            (end["event"], end["ok"], end["gate"]), ("end", True, "test")
        )
        self.assertIn("seconds", end)

    def test_timed_records_a_failure_and_lets_it_through(self):
        with self.assertRaises(ValueError), events.timed(self.root, GATE):
            raise ValueError("boom")
        self.assertFalse(events.read(self.root)[-1]["ok"])


class Wiring(_Case):
    """The tools write events."""

    def test_marking_a_step_done_writes_a_step_event(self):
        progress.init(self.root, "R-1", "rule-implementer")
        progress.done(self.root, "R-1", "1")
        (record,) = events.read(self.root)
        self.assertEqual(
            (record["tool"], record["event"], record["task"]),
            ("progress", "step", "R-1"),
        )

    def test_a_gate_writes_a_start_and_an_end_in_the_repository(self):
        flavours = common.load_flavours()
        context = gate.Context(gate.ROOT, flavours["java"])
        calls = []
        with mock.patch.object(events, "log", side_effect=(
            lambda *args, **fields: calls.append((args[1:], fields))
        )), mock.patch.dict(gate.GATES, {"docs": lambda _: {"passed": True}}):
            gate._one(context, "docs")
        self.assertEqual(
            [call[0][1] for call in calls], ["start", "end"]
        )
        self.assertEqual(calls[0][1]["gate"], "docs")


class Reading(_Case):
    """What status says."""

    def _line(self, records: list[dict[str, object]], stall: int = 10) -> str:
        self._write(self.root, records)
        now = status._parse(NOW)
        return status.describe(
            "main", events.read(self.root), now, stall
        )

    def test_an_open_step_with_recent_news_is_running(self):
        text = self._line([_record(3, "start", gate="branch")])
        self.assertIn("running", text)
        self.assertIn("last event 3 min ago", text)

    def test_an_open_step_with_no_news_is_stalled(self):
        text = self._line([_record(11, "start", gate="branch")])
        self.assertIn("STALLED", text)

    def test_a_progress_line_keeps_a_long_step_from_stalling(self):
        text = self._line([
            _record(30, "start", gate="branch"),
            _record(2, "progress", gate="branch", mutant=10),
        ])
        self.assertIn("running", text)

    def test_the_stall_time_can_be_changed(self):
        records = [_record(11, "start", gate="branch")]
        self.assertIn("running", self._line(records, stall=20))

    def test_a_permission_wait_is_named(self):
        text = self._line([
            _record(4, "start", gate="test"),
            _record(1, "wait", message="needs permission to use Bash"),
        ])
        self.assertIn("WAITING  needs permission to use Bash", text)

    def test_a_step_that_ended_is_idle(self):
        text = self._line([
            _record(5, "start", gate="test"),
            _record(4, "end", gate="test", seconds=60.0, ok=True),
        ])
        self.assertIn("idle", text)

    def test_an_end_closes_only_its_own_step(self):
        opened = status.open_steps([
            _record(5, "start", gate="test"),
            _record(5, "start", gate="branch"),
            _record(4, "end", gate="test", seconds=1.0, ok=True),
        ])
        self.assertEqual(len(opened), 1)
        self.assertIn("branch", opened[0])

    def test_a_time_that_is_not_in_the_form_of_the_log_is_refused(self):
        with self.assertRaises(common.UsageError):
            status._parse("yesterday")

    def test_the_summary_adds_seconds_for_each_step_longest_first(self):
        lines = status.summary([
            _record(9, "end", gate="test", seconds=50.0, ok=True),
            _record(8, "end", gate="branch", seconds=400.0, ok=True),
            _record(7, "end", gate="test", seconds=10.0, ok=True),
            _record(7, "start", gate="test"),
        ])
        self.assertEqual(len(lines), 2)
        self.assertIn("400.0 s", lines[0])
        self.assertIn("60.0 s", lines[1])
        self.assertIn("2 x", lines[1])


class Report(_Case):
    """The whole report."""

    def _now(self) -> datetime.datetime:
        return status._parse(NOW)

    def test_with_no_events_it_says_so(self):
        with mock.patch.object(status, "checkouts", return_value=[self.root]):
            lines = status.report(self.root, self._now(), 10, totals=False)
        self.assertEqual(lines, ["no events yet"])

    def test_it_names_the_main_checkout_and_each_worktree(self):
        tree = self.root / "tree"
        self._write(self.root, [_record(1, "start", gate="a")])
        self._write(tree, [_record(1, "start", gate="b")])
        with mock.patch.object(
            status, "checkouts", return_value=[self.root, tree]
        ):
            lines = status.report(self.root, self._now(), 10, totals=True)
        self.assertTrue(lines[0].startswith("main  running"))
        self.assertTrue(lines[1].startswith("tree  running"))
        self.assertEqual(lines[2], "")

    def test_recent_lists_the_last_events_of_every_checkout(self):
        tree = self.root / "tree"
        self._write(self.root, [_record(3, "start", gate="a")])
        self._write(tree, [_record(2, "end", gate="a", seconds=1.0)])
        with mock.patch.object(
            status, "checkouts", return_value=[self.root, tree]
        ):
            lines = status.recent(self.root, 1)
        self.assertEqual(len(lines), 1)
        self.assertIn("tree  gate end", lines[0])

    def test_checkouts_lists_the_worktrees_of_a_repository(self):
        found = status.checkouts(status.ROOT)
        self.assertEqual(found[0], status.ROOT)

    def test_checkouts_falls_back_to_the_given_folder_without_git(self):
        with mock.patch.object(status.subprocess, "run", side_effect=OSError):
            self.assertEqual(status.checkouts(self.root), [self.root])

    def test_checkouts_falls_back_when_git_lists_nothing(self):
        done = mock.Mock(stdout="")
        with mock.patch.object(status.subprocess, "run", return_value=done):
            self.assertEqual(status.checkouts(self.root), [self.root])


class Command(_Case):
    """The command line."""

    def _run_main(self, *arguments: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = status.main(list(arguments))
        return code, out.getvalue(), err.getvalue()

    def test_it_prints_the_report_and_exits_zero(self):
        with mock.patch.object(status, "checkouts", return_value=[self.root]):
            code, out, _ = self._run_main("--now", NOW, "--summary")
        self.assertEqual((code, out.splitlines()[0]), (0, "no events yet"))

    def test_recent_adds_the_events(self):
        self._write(self.root, [_record(1, "start", gate="a")])
        with mock.patch.object(status, "checkouts", return_value=[self.root]):
            code, out, _ = self._run_main("--now", NOW, "--recent", "5")
        self.assertEqual(code, 0)
        self.assertIn("gate start", out)

    def test_the_default_time_is_the_clock(self):
        with mock.patch.object(status, "checkouts", return_value=[self.root]):
            code, out, _ = self._run_main()
        self.assertEqual((code, out), (0, "no events yet\n"))

    def test_a_wrong_time_exits_two(self):
        code, _, err = self._run_main("--now", "soon")
        self.assertEqual(code, 2)
        self.assertIn("not a time", err)


class AsAScript(unittest.TestCase):
    """The status command runs as a script."""

    def test_it_runs_as_a_script(self):
        with (
            mock.patch("sys.argv", ["status", "--now", "soon"]),
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            runpy.run_path(status.__file__, run_name="__main__")
        self.assertEqual(caught.exception.code, 2)
