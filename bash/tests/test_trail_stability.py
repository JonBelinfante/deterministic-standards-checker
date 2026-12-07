# python-kind: test
"""Test that the trail is the same everywhere and changes nothing else.

Part of the trail tests (decision 017, PRD F11 and AC22); see the test
strategy, section 8.2.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.helpers import ROOT
from tests.trail_support import BAD, BROKEN, RULE_IDS, SMALL, go, inputs


class TheTrailIsTheSameEverywhere(unittest.TestCase):
    """Check that the same inputs give the same trail.

    The same inputs give the same trail byte for byte: on repeat, in
    another order, another folder, another locale.
    """

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.files = {
            "good.sh": SMALL,
            "bad.sh": BAD,
            "broken.sh": BROKEN,
            "sub/deep.sh": b"echo a\n",
        }
        for name, data in cls.files.items():
            path = str(Path(cls.tmp.name, name))
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "wb") as handle:
                handle.write(data)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _trail(self, names=None, *, cwd=ROOT, env=None, out_name="out.trail"):
        names = names or sorted(self.files)
        out_dir = (
            tempfile.mkdtemp(dir=self.tmp.name + "/..")
            if False
            else tempfile.mkdtemp()
        )
        out = str(Path(out_dir, out_name))
        environment = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": ROOT}
        environment.update(env or {})
        cmd = [
            sys.executable,
            "-B",
            "-m",
            "bashcheck",
            "check",
            "--root",
            self.tmp.name,
            "--trail",
            out,
        ]
        cmd += [str(Path(self.tmp.name, name)) for name in names]
        done = subprocess.run(
            cmd,
            cwd=cwd,
            env=environment,
            capture_output=True,
            check=False,
            timeout=600,
        )
        self.assertEqual(done.returncode, 1, done.stderr)
        with open(out, "rb") as handle:
            data = handle.read()
        os.remove(out)
        os.rmdir(out_dir)
        return data

    def test_the_run_is_meaningful(self):
        data = self._trail()
        self.assertEqual(data.count(b'"record":"rule"'), 4 * len(RULE_IDS))

    def test_repeat_runs(self):
        first = self._trail()
        self.assertEqual(self._trail(), first)

    def test_files_given_in_another_order_and_repeated(self):
        base = self._trail()
        self.assertEqual(self._trail(list(reversed(sorted(self.files)))), base)
        self.assertEqual(
            self._trail(sorted(self.files) + sorted(self.files)[:2]), base
        )

    def test_another_working_directory(self):
        with tempfile.TemporaryDirectory() as elsewhere:
            self.assertEqual(self._trail(cwd=elsewhere), self._trail())

    def test_another_name_and_place_for_the_trail_file(self):
        self.assertEqual(
            self._trail(out_name="elsewhere-and-other.jsonl"), self._trail()
        )

    def test_another_locale_time_zone_and_hash_seed(self):
        base = self._trail()
        for env in (
            {"LC_ALL": "C"},
            {"LC_ALL": "fr_FR.UTF-8", "LANG": "fr_FR.UTF-8"},
            {"TZ": "Pacific/Auckland"},
            {"PYTHONHASHSEED": "1"},
            {"PYTHONHASHSEED": "987"},
            {"HOSTNAME": "somewhere-else", "USER": "nobody"},
        ):
            self.assertEqual(self._trail(env=env), base, env)


class AskingForATrailChangesNothingElse(unittest.TestCase):
    def test_the_verdict_and_the_exit_code_are_the_same_with_and_without_it(
        self,
    ):
        cases = {
            "pass": inputs(a_sh=SMALL),
            "fail": inputs(a_sh=BAD),
            "broken": inputs(a_sh=BROKEN),
            "mixed": inputs(a_sh=SMALL, b_sh=BAD, c_sh=BROKEN),
        }
        for name, files in cases.items():
            for form in ("text", "json"):
                with self.subTest(case=name, form=form):
                    with_trail = go(files, form=form)
                    without = go(files, form=form, trail=None)
                    self.assertEqual(
                        (with_trail.code, with_trail.out, with_trail.err),
                        (without.code, without.out, without.err),
                    )
                    self.assertEqual(without.written, {})

    def test_the_exit_code_still_says_pass_or_fail(self):
        self.assertEqual(go(inputs(a_sh=SMALL)).code, 0)
        self.assertEqual(go(inputs(a_sh=BAD)).code, 1)
