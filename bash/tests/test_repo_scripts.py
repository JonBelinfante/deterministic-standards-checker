# python-kind: test
"""Test the shell files of this repository.

Every shell file in this repository, apart from the golden samples, is
clean under the function-name rules (NAM-006, NAM-007 and FUN-004,
decision 018), and the portability harness meets the whole standard.

The golden samples are left out because their failing cases are meant to
fail. The other files are the reference scripts, the reformatted copies
of them, the canonical blocks, the portability harness and the parser
test inputs.
"""
import glob
import os
from pathlib import Path
import unittest

from bashcheck.blocks import canonical_lines
from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.fun import Fun004
from bashcheck.rules.nam import Nam006, Nam007
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile
from tests.helpers import ROOT
from tools.runtime_blocks import code_of

RULES = (Nam006(), Nam007(), Fun004())
GOLDEN = str(Path(ROOT, "testdata", "golden")) + os.sep


def repository_scripts():
    """Find the shell files of the repository.

    Returns:
        Their paths.
    """
    found = []
    for pattern in (
        "testdata/**/*.sh",
        "tests/**/*.sh",
        "standard/**/*.sh",
        "tools/**/*.sh",
    ):
        found += glob.glob(str(Path(ROOT, pattern)), recursive=True)
    return sorted(path for path in set(found) if not path.startswith(GOLDEN))


class TheRepositoryOwnScripts(unittest.TestCase):
    def test_there_are_scripts_to_check(self):
        scripts = repository_scripts()
        self.assertGreaterEqual(
            len(scripts), 40
        )  # a floor, so the search cannot quietly find nothing
        names = {Path(path).name for path in scripts}
        for expected in (
            "hello.sh",
            "whole-script-proof.sh",
            "run-corpus.sh",
            "log.sh",
        ):
            self.assertIn(expected, names)

    def test_no_function_name_rule_finds_anything(self):
        for path in repository_scripts():
            with open(path, "rb") as handle:
                source = SourceFile(
                    str(Path(path).relative_to(ROOT)), handle.read()
                )
            for rule in RULES:
                with self.subTest(script=source.path, rule=rule.rule_id):
                    found = [
                        (finding.line, finding.column, finding.detail)
                        for finding in rule.check(
                            source, Thresholds()
                        ).findings
                    ]
                    self.assertEqual(found, [])


class EveryCopyOfRuntimeShIsTheStandardsText(unittest.TestCase):
    """Check every copy of the runtime library.

    The runtime library is copied beside the scripts that import it
    (decision 023). LIB-004 holds each copy to the standard's text; this
    test finds them all, so a copy that is not checked, or has drifted,
    is noticed.
    """

    def copies(self):
        found = []
        for pattern in (
            "testdata/**/runtime.sh",
            "tests/**/runtime.sh",
            "standard/**/runtime.sh",
            "tools/**/runtime.sh",
        ):
            found += glob.glob(str(Path(ROOT, pattern)), recursive=True)
        return sorted(
            path for path in set(found) if not path.startswith(GOLDEN)
        )

    def test_each_copy_passes_every_rule_including_lib_004(self):
        copies = self.copies()
        self.assertGreaterEqual(
            len(copies), 3
        )  # the reference, the comfort corpus and the portability harness
        orchestrator = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        )
        for path in copies:
            with open(path, "rb") as handle:
                source = SourceFile("runtime.sh", handle.read())
            with self.subTest(copy=str(Path(path).relative_to(ROOT))):
                verdict = orchestrator.check([source])
                self.assertEqual(
                    [
                        (finding.rule, finding.line)
                        for finding in verdict.files[0].findings
                    ],
                    [],
                )

    def test_all_the_copies_hold_the_same_code(self):
        for path in self.copies():
            with (
                open(path, encoding="utf-8") as handle,
                self.subTest(copy=str(Path(path).relative_to(ROOT))),
            ):
                self.assertEqual(
                    code_of(handle.read()), canonical_lines("runtime")
                )


class ThePortabilityHarnessIsWrittenToTheStandard(unittest.TestCase):
    """Hold the portability harness to every rule.

    The harness is a Bash script of this repository, so it is held to
    every rule (it was converted on 12 November 2026).
    """

    def test_no_rule_finds_anything(self):
        path = str(Path(ROOT, "tests", "portability", "run-corpus.sh"))
        with open(path, "rb") as handle:
            source = SourceFile("run-corpus.sh", handle.read())
        verdict = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        ).check([source])
        found = [
            (finding.rule, finding.line, finding.detail)
            for finding in verdict.files[0].findings
        ]
        self.assertEqual(found, [])
        self.assertEqual(verdict.result, "pass")

    def test_it_is_a_large_script_so_it_carries_the_whole_template(self):
        path = str(Path(ROOT, "tests", "portability", "run-corpus.sh"))
        with open(path, "rb") as handle:
            source = SourceFile("run-corpus.sh", handle.read())
        verdict = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        ).check([source])
        self.assertEqual(verdict.files[0].tier, "large")
