"""Every shell file in this repository, apart from the golden samples, is clean under the function-name rules
(NAM-006, NAM-007 and FUN-004, decision 018), and the portability harness meets the whole standard.

The golden samples are left out because their failing cases are meant to fail. The other files are the reference scripts,
the reformatted copies of them, the canonical blocks, the portability harness and the parser test inputs.
"""
import glob
import os
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.nam import Nam006, Nam007
from bashcheck.rules.fun import Fun004
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile
from tests.helpers import ROOT

RULES = (Nam006(), Nam007(), Fun004())
GOLDEN = os.path.join(ROOT, "testdata", "golden") + os.sep


def repository_scripts():
    found = []
    for pattern in ("testdata/**/*.sh", "tests/**/*.sh", "standard/**/*.sh", "tools/**/*.sh"):
        found += glob.glob(os.path.join(ROOT, pattern), recursive=True)
    return sorted(path for path in set(found) if not path.startswith(GOLDEN))


class TheRepositoryOwnScripts(unittest.TestCase):
    def test_there_are_scripts_to_check(self):
        scripts = repository_scripts()
        self.assertGreaterEqual(len(scripts), 40)  # a floor, so the search cannot quietly find nothing
        names = {os.path.basename(path) for path in scripts}
        for expected in ("hello.sh", "whole-script-proof.sh", "run-corpus.sh", "log.sh"):
            self.assertIn(expected, names)

    def test_no_function_name_rule_finds_anything(self):
        for path in repository_scripts():
            with open(path, "rb") as f:
                source = SourceFile(os.path.relpath(path, ROOT), f.read())
            for rule in RULES:
                with self.subTest(script=source.path, rule=rule.id):
                    found = [(x.line, x.column, x.detail) for x in rule.check(source, Thresholds()).findings]
                    self.assertEqual(found, [])


class EveryCopyOfRuntimeShIsTheStandardsText(unittest.TestCase):
    """The runtime library is copied beside the scripts that import it (decision 023). LIB-004 holds each copy to the
    standard's text; this test finds them all, so a copy that is not checked, or has drifted, is noticed."""

    def copies(self):
        found = []
        for pattern in ("testdata/**/runtime.sh", "tests/**/runtime.sh", "standard/**/runtime.sh", "tools/**/runtime.sh"):
            found += glob.glob(os.path.join(ROOT, pattern), recursive=True)
        return sorted(path for path in set(found) if not path.startswith(GOLDEN))

    def test_each_copy_passes_every_rule_including_lib_004(self):
        copies = self.copies()
        self.assertGreaterEqual(len(copies), 3)  # the reference, the comfort corpus and the portability harness
        orchestrator = Orchestrator(Catalogue.load(), all_rules(), Thresholds())
        for path in copies:
            with open(path, "rb") as f:
                source = SourceFile("runtime.sh", f.read())
            with self.subTest(copy=os.path.relpath(path, ROOT)):
                verdict = orchestrator.check([source])
                self.assertEqual([(x.rule, x.line) for x in verdict.files[0].findings], [])

    def test_all_the_copies_hold_the_same_code(self):
        from bashcheck.blocks import canonical_lines
        from tools.use_runtime import code_of
        for path in self.copies():
            with open(path, encoding="utf-8") as f:
                with self.subTest(copy=os.path.relpath(path, ROOT)):
                    self.assertEqual(code_of(f.read()), canonical_lines("runtime"))


class ThePortabilityHarnessIsWrittenToTheStandard(unittest.TestCase):
    """The harness is a Bash script of this repository, so it is held to every rule (it was converted on 12 November 2026)."""

    def test_no_rule_finds_anything(self):
        path = os.path.join(ROOT, "tests", "portability", "run-corpus.sh")
        with open(path, "rb") as f:
            source = SourceFile("run-corpus.sh", f.read())
        verdict = Orchestrator(Catalogue.load(), all_rules(), Thresholds()).check([source])
        found = [(x.rule, x.line, x.detail) for x in verdict.files[0].findings]
        self.assertEqual(found, [])
        self.assertEqual(verdict.result, "pass")

    def test_it_is_a_large_script_so_it_carries_the_whole_template(self):
        path = os.path.join(ROOT, "tests", "portability", "run-corpus.sh")
        with open(path, "rb") as f:
            source = SourceFile("run-corpus.sh", f.read())
        verdict = Orchestrator(Catalogue.load(), all_rules(), Thresholds()).check([source])
        self.assertEqual(verdict.files[0].tier, "large")


class TheToolScriptsAreWrittenToTheStandard(unittest.TestCase):
    """The Bash scripts in tools/ belong to this repository, so each is held to every rule (decision 019)."""

    def test_no_rule_finds_anything(self):
        for name in ("release.sh", "plugin-installer.sh"):
            with open(os.path.join(ROOT, "tools", name), "rb") as f:
                source = SourceFile(name, f.read())
            verdict = Orchestrator(Catalogue.load(), all_rules(), Thresholds()).check([source])
            with self.subTest(script=name):
                self.assertEqual([(x.rule, x.line, x.detail) for x in verdict.files[0].findings], [])
                self.assertEqual(verdict.result, "pass")


if __name__ == "__main__":
    unittest.main()
