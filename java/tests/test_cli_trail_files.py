# python-kind: test
"""What the trail writes, refuses and leaves behind (Java decision 016).

The trail is the one file the checker writes (PRD AC3, AC22). It is
checked before any work, written only after a complete run and before
the verdict is printed, and whole or absent.
"""

import builtins
import functools
import io
from pathlib import Path
import subprocess
import sys
from unittest import mock

from javacheck import catalogue, cli, sources
from javacheck.rules import base
from tests.test_system_support import JAVA_FOLDER, rules as packaged
from tests.test_trail_support import NAMES, WithTrail

ONE = [NAMES[0]]
INPUT_MESSAGE = "is one of the input files"
WRITE_MESSAGE = "cannot write the trail"
FULL = "No space left on device"
REFUSED = (2, "", True)
RUN = [sys.executable, "-B", "-m", "javacheck", "check", "--root"]


class Raises(base.Rule):
    """A rule that raises, to stop the run."""

    rule_id = "JAV-DOC-001"

    def check_source(self, source):
        """Raise.

        Args:
            source: The file.

        Raises:
            RuntimeError: Always.
        """
        raise RuntimeError("boom")


class HalfFile:
    """A file that writes ten bytes and then fails.

    Attributes:
        name: The name of the file.
        mode: The mode that it is opened with.
        error: The error that the write raises.
    """

    def __init__(self, name, mode, error):
        """Keep what is needed to open the real file.

        Args:
            name: The name.
            mode: The mode.
            error: The error that the write raises.
        """
        self.name = name
        self.mode = mode
        self.error = error

    def __enter__(self):
        """Give the file.

        Returns:
            This file.
        """
        return self

    def write(self, data):
        """Write ten bytes to the real file and raise.

        Args:
            data: The bytes.

        Raises:
            OSError: Always.
        """
        with builtins.open(self.name, self.mode) as handle:
            handle.write(data[:10])
        raise self.error

    def __exit__(self, kind, error, trace):
        """Do nothing: the real file is already closed.

        Args:
            kind: The type of the exception, if any.
            error: The exception, if any.
            trace: The traceback, if any.
        """


def opened_for_writing(call):
    """Run a function and list the files it opened for writing.

    Args:
        call: The function to run.

    Returns:
        What the function gave, and the names opened to write.
    """
    writes = []
    real = builtins.open

    def spy(file, mode="r", *args, **kwargs):
        if any(letter in str(mode) for letter in "wax+"):
            writes.append(sources.lexical_absolute(str(file)))
        return real(file, mode, *args, **kwargs)

    with mock.patch.object(builtins, "open", spy):
        return call(), writes


def run_command(argv):
    """Run a command that is not `check`, and give its exit code.

    Args:
        argv: The arguments after the program name.

    Returns:
        The exit code.
    """
    return cli.main(argv, out=io.StringIO(), err=io.StringIO())


class Seeing(io.StringIO):
    """An output that notes whether the trail was there at each write.

    Attributes:
        seen: For each write, whether the trail existed.
        trail: The trail file.
    """

    def __init__(self, trail):
        """Keep the trail file.

        Args:
            trail: The trail file.
        """
        super().__init__()
        self.seen = []
        self.trail = trail

    def write(self, text):
        """Note the trail, then write.

        Args:
            text: The text.

        Returns:
            The number of characters written.
        """
        self.seen.append(self.trail.exists())
        return super().write(text)


class OnlyTheNamedFileIsWritten(WithTrail):
    """Without the option nothing is written, with it only the trail."""

    def test_without_the_option_nothing_is_opened_for_writing(self):
        before = self.snapshot()
        result, writes = opened_for_writing(lambda: self.run_check(ONE))
        self.assertEqual(writes, [])
        self.assertEqual(result[0], 1)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(list(self.keep.iterdir()), [])

    def test_with_the_option_only_the_named_file_is_opened_for_writing(self):
        result, writes = opened_for_writing(lambda: self.trailed(ONE))
        self.assertEqual(result[0], 1)
        self.assertEqual(writes, [sources.lexical_absolute(str(self.trail))])
        names = [found.name for found in self.keep.iterdir()]
        self.assertEqual(names, ["out.trail"])

    def test_the_verdict_and_exit_code_are_the_same_with_and_without(self):
        for form in ("json", "text"):
            with self.subTest(form=form):
                plain = self.run_check(NAMES, form)
                self.assertEqual(plain, self.trailed(NAMES, form))
                self.trail.unlink()

    def test_the_other_commands_write_nothing(self):
        for argv in (["version"], ["rules"], ["explain", "DOC-001"]):
            with self.subTest(argv=argv):
                call = functools.partial(run_command, argv)
                code, writes = opened_for_writing(call)
                self.assertEqual((code, writes), (0, []))

    def test_an_old_trail_is_replaced(self):
        self.trail.write_text("an earlier trail\n", encoding="utf-8")
        self.trailed(ONE)
        self.assertNotIn("earlier", self.text())
        self.assertEqual(self.records()[0]["record"], "run")

    def test_the_trail_is_written_before_the_verdict_is_printed(self):
        out = Seeing(self.trail)
        trail = self.trail

        argv = ["check", "--root", str(self.root), "--trail", str(trail)]
        cli.main(
            [*argv, *ONE],
            data=catalogue.Catalogue.load(),
            rules=packaged(),
            out=out,
            err=io.StringIO(),
        )
        self.assertEqual(out.seen, [True])


def refusal(ran, message):
    """Summarise a run that was refused.

    Args:
        ran: The exit code, the output and the error.
        message: What the error should hold.

    Returns:
        The exit code, the output, and whether the error has it.
    """
    code, out, err = ran
    return code, out, message in err


class TheRefusals(WithTrail):
    """A trail that cannot be used is exit 2, with no verdict."""

    def test_the_trail_may_not_be_an_input(self):
        target = self.root / ONE[0]
        before = target.read_bytes()
        ran = self.trailed(ONE, trail=target)
        self.assertEqual(refusal(ran, INPUT_MESSAGE), REFUSED)
        self.assertEqual(target.read_bytes(), before)

    def test_an_input_spelled_in_another_way_is_still_refused(self):
        target = self.root / ONE[0]
        spelled = f"{self.root}/b/../a/./Faulty.java"
        ran = self.trailed(ONE, trail=spelled)
        self.assertEqual(refusal(ran, INPUT_MESSAGE), REFUSED)
        ran = self.trailed(["./" + ONE[0]], trail=target)
        self.assertEqual(refusal(ran, INPUT_MESSAGE), REFUSED)
        ran = self.trailed([str(target)], trail=target)
        self.assertEqual(refusal(ran, INPUT_MESSAGE), REFUSED)

    def test_a_dot_dot_above_the_top_is_dropped(self):
        self.assertEqual(sources.lexical_absolute("/../a/./b"), "/a/b")
        spelled = f"/../..{self.root}/a/../a/Faulty.java"
        ran = self.trailed(ONE, trail=spelled)
        self.assertEqual(refusal(ran, INPUT_MESSAGE), REFUSED)

    def test_a_link_to_an_input_is_refused(self):
        link = self.keep / "link.trail"
        link.symlink_to(self.root / ONE[0])
        before = (self.root / ONE[0]).read_bytes()
        ran = self.trailed(ONE, trail=link)
        self.assertEqual(refusal(ran, INPUT_MESSAGE), REFUSED)
        self.assertEqual((self.root / ONE[0]).read_bytes(), before)

    def test_a_path_that_cannot_be_followed_gives_exit_2_too(self):
        loop = self.keep / "loop"
        loop.symlink_to(loop)
        code, out, _ = self.trailed(ONE, trail=loop / "x")
        self.assertEqual((code, out), (2, ""))

    def test_the_folder_must_exist(self):
        missing = self.keep / "nowhere" / "out.trail"
        ran = self.trailed(ONE, trail=missing)
        self.assertEqual(refusal(ran, "its folder does not exist"), REFUSED)
        self.assertFalse(missing.parent.exists())

    def test_a_folder_that_cannot_be_looked_up_is_not_a_folder(self):
        with mock.patch.object(Path, "is_dir", side_effect=PermissionError):
            ran = self.trailed(ONE)
        self.assertEqual(refusal(ran, "its folder does not exist"), REFUSED)

    def test_it_is_refused_before_any_work_is_done(self):
        with mock.patch.object(
            sources, "load", side_effect=AssertionError("work")
        ):
            ran = self.trailed(ONE, trail=self.root / ONE[0])
        self.assertEqual(refusal(ran, INPUT_MESSAGE), REFUSED)

    def test_a_trail_that_is_a_folder_cannot_be_written(self):
        folder = self.keep / "folder"
        folder.mkdir()
        ran = self.trailed(ONE, trail=folder)
        self.assertEqual(refusal(ran, WRITE_MESSAGE), REFUSED)
        self.assertTrue(folder.is_dir())

    def test_a_trail_that_cannot_be_removed_gives_exit_2(self):
        self.trail.write_text("an earlier trail\n", encoding="utf-8")
        with mock.patch.object(
            sources.os, "remove", side_effect=PermissionError(13, "denied")
        ):
            ran = self.trailed(ONE)
        self.assertEqual(refusal(ran, WRITE_MESSAGE), REFUSED)


class WhenTheWriteFails(WithTrail):
    """A failed write gives exit 2, and the file is whole or absent."""

    def failing(self, error):
        """Make a write that puts down ten bytes and then fails.

        Args:
            error: The error to raise.

        Returns:
            The patch of `open` in the sources module.
        """

        def opener(name, mode):
            return HalfFile(name, mode, error)

        return mock.patch.object(sources, "open", opener, create=True)

    def test_a_write_that_fails_part_way_removes_the_file(self):
        with self.failing(OSError(28, FULL)):
            code, out, err = self.trailed(ONE)
        self.assertEqual((code, out), (2, ""))
        self.assertIn(f"{WRITE_MESSAGE} {self.trail}: {FULL}", err)
        self.assertFalse(self.trail.exists())

    def test_the_trail_is_an_error_even_when_the_verdict_is_a_pass(self):
        with self.failing(OSError(28, FULL)):
            code, out, _ = self.trailed([NAMES[4]])
        self.assertEqual((code, out), (2, ""))

    def test_a_removal_that_also_fails_still_gives_exit_2(self):
        removal = mock.patch.object(
            sources.os,
            "remove",
            side_effect=[FileNotFoundError, OSError(5, "x")],
        )
        with self.failing(OSError(28, FULL)), removal:
            code, out, _ = self.trailed(ONE)
        self.assertEqual((code, out), (2, ""))

    def test_an_error_with_no_text_is_still_reported(self):
        with self.failing(OSError()):
            code, _, err = self.trailed(ONE)
        self.assertEqual(code, 2)
        self.assertIn(WRITE_MESSAGE, err)


class ARunThatStopsLeavesNoTrail(WithTrail):
    """A run with no verdict leaves no trail, and not an old one."""

    def setUp(self):
        """Leave a trail from an earlier run."""
        super().setUp()
        self.trail.write_text("an earlier trail\n", encoding="utf-8")

    def run_trailed(self, names, root=None, rules=None, clock=None):
        """Run the command line function with the trail.

        Args:
            names: The file names.
            root: The root, by default the temporary one.
            rules: The rules, by default the packaged ones.
            clock: A clock in nanoseconds, or None.

        Returns:
            The exit code, the output and the error.
        """
        out, err = io.StringIO(), io.StringIO()
        argv = [
            "check",
            "--root",
            str(root or self.root),
            "--trail",
            str(self.trail),
        ]
        code = cli.main(
            [*argv, *names],
            data=catalogue.Catalogue.load(),
            out=out,
            err=err,
            rules=rules,
            clock=clock,
        )
        return code, out.getvalue(), err.getvalue()

    def test_a_rule_that_raises_gives_exit_3_and_no_trail(self):
        code, out, err = self.run_trailed(ONE, rules=[Raises()])
        self.assertEqual((code, out), (3, ""))
        self.assertIn("did not run", err)
        self.assertFalse(self.trail.exists())

    def test_a_parser_that_raises_gives_exit_3_and_no_trail(self):
        with mock.patch.object(
            sources.parse, "parse", side_effect=RuntimeError("boom")
        ):
            code, out, _ = self.run_trailed(ONE, rules=packaged())
        self.assertEqual((code, out), (3, ""))
        self.assertFalse(self.trail.exists())

    def test_the_time_limit_gives_exit_3_and_no_trail(self):
        ticks = iter(range(0, 10**12, 10**10))
        code, out, err = self.run_trailed(
            ONE, rules=packaged(), clock=lambda: next(ticks)
        )
        self.assertEqual((code, out), (3, ""))
        self.assertIn("did not run", err)
        self.assertFalse(self.trail.exists())

    def test_a_missing_input_gives_exit_2_and_no_trail(self):
        code, out, _ = self.run_trailed(["missing.java"], rules=packaged())
        self.assertEqual((code, out), (2, ""))
        self.assertFalse(self.trail.exists())

    def test_a_root_that_is_not_a_folder_gives_exit_2_and_no_trail(self):
        code, out, _ = self.run_trailed(
            ONE, root=self.keep / "no", rules=packaged()
        )
        self.assertEqual((code, out), (2, ""))
        self.assertFalse(self.trail.exists())

    def test_a_bad_configuration_gives_exit_2_and_no_trail(self):
        settings = self.write("bad.cfg", "no_such_limit = 1\n")
        out, err = io.StringIO(), io.StringIO()
        argv = ["check", "--root", str(self.root), "--config", str(settings)]
        code = cli.main(
            [*argv, "--trail", str(self.trail), *ONE], out=out, err=err
        )
        self.assertEqual((code, out.getvalue()), (2, ""))
        self.assertFalse(self.trail.exists())


class TheOption(WithTrail):
    """The option is listed, and works through a process too."""

    def test_help_lists_the_option(self):
        out = io.StringIO()
        with mock.patch.object(sys, "stdout", out):
            self.assertEqual(run_command(["check", "--help"]), 0)
        self.assertIn("--trail FILE", out.getvalue())
        self.assertIn("also write a record of every rule", out.getvalue())

    def process(self, cwd):
        """Run the checker as a process, with a trail.

        Args:
            cwd: The working folder.

        Returns:
            The finished process.
        """
        return subprocess.run(
            [*RUN, str(self.root), "--trail", str(self.trail), *NAMES],
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
            cwd=cwd,
            env={"PYTHONPATH": str(JAVA_FOLDER)},
        )

    def test_the_option_through_a_process(self):
        done = self.process(JAVA_FOLDER)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(len(self.records()), 2 + len(NAMES) * 136)
        self.assertEqual(done.stdout, self.run_check(NAMES, "text")[1])

    def test_a_process_gives_the_trail_of_the_function(self):
        self.trailed()
        first = self.text()
        self.trail.unlink()
        self.process(self.keep)
        self.assertEqual(first, self.text())
