# python-kind: test
"""The comfort corpus (P9-1, P9-4; test strategy section 6; PRD AC13): the standard's own examples pass every rule, and
the verdict on them is recorded as the expected output (expected.json) and compared on every run."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

from composecheck import cli
from composecheck import sources, values
from composecheck.catalogue import Catalogue
from composecheck.deadline import Deadline
from composecheck.orchestrator import Orchestrator
from composecheck.rules.registry import RULES

CORPUS = Path(__file__).resolve().parent.parent / "testdata" / "comfort"
FILES = [
    "small.yaml",
    "medium.yaml",
    "large.yaml",
    "compose.override.yaml",
    "compose.prod.yaml"
]


def run_cli():
    import io

    out, err = io.StringIO(), io.StringIO()
    code = cli.main(
        [
            "check",
            "--root",
            str(CORPUS),
            "--env-file",
            ".env.example",
            "--format",
            "json",
            *FILES
        ],
                    out=out, err=err)
    return code, out.getvalue(), err.getvalue()


class TheComfortCorpus(unittest.TestCase):
    def test_every_file_passes_every_rule(self):
        env = values.parse((CORPUS / ".env.example").read_bytes())
        declared = sources.load(CORPUS, FILES, env=env)
        rules = [cls() for cls in RULES]
        results = Orchestrator(
            Catalogue.load(), rules, lambda: Deadline(lambda: 0)
        ).check(declared)
        self.assertEqual(len(results), len(FILES))
        for result in results:
            with self.subTest(file=result.path):
                self.assertEqual(result.reports, [])

    def test_the_cli_exits_zero_on_the_corpus(self):
        code, out, err = run_cli()
        self.assertEqual(code, 0, out + err)
        self.assertEqual(json.loads(out)["result"], "conforms")

    def test_the_verdict_is_the_recorded_snapshot(self):
        code, out, _ = run_cli()
        self.assertEqual(code, 0)
        self.assertEqual(
            out, (CORPUS / "expected.json").read_text(encoding="utf-8")
        )
