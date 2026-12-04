# python-kind: test
"""Test the optional trail of every rule execution.

The optional trail of every rule execution (decision 017, PRD F11 and
AC22).

The trail is a record of what each rule did on each file, for lineage,
proof of behaviour and audit. These tests say it is complete, true to
the verdict, deterministic and harmless, and that it is the only file
the checker writes. See the test strategy, section 8.2.
"""
from __future__ import annotations
import builtins
import contextlib
import glob
import hashlib
import io
import json
import os
from pathlib import Path
import pkgutil
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from bashcheck import cli, version
from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.base import Rule
from bashcheck.rules.registry import RULE_CLASSES, all_rules
from bashcheck.sources import remove_file, SourceFile, write_file
from bashcheck.trail import RECORD_KEYS, render
from tests.helpers import ROOT, TESTDATA, read_bytes

GOLDEN = str(Path(TESTDATA, "golden"))
COMFORT = sorted(glob.glob(str(Path(TESTDATA, "comfort", "*.sh"))))
RULE_IDS = sorted(cls.rule_id for cls in RULE_CLASSES)
CATALOGUE = Catalogue.load()

SMALL = read_bytes(TESTDATA, "comfort", "hello.sh")
BAD = b"f() {\n    echo $x \n}\nif true ;then\n  :\nfi\n"
BROKEN = b"#!/usr/bin/env bash\nif then\n"
LIBRARY = b"# script-kind: library\necho a\n"


class Ran:
    """The result of one run of the command line.

    Attributes:
        code: The exit status.
        out: Standard output.
        err: Standard error.
        written: The files written.
        removed: The files removed.
    """

    def __init__(self, code, out, err, written, removed):
        self.code, self.out, self.err, self.written, self.removed = (
            code,
            out,
            err,
            written,
            removed,
        )

    @property
    def trail(self):
        """Give the trail as text.

        Returns:
            The trail.
        """
        return self.written["/t/out.trail"].decode("utf-8")

    @property
    def records(self):
        """Give the records of the trail.

        Returns:
            The records.
        """
        return [json.loads(line) for line in self.trail.splitlines()]


@contextlib.contextmanager
def _patched(rules):
    """Let the folder /r exist, and run the given rules if any.

    Args:
        rules: The rules to run, or None for all of them.

    Yields:
        Nothing.
    """
    patches = [
        mock.patch("bashcheck.sources.os.path.isdir", return_value=True)
    ]
    if rules is not None:
        patches.append(mock.patch.object(cli, "all_rules", return_value=rules))
    for patch in patches:
        patch.start()
    try:
        yield
    finally:
        for patch in patches:
            patch.stop()


def _memory(files, fail_write, written):
    """Give a reader and a writer that work on files held in memory.

    Args:
        files: The bytes of each file, by path.
        fail_write: The message of a failing write, or none.
        written: Receives what is written, by path.

    Returns:
        The reader and the writer.
    """

    def reader(path):
        if path not in files:
            raise FileNotFoundError(2, "No such file or directory", path)
        return files[path]

    def writer(path, data):
        if fail_write:
            raise OSError(28, fail_write)
        written[path] = data

    return reader, writer


def _arguments(files, trail, form, extra):
    """Give the arguments of one run in memory.

    Args:
        files: The bytes of each file, by path.
        trail: The trail file, or none.
        form: The output form.
        extra: More arguments.

    Returns:
        The arguments.
    """
    return (
        ["check", "--root", "/r", "--format", form]
        + (["--trail", trail] if trail else [])
        + list(extra)
        + sorted(files)
    )


def go(
    files,
    *,
    trail="/t/out.trail",
    form="text",
    extra=(),
    fail_write=None,
    rules=None,
):
    """Run the command line in memory, capturing the trail.

    Args:
        files: The bytes of each file, by path.
        trail: The trail file.
        form: The output form.
        extra: More arguments.
        fail_write: Whether writing fails.
        rules: The rules to run.

    Returns:
        The result of the run.
    """
    written, removed = {}, []

    reader, writer = _memory(files, fail_write, written)
    argv = _arguments(files, trail, form, extra)
    out, err = io.StringIO(), io.StringIO()
    with _patched(rules):
        code = cli.main(
            argv,
            out,
            err,
            reader=reader,
            writer=writer,
            remover=removed.append,
        )
    return Ran(code, out.getvalue(), err.getvalue(), written, removed)


def inputs(**named):
    """Give named files under the root /r.

    Args:
        **named: The bytes of each file, by name.

    Returns:
        The files by path.
    """
    return {
        "/r/" + name.replace("_", "."): data for name, data in named.items()
    }


class TheTrailIsComplete(unittest.TestCase):
    """Check the order of the records.

    One run record, then for each file one file record and one record
    for each rule in ID order, then a result.
    """

    def _check_shape(self, ran, paths):
        records = ran.records
        self.assertEqual(records[0]["record"], "run")
        self.assertEqual(records[-1]["record"], "result")
        body = records[1:-1]
        self.assertEqual(len(body), len(paths) * (1 + len(RULE_IDS)))
        for index, path in enumerate(paths):
            block = body[
                index * (1 + len(RULE_IDS)) : (index + 1) * (1 + len(RULE_IDS))
            ]
            self.assertEqual(
                (block[0]["record"], block[0]["path"]), ("file", path)
            )
            self.assertEqual(
                [record["rule"] for record in block[1:]], RULE_IDS
            )
            self.assertTrue(
                all(
                    record["record"] == "rule" and record["path"] == path
                    for record in block[1:]
                )
            )

    def test_a_passing_file(self):
        self._check_shape(go(inputs(a_sh=SMALL)), ["a.sh"])

    def test_a_failing_file(self):
        self._check_shape(go(inputs(a_sh=BAD)), ["a.sh"])

    def test_a_file_that_does_not_parse(self):
        self._check_shape(go(inputs(a_sh=BROKEN)), ["a.sh"])

    def test_a_library(self):
        self._check_shape(go(inputs(a_sh=LIBRARY)), ["a.sh"])

    def test_several_files_in_the_order_of_the_verdict(self):
        ran = go(inputs(b_sh=SMALL, a_sh=BAD, c_sh=BROKEN))
        self._check_shape(ran, ["a.sh", "b.sh", "c.sh"])

    def test_every_rule_appears_once_and_none_is_silently_skipped(self):
        records = [
            record
            for record in go(inputs(a_sh=BAD)).records
            if record["record"] == "rule"
        ]
        self.assertEqual(len(records), len(RULE_IDS))
        self.assertEqual(
            len({record["rule"] for record in records}), len(RULE_IDS)
        )

    def test_every_record_has_exactly_the_documented_keys(self):
        for record in go(inputs(a_sh=BAD)).records:
            kind = record["record"]
            expected = RECORD_KEYS.get(kind)
            if expected is not None:
                self.assertEqual(list(record), expected, kind)
            else:
                allowed = {
                    "clean": [
                        "record",
                        "path",
                        "rule",
                        "stage",
                        "outcome",
                        "findings",
                    ],
                    "findings": [
                        "record",
                        "path",
                        "rule",
                        "stage",
                        "outcome",
                        "findings",
                        "at",
                    ],
                    "not-applicable": [
                        "record",
                        "path",
                        "rule",
                        "stage",
                        "outcome",
                        "reason",
                    ],
                }[record["outcome"]]
                self.assertEqual(list(record), allowed, record["rule"])


def _split_by_outcome(rules):
    """Split the rules of one file into applied and not applicable.

    Args:
        rules: The rule records of one file.

    Returns:
        The applied rules and the rules not applicable.
    """
    applied = [
        record["rule"]
        for record in rules
        if record["outcome"] != "not-applicable"
    ]
    not_applicable = [
        record["rule"]
        for record in rules
        if record["outcome"] == "not-applicable"
    ]
    return applied, not_applicable


def _positions_by_rule(entry):
    """Group the finding positions of one file by rule.

    Args:
        entry: The verdict of one file.

    Returns:
        The positions, by rule.
    """
    found = {}
    for finding in entry["findings"]:
        found.setdefault(finding["rule"], []).append(
            (finding["location"]["line"], finding["location"]["column"])
        )
    return found


def _with_findings(rules):
    """Give the records of the rules that found something.

    Args:
        rules: The rule records of one file.

    Returns:
        Those records.
    """
    return [record for record in rules if record["outcome"] == "findings"]


def _without_findings(rules):
    """Give the records of the rules that found nothing.

    Args:
        rules: The rule records of one file.

    Returns:
        Those records.
    """
    return [record for record in rules if record["outcome"] != "findings"]


class TheTrailIsTrueToTheVerdict(unittest.TestCase):
    def test_it_agrees_with_the_verdict_rule_by_rule(self):
        files = inputs(a_sh=BAD, b_sh=SMALL, c_sh=BROKEN)
        ran = go(files, form="json")
        verdict = json.loads(ran.out)
        by_file = {}
        for record in ran.records:
            if record["record"] == "rule":
                by_file.setdefault(record["path"], []).append(record)
        for entry in verdict["files"]:
            rules = by_file[entry["path"]]
            with self.subTest(file=entry["path"]):
                applied, not_applicable = _split_by_outcome(rules)
                self.assertEqual(applied, entry["rulesApplied"])
                self.assertEqual(not_applicable, entry["rulesNotApplicable"])
                found = _positions_by_rule(entry)
                for record in _with_findings(rules):
                    self.assertEqual(
                        sorted(map(tuple, record["at"])),
                        sorted(found[record["rule"]]),
                        record["rule"],
                    )
                    self.assertEqual(
                        record["findings"], len(found[record["rule"]])
                    )
                for record in _without_findings(rules):
                    self.assertNotIn(record["rule"], found, record["rule"])
                self.assertEqual(
                    sum(record.get("findings", 0) for record in rules),
                    len(entry["findings"]),
                )

    def test_the_result_record_agrees_with_the_verdict(self):
        ran = go(inputs(a_sh=BAD, b_sh=SMALL), form="json")
        verdict, result = json.loads(ran.out), ran.records[-1]
        self.assertEqual(result["result"], verdict["result"])
        self.assertEqual(result["files"], 2)
        self.assertEqual(
            result["findings"],
            sum(len(entry["findings"]) for entry in verdict["files"]),
        )


class TheReasonsAreRight(unittest.TestCase):
    def reasons(self, data):
        return {
            record["rule"]: record.get("reason")
            for record in go(inputs(a_sh=data)).records
            if record["record"] == "rule"
            and record["outcome"] == "not-applicable"
        }

    def test_a_rule_limited_to_a_higher_tier_says_outside_tier(self):
        self.assertEqual(self.reasons(SMALL)["BSH-OBS-004"], "outside-tier")
        self.assertEqual(
            self.reasons(SMALL)["BSH-OBS-006"], "outside-tier"
        )  # large only

    def test_a_file_that_does_not_parse_says_no_tree(self):
        reasons = self.reasons(BROKEN)
        self.assertEqual(reasons["BSH-FLO-001"], "no-tree")

    def test_a_rule_with_nothing_to_check_says_so(self):
        self.assertEqual(
            self.reasons(SMALL)["BSH-ARR-001"], "nothing-to-check"
        )

    def test_the_three_reasons_are_the_only_ones(self):
        seen = set()
        for data in (SMALL, BAD, BROKEN, LIBRARY):
            seen |= set(self.reasons(data).values())
        self.assertEqual(seen, {"outside-tier", "no-tree", "nothing-to-check"})

    def test_only_a_not_applicable_rule_has_a_reason(self):
        for record in go(inputs(a_sh=BAD)).records:
            if record["record"] == "rule":
                self.assertEqual(
                    "reason" in record, record["outcome"] == "not-applicable"
                )


class TheTrailCarriesLineage(unittest.TestCase):
    def test_the_file_record_names_the_bytes_that_were_judged(self):
        record = next(
            entry
            for entry in go(inputs(a_sh=BAD)).records
            if entry["record"] == "file"
        )
        self.assertEqual(record["sha256"], hashlib.sha256(BAD).hexdigest())
        self.assertEqual(record["bytes"], len(BAD))
        self.assertEqual(record["parsed"], True)
        self.assertEqual(go(inputs(a_sh=BROKEN)).records[1]["parsed"], False)

    def test_the_run_record_names_the_rule_text_versions_and_thresholds(self):
        """Check the run record names the rule text versions and.

        Check that the run record names the rule text the versions and
        the thresholds.
        """
        run = go(inputs(a_sh=BAD)).records[0]
        packed = pkgutil.get_data("bashcheck", "data/rules.json")
        self.assertEqual(
            run["catalogueSha256"], hashlib.sha256(packed).hexdigest()
        )
        self.assertEqual(
            (run["checker"], run["checkerVersion"]),
            (version.NAME, version.VERSION),
        )
        self.assertEqual(run["standardVersion"], CATALOGUE.standard_version)
        self.assertEqual(
            run["constitutionVersion"], CATALOGUE.constitution_version
        )
        self.assertEqual(
            run["parser"],
            {"name": version.PARSER_NAME, "version": version.PARSER_VERSION},
        )
        self.assertEqual(run["config"], Thresholds().as_dict())
        self.assertEqual(
            (run["rulesInStandard"], run["rulesChecked"]),
            (len(RULE_IDS), len(RULE_IDS)),
        )

    def test_the_thresholds_in_force_are_recorded(self):
        files = {"/r/a.sh": BAD, "/r/c.cfg": b"max_line_length = 60\n"}
        out, err, written = io.StringIO(), io.StringIO(), {}
        with mock.patch("bashcheck.sources.os.path.isdir", return_value=True):
            cli.main(
                [
                    "check",
                    "--root",
                    "/r",
                    "--config",
                    "/r/c.cfg",
                    "--trail",
                    "/t/x",
                    "/r/a.sh",
                ],
                out,
                err,
                reader=lambda path: files[path],
                writer=lambda path, content: written.__setitem__(
                    path, content
                ),
                remover=lambda path: None,
            )
        run = json.loads(written["/t/x"].decode().splitlines()[0])
        self.assertEqual(run["config"]["max_line_length"], 60)

    def test_the_result_record_ties_the_trail_to_the_verdict(self):
        ran = go(inputs(a_sh=BAD), form="json")
        self.assertEqual(
            ran.records[-1]["verdictSha256"],
            hashlib.sha256(ran.out.encode("utf-8")).hexdigest(),
        )

    def test_the_verdict_hash_is_the_json_form_whichever_form_was_printed(
        self,
    ):
        as_text = go(inputs(a_sh=BAD), form="text").records[-1][
            "verdictSha256"
        ]
        as_json = go(inputs(a_sh=BAD), form="json").records[-1][
            "verdictSha256"
        ]
        self.assertEqual(as_text, as_json)

    def test_a_change_to_the_file_changes_its_hash_and_nothing_about_the_rules(
        self,
    ):
        one = go(inputs(a_sh=BAD)).records
        two = go(inputs(a_sh=BAD + b"# x\n")).records
        self.assertNotEqual(one[1]["sha256"], two[1]["sha256"])
        self.assertEqual(one[0], two[0])


class TheTrailHoldsNothingThatVaries(unittest.TestCase):
    def test_no_time_host_user_environment_or_absolute_path(self):
        text = go(inputs(a_sh=BAD)).trail
        for forbidden in (os.getcwd(), str(Path.home()), ROOT, "/r/", "/t/"):
            self.assertNotIn(forbidden, text, forbidden)
        # A user name, a host name and the process number are short
        # words or digits that can occur in the trail by chance (a rule
        # ID, a word such as "tier", a SHA-256: the check failed the CI
        # run on the v0.5.0 tag on the digits 2209 inside a digest). So
        # each is looked for only as a whole token, with a name
        # character on neither side.
        for name in (
            os.environ.get("USER", "-user-"),
            os.uname().nodename,
            str(os.getpid()),
        ):
            self.assertIsNone(
                re.search(
                    rf"(?<![A-Za-z0-9_.-]){re.escape(name)}(?![A-Za-z0-9_.-])",
                    text,
                ),
                name,
            )

    def test_it_does_not_name_its_own_path(self):
        self.assertNotIn("out.trail", go(inputs(a_sh=BAD)).trail)
        self.assertEqual(
            go(inputs(a_sh=BAD), trail="/t/out.trail").trail,
            go(inputs(a_sh=BAD), trail="/t/out.trail").trail,
        )

    def test_paths_are_relative_to_the_root(self):
        paths = {
            record["path"]
            for record in go(inputs(a_sh=BAD, b_sh=SMALL)).records
            if "path" in record
        }
        self.assertEqual(paths, {"a.sh", "b.sh"})

    def test_the_only_keys_are_the_documented_ones(self):
        keys = set()
        for record in go(inputs(a_sh=BAD, b_sh=BROKEN)).records:
            keys |= set(record)
        self.assertEqual(
            keys,
            {
                "record",
                "checker",
                "checkerVersion",
                "standardVersion",
                "constitutionVersion",
                "parser",
                "catalogueSha256",
                "config",
                "rulesInStandard",
                "rulesChecked",
                "path",
                "sha256",
                "bytes",
                "tier",
                "parsed",
                "rule",
                "stage",
                "outcome",
                "findings",
                "at",
                "reason",
                "result",
                "files",
                "verdictSha256",
            },
        )

    def test_it_is_plain_ascii_safe_json_lines(self):
        text = go(inputs(a_sh=BAD)).trail
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\r", text)
        self.assertTrue(
            all(
                line.startswith("{") and line.endswith("}")
                for line in text.splitlines()
            )
        )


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


class OnlyTheNamedFileIsEverWritten(unittest.TestCase):
    """Check what the checker opens for writing, with real files.

    Real files, in a folder of their own: what the checker opens for
    writing.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.script = str(Path(self.tmp.name, "a.sh"))
        with open(self.script, "wb") as handle:
            handle.write(BAD)
        self.trail = str(Path(self.tmp.name, "out.trail"))

    def opened_for_writing(self, argv):
        writes = []
        real_open = builtins.open

        def spy(file, mode="r", *args, **kwargs):
            if any(letter in str(mode) for letter in "wax+"):
                writes.append(os.path.abspath(str(file)))
            return real_open(file, mode, *args, **kwargs)

        with mock.patch("builtins.open", spy):
            code = cli.main(argv, io.StringIO(), io.StringIO())
        return code, writes

    def test_without_the_option_nothing_is_written(self):
        code, writes = self.opened_for_writing(
            ["check", "--root", self.tmp.name, self.script]
        )
        self.assertEqual((code, writes), (1, []))
        self.assertEqual(os.listdir(self.tmp.name), ["a.sh"])

    def test_with_the_option_only_the_named_file_is_written(self):
        """Check with the option only the named file is written.

        Check that with the option exactly one file is written and it is
        the one named.
        """
        code, writes = self.opened_for_writing(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ]
        )
        self.assertEqual((code, writes), (1, [os.path.abspath(self.trail)]))
        self.assertEqual(
            sorted(os.listdir(self.tmp.name)), ["a.sh", "out.trail"]
        )

    def test_the_file_on_disk_is_the_trail(self):
        cli.main(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ],
            io.StringIO(),
            io.StringIO(),
        )
        with open(self.trail, "rb") as handle:
            data = handle.read()
        self.assertEqual(
            data.count(b"\n"), len(RULE_IDS) + 3
        )  # run, file, one for each rule, result
        self.assertEqual(json.loads(data.splitlines()[0])["record"], "run")

    def test_an_old_trail_is_replaced(self):
        with open(self.trail, "wb") as handle:
            handle.write(b"old\n")
        cli.main(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ],
            io.StringIO(),
            io.StringIO(),
        )
        with open(self.trail, "rb") as handle:
            self.assertNotIn(b"old", handle.read())


class NoTrailForARunThatStops(unittest.TestCase):
    """Check that a run that stops leaves no trail.

    A trail is written only after a complete run. A run that stops must
    leave none, not an old one.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.script = str(Path(self.tmp.name, "a.sh"))
        with open(self.script, "wb") as handle:
            handle.write(BAD)
        self.trail = str(Path(self.tmp.name, "out.trail"))
        with open(self.trail, "wb") as handle:
            handle.write(b"a trail left by an earlier run\n")

    def run_cli(self, argv, **patches):
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.multiple(cli, **patches)
            if patches
            else mock.patch.object(cli, "load", cli.load)
        ):
            code = cli.main(argv, out, err)
        return code, out.getvalue(), err.getvalue()

    def test_a_rule_that_raises_leaves_no_trail(self):
        class Boom(Rule):
            rule_id = "BSH-QUO-001"

            def check(self, source, config):
                raise RuntimeError("boom")

        code, out, _err = self.run_cli(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                self.script,
            ],
            all_rules=lambda: [Boom()],
        )
        self.assertEqual((code, out), (3, ""))
        self.assertFalse(Path(self.trail).exists())

    def test_the_time_limit_leaves_no_trail(self):
        with mock.patch(
            "bashcheck.deadline.time.monotonic",
            side_effect=range(0, 10000, 10),
        ):
            code, out, err = self.run_cli(
                [
                    "check",
                    "--root",
                    self.tmp.name,
                    "--trail",
                    self.trail,
                    self.script,
                ]
            )
        self.assertEqual((code, out), (3, ""))
        self.assertIn("took longer than 5 seconds", err)
        self.assertFalse(Path(self.trail).exists())

    def test_a_usage_error_leaves_no_trail(self):
        code, out, _err = self.run_cli(
            [
                "check",
                "--root",
                self.tmp.name,
                "--trail",
                self.trail,
                str(Path(self.tmp.name, "missing.sh")),
            ]
        )
        self.assertEqual((code, out), (2, ""))
        self.assertFalse(Path(self.trail).exists())

    def test_a_file_outside_the_root_leaves_no_trail(self):
        code, out, _err = self.run_cli(
            [
                "check",
                "--root",
                str(Path(self.tmp.name, "nowhere")),
                "--trail",
                self.trail,
                self.script,
            ]
        )
        self.assertEqual((code, out), (2, ""))
        self.assertFalse(Path(self.trail).exists())


def _refuse_removal(path):
    """Refuse to remove a file.

    Args:
        path: The file.

    Raises:
        PermissionError: Always.
    """
    raise PermissionError(13, "Permission denied", path)


class ATrailThatCannotBeKeptIsAnError(unittest.TestCase):
    def test_a_folder_that_does_not_exist(self):
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            [
                "check",
                "--root",
                "/r",
                "--trail",
                "/no/such/folder/out.trail",
                "/r/a.sh",
            ],
            out,
            err,
            reader=lambda path: SMALL,
        )
        self.assertEqual((code, out.getvalue()), (2, ""))
        self.assertIn("its folder does not exist", err.getvalue())

    def test_the_trail_may_not_be_one_of_the_inputs(self):
        ran = go(inputs(a_sh=SMALL), trail="/r/a.sh")
        self.assertEqual((ran.code, ran.out), (2, ""))
        self.assertIn("is one of the input files", ran.err)
        self.assertEqual(
            (ran.written, ran.removed), ({}, [])
        )  # nothing touched

    def test_a_pass_still_fails_the_run_when_the_trail_cannot_be_written(self):
        ran = go(inputs(a_sh=SMALL), fail_write="No space left on device")
        self.assertEqual((ran.code, ran.out), (2, ""))
        self.assertIn("cannot write the trail", ran.err)
        self.assertIn("No space left on device", ran.err)

    def test_no_verdict_is_printed_when_the_trail_cannot_be_kept(self):
        ran = go(inputs(a_sh=BAD), fail_write="Permission denied")
        self.assertEqual(ran.out, "")

    def test_an_old_trail_is_removed_before_the_work_starts(self):
        ran = go(inputs(a_sh=SMALL))
        self.assertEqual(ran.removed, ["/t/out.trail"])

    def test_a_trail_that_cannot_be_removed_is_an_error(self):
        out, err = io.StringIO(), io.StringIO()

        with mock.patch("bashcheck.sources.os.path.isdir", return_value=True):
            code = cli.main(
                [
                    "check",
                    "--root",
                    "/r",
                    "--trail",
                    "/t/out.trail",
                    "/r/a.sh",
                ],
                out,
                err,
                reader=lambda name: SMALL,
                remover=_refuse_removal,
            )
        self.assertEqual((code, out.getvalue()), (2, ""))
        self.assertIn("cannot write the trail", err.getvalue())


class AFileIsWholeOrAbsent(unittest.TestCase):
    def test_a_write_that_fails_part_way_leaves_no_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder, "out.trail"))
            real_open = builtins.open

            class Failing:
                """A file whose write fails part way.

                Attributes:
                    handle: The real file.
                """

                def __init__(self, handle):
                    self.handle = handle

                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    self.handle.close()

                def write(self, data):
                    self.handle.write(data[:5])
                    raise OSError(28, "No space left on device")

            def spy(file, mode="r", *args, **kwargs):
                handle = real_open(file, mode, *args, **kwargs)
                return Failing(handle) if "w" in mode else handle

            with mock.patch("builtins.open", spy), self.assertRaises(OSError):
                write_file(path, b"0123456789")
            self.assertFalse(Path(path).exists())

    def test_a_write_that_works_leaves_the_whole_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder, "out.trail"))
            write_file(path, b"0123456789")
            with open(path, "rb") as handle:
                self.assertEqual(handle.read(), b"0123456789")

    def test_removing_what_is_not_there_is_fine(self):
        with tempfile.TemporaryDirectory() as folder:
            remove_file(str(Path(folder, "nothing")))


def _ungated():
    """Give the rule catalogue with every rule open to every tier.

    The rule catalogue with every rule open to every tier. The golden
    cases are fragments too small to select a tier, so for them (as in
    test_golden.py) a tier-limited rule is run directly. Only the tier
    gate is removed.

    Returns:
        The catalogue.
    """
    data = json.loads(
        pkgutil.get_data("bashcheck", "data/rules.json").decode("utf-8")
    )
    for rule in data["rules"]:
        rule["tiers"] = "all"
    return Catalogue(data)


UNGATED = _ungated()


_TRAILS: dict[tuple[str, str], list[dict[str, object]]] = {}


def one_rule_trail(rule, path):
    """Give the trail of one rule on one golden case.

    The trail of one rule on one golden case, through the real
    orchestrator and the real trail renderer. Each case is run once for
    all the tests that read it.

    Args:
        rule: The rule.
        path: The case.

    Returns:
        The records.
    """
    if (rule.rule_id, path) not in _TRAILS:
        _TRAILS[(rule.rule_id, path)] = _one_rule_trail(rule, path)
    return _TRAILS[(rule.rule_id, path)]


def _one_rule_trail(rule, path):
    verdict = Orchestrator(UNGATED, [rule], Thresholds()).check(
        [SourceFile(Path(path).name, read_bytes(path))]
    )
    return [
        json.loads(line)
        for line in render(verdict).splitlines()
        if '"record":"rule"' in line
    ][0]


def expected_positions(path):
    """Read the recorded finding positions of a case.

    Args:
        path: The case.

    Returns:
        The positions.
    """
    with open(path[:-3] + ".expected", encoding="utf-8") as handle:
        return [
            tuple(int(number) for number in word.split(":"))
            for word in handle.read().split()
        ]


# Rules that are applicable only when they have a finding, so the trail
# can never show them as `clean`. The trail made this visible. It is how
# the rule is written, and changing it is a change to the rule's
# behaviour (decision 010).
NEVER_CLEAN = {
    "BSH-FLO-006": (
        "applicable only where a `$?` is tested outside a trap handler; "
        "every such use is a finding, and a permitted use does not make "
        "the rule applicable"
    )
}


class TheTrailShowsWhatEveryRuleDoes(unittest.TestCase):
    """Check the trail against the golden cases.

    Proof of behaviour: the trail says, for each rule, what the golden
    cases say it must do.
    """

    def cases(self, kind):
        for rule in all_rules():
            paths = sorted(
                glob.glob(str(Path(GOLDEN, rule.rule_id, kind, "*.sh")))
            )
            for path in paths:
                yield rule, path

    def test_a_failing_case_is_reported_as_findings_at_the_recorded_positions(
        self,
    ):
        checked = 0
        for rule, path in self.cases("fail"):
            record = one_rule_trail(rule, path)
            with self.subTest(rule=rule.rule_id, case=Path(path).name):
                self.assertEqual(record["outcome"], "findings")
                self.assertEqual(
                    [tuple(position) for position in record["at"]],
                    expected_positions(path),
                )
                self.assertEqual(
                    record["findings"], len(expected_positions(path))
                )
            checked += 1
        self.assertGreaterEqual(
            checked, 500
        )  # a floor, so no case is silently skipped

    def test_a_passing_case_is_never_reported_as_findings(self):
        checked = 0
        for rule, path in self.cases("pass"):
            record = one_rule_trail(rule, path)
            with self.subTest(rule=rule.rule_id, case=Path(path).name):
                self.assertIn(record["outcome"], ("clean", "not-applicable"))
                self.assertNotIn("at", record)
            checked += 1
        self.assertGreaterEqual(checked, 500)

    def test_every_rule_is_shown_to_find_a_fault(self):
        found = set()
        for rule, path in self.cases("fail"):
            if one_rule_trail(rule, path)["outcome"] == "findings":
                found.add(rule.rule_id)
        self.assertEqual(sorted(found), RULE_IDS)

    def test_every_rule_is_shown_to_apply_and_find_nothing_somewhere(self):
        """Show each rule to be clean at least once.

        Across the passing cases and the reference scripts, each rule is
        `clean` at least once: it can run to the end and say nothing, so
        a rule that only ever skipped itself would be caught.
        """
        clean = set()
        for rule, path in self.cases("pass"):
            if one_rule_trail(rule, path)["outcome"] == "clean":
                clean.add(rule.rule_id)
        for path in COMFORT:
            ran = go({"/r/" + Path(path).name: read_bytes(path)})
            clean |= {
                record["rule"]
                for record in ran.records
                if record["record"] == "rule" and record["outcome"] == "clean"
            }
        self.assertEqual(
            sorted(set(RULE_IDS) - clean - set(NEVER_CLEAN)),
            [],
            "rules never seen applying and finding nothing",
        )
        self.assertEqual(
            sorted(clean & set(NEVER_CLEAN)),
            [],
            "a rule listed in NEVER_CLEAN has now been seen "
            "clean: update the list",
        )


class TheReferenceScriptsAreShownToBeExercised(unittest.TestCase):
    """Check the reference scripts in the trail (AC13, AC22).

    AC13 and AC22 together: all five reference scripts pass, and the
    trail shows every rule ran on each.
    """

    def test_no_rule_finds_anything_and_every_rule_has_a_record(self):
        for path in COMFORT:
            ran = go({"/r/" + Path(path).name: read_bytes(path)})
            rules = [
                record for record in ran.records if record["record"] == "rule"
            ]
            with self.subTest(script=Path(path).name):
                self.assertEqual(ran.code, 0)
                self.assertEqual(len(rules), len(RULE_IDS))
                self.assertEqual(
                    [
                        record
                        for record in rules
                        if record["outcome"] == "findings"
                    ],
                    [],
                )
                self.assertEqual(ran.records[-1]["result"], "pass")

    def test_the_tier_gate_shows_in_the_trail(self):
        """Show the tier gate in the trail.

        Thirteen rules are limited to a higher tier: eleven to medium
        and large, two to large only. A small script shows all thirteen
        as outside its tier, a medium one the two large-only, and a
        large one none.
        """
        outside = {}
        for path in COMFORT:
            ran = go({"/r/" + Path(path).name: read_bytes(path)})
            tier = next(
                record["tier"]
                for record in ran.records
                if record["record"] == "file"
            )
            outside[tier] = sum(
                1
                for record in ran.records
                if record["record"] == "rule"
                and record.get("reason") == "outside-tier"
            )
        self.assertEqual(
            outside, {"small": 13, "medium": 2, "large": 0, None: 13}
        )  # None: runtime.sh, a library has no tier
