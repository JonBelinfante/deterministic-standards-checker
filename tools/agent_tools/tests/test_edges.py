# python-kind: test
"""Edges of the hooks and tools that no other test reaches.

Each test names a case that is easy to forget: a hook run as a script,
a call whose input is not an object, a failing git, a gate that prints
nothing.
"""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile
import types
import unittest
from unittest import mock

from tools.agent_tools import agent_defs, common, gate, takeback

HOOKS = Path(__file__).resolve().parents[3] / ".claude" / "hooks"
ENCODING = "utf-8"
NOTHING = "gate gave no answer"


def run_hook(name: str, argv: list[str], stdin: str = "") -> int:
    """Run a hook file as a script and give its exit code.

    Args:
        name: The file name in `.claude/hooks/`.
        argv: The arguments after the program name.
        stdin: What the hook reads on standard input.

    Returns:
        The code the script exited with.
    """
    with (
        mock.patch.object(sys, "argv", [name, *argv]),
        mock.patch.object(sys, "stdin", io.StringIO(stdin)),
        contextlib.redirect_stdout(io.StringIO()),
        self_exit() as caught,
    ):
        runpy.run_path(str(HOOKS / name), run_name="__main__")
    return caught[0]


@contextlib.contextmanager
def self_exit():
    """Catch the `SystemExit` of a script.

    Yields:
        A list that holds the exit code once the script has exited.
    """
    caught: list[int] = []
    try:
        yield caught
    except SystemExit as stop:
        caught.append(int(stop.code or 0))


class HooksRunAsScripts(unittest.TestCase):
    def test_briefs_answers_for_a_path_that_is_no_brief(self):
        with tempfile.TemporaryDirectory() as folder:
            code = run_hook("briefs.py", [folder, f"{folder}/x.md"])
        self.assertEqual(code, 1)

    def test_briefs_main_takes_its_arguments_from_the_process(self):
        namespace = runpy.run_path(str(HOOKS / "briefs.py"))
        with tempfile.TemporaryDirectory() as folder:
            argv = ["briefs", folder, f"{folder}/x.md"]
            with mock.patch.object(sys, "argv", argv):
                self.assertEqual(namespace["main"](), 1)

    def test_log_tools_ignores_a_call_it_cannot_read(self):
        self.assertEqual(run_hook("log_tools.py", [], "not json"), 0)

    def test_verbs_says_whether_a_command_is_outward(self):
        self.assertEqual(run_hook("verbs.py", ["git", "push"]), 1)
        self.assertEqual(run_hook("verbs.py", ["ls"]), 0)

    def test_verbs_main_takes_its_arguments_from_the_process(self):
        namespace = runpy.run_path(str(HOOKS / "verbs.py"))
        with mock.patch.object(sys, "argv", ["verbs", "git", "push"]):
            self.assertEqual(namespace["main"](), 1)

    def test_a_python_command_with_only_options_runs_no_module(self):
        namespace = runpy.run_path(str(HOOKS / "verbs.py"))
        module_of = namespace["_module_of"]
        self.assertEqual(module_of(["python3", "-B", "-u"]), "")
        self.assertEqual(module_of(["python3", "-X", "dev", "a/b.py"]),
                         "a.b")


class TheGuard(unittest.TestCase):
    def test_a_call_whose_input_is_not_an_object_names_no_path(self):
        namespace = runpy.run_path(str(HOOKS / "guard.py"))
        call = {"tool_input": "text", "cwd": "."}
        self.assertIsNone(namespace["_path_of"]("Read", call))


class TheAgentDefinitions(unittest.TestCase):
    def test_a_text_that_never_closes_still_gives_its_keys(self):
        self.assertEqual(agent_defs._top_keys('{"a": 1, "b": ['), {"a", "b"})

    def test_a_worktree_role_that_does_not_log_its_tools_is_named(self):
        role = types.SimpleNamespace(
            name="x", worktree=True, shared_rules=False)
        self.assertEqual(agent_defs._wiring(role, "nothing"),
                         ["x: a worktree role must log its tools"])


class TheGitOfTakeback(unittest.TestCase):
    def test_a_failing_git_command_cannot_run(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        with self.assertRaises(common.CannotRunError) as caught:
            takeback._git_ok(Path(folder.name), "rev-parse", "HEAD")
        self.assertIn("git rev-parse failed", str(caught.exception))


class TheGatesOfTakeback(unittest.TestCase):
    def run_with(self, out: str, err: str, where: Path | None = None):
        """Run `run_gates` with a gate that prints what is given.

        Args:
            out: What the gate writes on standard output.
            err: What the gate writes on standard error.
            where: The worktree to run in.

        Returns:
            What `run_gates` returned, and the arguments of the gate.
        """
        def fake(argv):
            sys.stdout.write(out)
            sys.stderr.write(err)
            fake.argv = argv
            return 1

        with mock.patch.object(gate, "main", side_effect=fake):
            return takeback.run_gates("python", ["build"], where), fake

    def test_the_answer_of_the_gate_is_read(self):
        answer = json.dumps({"gates": [{"name": "build"}]})
        found, fake = self.run_with(answer, "", Path("/somewhere"))
        self.assertEqual(found, (1, [{"name": "build"}]))
        self.assertEqual(fake.argv,
                         ["python", "build", "--root", "/somewhere"])

    def test_a_gate_that_prints_nothing_gives_what_it_wrote_on_stderr(self):
        with self.assertRaises(common.CannotRunError) as caught:
            self.run_with("", "no such gate\n")
        self.assertEqual(str(caught.exception), "no such gate")

    def test_a_gate_that_prints_nothing_at_all_gives_a_plain_message(self):
        with self.assertRaises(common.CannotRunError) as caught:
            self.run_with("", "")
        self.assertEqual(str(caught.exception), NOTHING)
