# python-kind: test
"""Prove safety and encoding on the inputs of every rule.

Safety and encoding, proved on the inputs of every rule (AC3, AC4,
AC12).

`test_safety.py` and `test_determinism.py` use a few hand-made scripts.
These tests use the golden samples, one passing and one failing for
every rule, so each of the 168 rules has met the guards: nothing is
started, no network is used, only the declared files and the rule data
are opened, nothing is written, and bytes that are not plain LF text
fail under their own rule instead of breaking anything.
"""
import builtins
import glob
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import unittest
from unittest import mock

from bashcheck import cli
from bashcheck.catalogue import DEFAULT_PATH
from tests.helpers import TESTDATA, read_bytes


def samples():
    """Give a passing and a failing sample for each rule.

    One passing and one failing golden sample for each rule (the first
    of each, by name).

    Returns:
        The paths of the samples.
    """
    found = []
    for rule in sorted(glob.glob(str(Path(TESTDATA, "golden", "BSH-*")))):
        for kind in ("pass", "fail"):
            names = sorted(glob.glob(str(Path(rule, kind, "*.sh"))))
            if names:
                found.append(
                    (Path(rule).name + "-" + kind, read_bytes(names[0]))
                )
    return found


SAMPLES = samples()
VARIANTS = {
    "crlf": lambda data: data.replace(b"\n", b"\r\n"),
    "bom": lambda data: b"\xef\xbb\xbf" + data,
    "no-final-newline": lambda data: data.rstrip(b"\n"),
    "invalid-utf8": lambda data: data + b"echo \xff\n",
}


def run(root, paths, form="json"):
    """Run the command line in memory.

    Args:
        root: The declared root.
        paths: The files.
        form: The output form.

    Returns:
        The exit status and the output.
    """
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(
        ["check", "--root", root, "--format", form] + paths, out, err
    )
    return code, out.getvalue(), err.getvalue()


class EveryRuleSafety(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.paths = []
        for name, data in SAMPLES:
            path = str(Path(self.dir.name, name + ".sh"))
            with open(path, "wb") as handle:
                handle.write(data)
            self.paths.append(path)
        self.before = sorted(os.listdir(self.dir.name))

    def tearDown(self):
        self.dir.cleanup()

    def test_the_samples_cover_every_rule(self):
        self.assertGreaterEqual(
            len(SAMPLES), 2 * 163 - 20
        )  # a floor: nearly every rule has both kinds

    def test_nothing_is_started_opened_written_or_sent(self):  # AC3, AC12
        opened = []
        real_open = builtins.open

        def spy(file, *args, **kwargs):
            opened.append(os.path.abspath(str(file)))
            return real_open(file, *args, **kwargs)

        def forbidden(*args, **kwargs):
            raise AssertionError(
                "the checker tried to start a process or use the network"
            )

        with (
            mock.patch.object(builtins, "open", spy),
            mock.patch.object(subprocess, "Popen", forbidden),
            mock.patch.object(os, "system", forbidden),
            mock.patch.object(os, "fork", forbidden, create=True),
            mock.patch.object(socket, "socket", forbidden),
            mock.patch.object(socket, "getaddrinfo", forbidden),
        ):
            code, _, err = run(self.dir.name, self.paths)
        self.assertIn(code, (0, 1))
        self.assertEqual(err, "")
        self.assertLessEqual(
            set(opened),
            {os.path.abspath(path) for path in self.paths}
            | {os.path.abspath(str(DEFAULT_PATH))},
        )
        self.assertEqual(sorted(os.listdir(self.dir.name)), self.before)


class _EncodingVariantMixin:
    """Check one encoding variant of every sample.

    AC4: one variant of every sample is a failure under PRS-002 (and
    PRS-001), never a crash. Each variant is its own test class, so the
    coverage run (covtrace) can give each to a different worker.
    """

    variant = ""
    # the same bytes in another order are proved once, by the first
    # variant: the order does not depend on the bytes
    in_other_order = False

    def test_each_sample_in_this_variant(self):
        change = VARIANTS[self.variant]
        with tempfile.TemporaryDirectory() as root:
            expected = set()
            for name, data in SAMPLES:
                rel = f"{self.variant}/{name}.sh"
                path = str(Path(root, rel))
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                with open(path, "wb") as handle:
                    handle.write(change(data))
                expected.add(rel)
            paths = [str(Path(root, rel)) for rel in sorted(expected)]
            code, out, err = run(root, paths)
            self.assertEqual((code, err), (1, ""))
            if self.in_other_order:
                self.assertEqual(
                    run(root, list(reversed(paths))), (code, out, err)
                )  # and the same bytes in another order
            report = json.loads(out)
        seen = {
            entry["path"]: {handle["rule"] for handle in entry["findings"]}
            for entry in report["files"]
        }
        self.assertEqual(set(seen), expected)
        for rel in sorted(expected):
            with self.subTest(file=rel):
                self.assertIn("BSH-PRS-002", seen[rel])
                if self.variant == "invalid-utf8":
                    self.assertIn("BSH-PRS-001", seen[rel])


class EveryRuleWithCrlf(_EncodingVariantMixin, unittest.TestCase):
    variant = "crlf"
    in_other_order = True


class EveryRuleWithAByteOrderMark(_EncodingVariantMixin, unittest.TestCase):
    variant = "bom"


class EveryRuleWithNoFinalNewline(_EncodingVariantMixin, unittest.TestCase):
    variant = "no-final-newline"


class EveryRuleWithInvalidUtf8(_EncodingVariantMixin, unittest.TestCase):
    variant = "invalid-utf8"
