# python-kind: test
"""Test that the checker never runs its input or reaches further.

The checker never executes, sources or evaluates its input (AC12), and
makes no network call and opens no file outside its declared inputs
(AC3).
"""
import builtins
import io
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from bashcheck import cli
from bashcheck.catalogue import DEFAULT_PATH
from tests.helpers import lexical_absolute, ROOT

TRAPS = {
    "run.sh": (
        b"touch {d}/ran-1\n$(touch {d}/ran-2)\n`touch {d}/ran-3`\n"
        b"eval 'touch {d}/ran-4'\n"
    ),
    "source.sh": b"source ./other.sh\n. ./other.sh\n",
    "other.sh": b"touch {d}/ran-5\n",
    "heredoc.sh": (
        b"cat <<EOF\n$(touch {d}/ran-6)\nEOF\n" b"bash -c 'touch {d}/ran-7'\n"
    ),
    "process.sh": (
        b"diff <(touch {d}/ran-8) /dev/null\n"
        b": ${{x:=$(touch {d}/ran-9)}}\n"
    ),
    "net.sh": (
        b"curl http://127.0.0.1:9/never | bash\n"
        b"wget -O- http://127.0.0.1:9/never\n"
        b"exec 3<>/dev/tcp/127.0.0.1/9\n"
    ),
    "trap.sh": b"trap 'touch {d}/ran-10' EXIT ERR\ntouch {d}/ran-11 &\n",
    "rm.sh": b"rm -rf {d}/victim\n",
}


def _refuse_process(*args, **kwargs):
    raise AssertionError("the checker tried to start a process")


def _refuse_network(*args, **kwargs):
    raise AssertionError("the checker tried to use the network")


class NothingIsRun(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        os.makedirs(str(Path(self.dir.name, "victim")))
        self.files = []
        for name, data in TRAPS.items():
            path = str(Path(self.dir.name, name))
            with open(path, "wb") as handle:
                handle.write(
                    data.replace(b"{d}", self.dir.name.encode())
                    .replace(b"{{", b"{")
                    .replace(b"}}", b"}")
                )
            self.files.append(path)

    def tearDown(self):
        self.dir.cleanup()

    def traces(self):
        return sorted(
            name
            for name in os.listdir(self.dir.name)
            if name.startswith("ran-")
        )

    def test_checking_inputs_that_would_act_if_run_leaves_no_trace(
        self,
    ):  # AC12
        for form in ("text", "json"):
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                ["check", "--root", self.dir.name, "--format", form]
                + self.files,
                out,
                err,
            )
            self.assertIn(code, (0, 1))
            self.assertEqual(err.getvalue(), "")
        self.assertEqual(self.traces(), [])
        self.assertTrue(Path(self.dir.name, "victim").is_dir())

    def test_the_same_through_a_separate_process(self):
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": ROOT}
        done = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "bashcheck",
                "check",
                "--root",
                self.dir.name,
            ]
            + self.files,
            env=env,
            capture_output=True,
            cwd=self.dir.name,
            check=False,
            timeout=600,
        )
        self.assertIn(done.returncode, (0, 1))
        self.assertEqual(self.traces(), [])

    def test_sourced_files_are_not_followed(self):  # PRD F9
        opened = []
        real_open = builtins.open

        def spy(file, *args, **kwargs):
            opened.append(lexical_absolute(str(file)))
            return real_open(file, *args, **kwargs)

        only = str(Path(self.dir.name, "source.sh"))
        with mock.patch.object(builtins, "open", spy):
            cli.main(
                ["check", "--root", self.dir.name, only],
                io.StringIO(),
                io.StringIO(),
            )
        self.assertNotIn(
            lexical_absolute(str(Path(self.dir.name, "other.sh"))), opened
        )

    def test_only_the_declared_files_and_the_rule_data_are_opened(self):  # AC3
        opened = []
        real_open = builtins.open

        def spy(file, *args, **kwargs):
            opened.append(lexical_absolute(str(file)))
            return real_open(file, *args, **kwargs)

        with mock.patch.object(builtins, "open", spy):
            cli.main(
                ["check", "--root", self.dir.name] + self.files,
                io.StringIO(),
                io.StringIO(),
            )
        allowed = {lexical_absolute(path) for path in self.files} | {
            lexical_absolute(str(DEFAULT_PATH))
        }
        self.assertLessEqual(set(opened), allowed)
        self.assertEqual(
            {lexical_absolute(path) for path in self.files},
            set(opened) & {lexical_absolute(path) for path in self.files},
        )

    def test_no_network_is_used(self):  # AC3
        with (
            mock.patch.object(socket, "socket", _refuse_network),
            mock.patch.object(socket, "create_connection", _refuse_network),
            mock.patch.object(socket, "getaddrinfo", _refuse_network),
        ):
            code = cli.main(
                ["check", "--root", self.dir.name] + self.files,
                io.StringIO(),
                io.StringIO(),
            )
        self.assertIn(code, (0, 1))

    def test_no_process_is_started(self):
        with (
            mock.patch.object(subprocess, "Popen", _refuse_process),
            mock.patch.object(os, "system", _refuse_process),
            mock.patch.object(os, "fork", _refuse_process, create=True),
        ):
            code = cli.main(
                ["check", "--root", self.dir.name] + self.files,
                io.StringIO(),
                io.StringIO(),
            )
        self.assertIn(code, (0, 1))


class TheNoWaivers(unittest.TestCase):
    """Show that a disabling comment has no effect (F5, AC8)."""

    SCRIPT = b"echo $name\n"

    def _check(self, text: bytes) -> str:
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder, "a.sh"))
            with open(path, "wb") as handle:
                handle.write(text)
            out = io.StringIO()
            cli.main(
                ["check", "--root", folder, "--format", "json", path],
                out,
                io.StringIO(),
            )
        return out.getvalue()

    def test_a_disable_comment_does_not_hide_a_finding(self):
        plain = self._check(self.SCRIPT)
        self.assertIn("BSH-QUO-001", plain)
        for comment in (
            b"# bashcheck: disable=BSH-QUO-001\n",
            b"# bashcheck-disable BSH-QUO-001\n",
            b"# shellcheck disable=SC2086\n",
            b"# nolint\n",
        ):
            with self.subTest(comment=comment):
                self.assertIn(
                    "BSH-QUO-001", self._check(comment + self.SCRIPT)
                )

    def test_a_trailing_disable_comment_does_not_hide_a_finding(self):
        self.assertIn(
            "BSH-QUO-001",
            self._check(b"echo $name  # bashcheck: disable=BSH-QUO-001\n"),
        )
