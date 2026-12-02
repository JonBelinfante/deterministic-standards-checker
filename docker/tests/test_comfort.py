# python-kind: test
"""The comfort corpus (P8-1, P8-4; test strategy section 6).

See PRD AC13 and AC21. The standard's own examples pass every rule, the
verdict on them is recorded as the expected output (expected.json) and
compared on every run, and the example of what bad looks like fails each
rule its comments name.
"""
import io
import json
from pathlib import Path
import re
import unittest

from dockerfilecheck import cli, sources
from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.deadline import Deadline
from dockerfilecheck.orchestrator import Orchestrator
from dockerfilecheck.rules.registry import RULES

ROOT = Path(__file__).resolve().parent.parent
COMFORT = ROOT / "testdata" / "comfort"
FILES = [
    "bash-runner.Dockerfile",
    "large.Dockerfile",
    "medium.Dockerfile",
    "small.Dockerfile",
]
STANDARD = (ROOT / "docs" / "dockerfile-standard.md").read_text(
    encoding="utf-8"
)


def examples():
    """The standard's blocks: 1.1 to 1.4 (good) and 1.5 (bad).

    The Dockerfile blocks of the standard: sections 1.1 to 1.4 (good)
    and 1.5 (bad).
    """
    section = STANDARD.split("## 1. What good looks like")[1].split(
        "## 2. Structure"
    )[0]
    good, bad = section.split("### 1.5")
    return re.findall(r"```dockerfile\n(.*?)```", good, re.S), re.findall(
        r"```dockerfile\n(.*?)```", bad, re.S
    )[0]


def _run_cli():
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(
        ["check", "--root", str(COMFORT), "--format", "json", *FILES],
        out=out,
        err=err,
    )
    return code, out.getvalue(), err.getvalue()


class TheComfortCorpus(unittest.TestCase):
    def test_every_file_passes_every_rule(self):
        declared = sources.load(COMFORT, FILES)
        results = Orchestrator(
            Catalogue.load(),
            [rule() for rule in RULES],
            lambda: Deadline(lambda: 0),
        ).check(declared)
        self.assertEqual(len(results), len(FILES))
        for result in results:
            with self.subTest(file=result.path):
                self.assertEqual(result.reports, [])
                self.assertEqual(result.target, "linux")

    def test_the_cli_exits_zero_on_the_corpus(self):
        code, out, err = _run_cli()
        self.assertEqual(code, 0, out + err)
        self.assertEqual(json.loads(out)["result"], "conforms")

    def test_the_verdict_is_the_recorded_snapshot(self):
        code, out, _ = _run_cli()
        self.assertEqual(code, 0)
        self.assertEqual(
            out, (COMFORT / "expected.json").read_text(encoding="utf-8")
        )

    def test_the_corpus_applies_most_of_the_rules(self):
        data = json.loads(_run_cli()[1])
        applied = {
            rule for file in data["files"] for rule in file["rulesApplied"]
        }
        self.assertGreaterEqual(len(applied), 35)

    def test_the_files_are_the_examples_of_the_standard(self):
        good, _ = examples()
        self.assertEqual(len(good), 4)
        for name, block in zip(
            ["small", "medium", "large", "bash-runner"], good
        ):
            with self.subTest(file=name):
                self.assertEqual(
                    (COMFORT / f"{name}.Dockerfile").read_text(
                        encoding="utf-8"
                    ),
                    block,
                )


class TheBadExample(unittest.TestCase):
    def test_it_fails_every_rule_its_comments_name(self):
        _, bad = examples()
        comments = " ".join(
            line for line in bad.split("\n") if line.startswith("#")
        )
        named = set(re.findall(r"\b([A-Z]+-\d{3})\b", comments))
        self.assertGreaterEqual(len(named), 14)
        raw = bad.encode()
        tree, error = sources.parsed(raw)
        source = sources.SourceFile("bad.Dockerfile", raw, tree, error)
        [result] = Orchestrator(
            Catalogue.load(),
            [rule() for rule in RULES],
            lambda: Deadline(lambda: 0),
        ).check([source])
        fired = {report.rule.replace("DKF-", "") for report in result.reports}
        self.assertEqual(sorted(named - fired), [])
