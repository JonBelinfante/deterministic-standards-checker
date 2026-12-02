# python-kind: test
"""The Docker cross-check as recorded (P10-3; test strategy section 7).

The suite never runs Docker: `tools/docker_cross_check.py` ran
`docker buildx build --check` by hand over every file of the corpus and
the comfort files, and wrote `corpus/docker-check.json`. This test reads
that record and requires that the agreement between Docker's build
checks and this checker's rules stays exactly what was reviewed
(docs/design/dockerfile-checker-docker-cross-check.md), so a rule change
that moves it is noticed.
"""
from itertools import chain
import json
from pathlib import Path
import re
import unittest

from tools import docker_cross_check

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads(
    (ROOT / "corpus" / "docker-check.json").read_text(encoding="utf-8")
)
EXPECTED = json.loads(
    (ROOT / "corpus" / "expected.json").read_text(encoding="utf-8")
)

# Differences between Docker's check and the rule that names the same
# defect, each settled (see the document).
SETTLED = {
    # STRUCT-004 asks for upper case; Docker asks only that the case is
    # the same throughout.
    "ConsistentInstructionCasing": {
        "only_ours": [
            "failures/F-PARSE-01-instructions-in-lower-case.Dockerfile"
        ]
    },
    # SEC-001 exempts names that end in a location or checksum word
    # (decision D6) and judges an ARG before the first FROM.
    "SecretsUsedInArgOrEnv": {
        "only_docker": [
            "56-shell-pipefail.Dockerfile",
            "near-miss/N-11-checksum-and-location-arg-names.Dockerfile",
        ],
        "only_ours": ["failures/F-SEC-02-secret-as-an-arg-default.Dockerfile",
                      "failures/F-SEC-06-private-module-token-passed-as-an-arg-"
                      "an.Dockerfile"],
    },
    # Docker names the defect InvalidDefaultArgInFrom;
    # UndefinedArgInFrom is for a variable that is not declared at all.
    "UndefinedArgInFrom": {
        "only_ours": [
            "failures/F-BASE-05-arg-that-feeds-from-has-no-default.Dockerfile"
        ]
    },
    # ENV-002 also reads the shell variables of a RUN; Docker's
    # UndefinedVar reads only Dockerfile expansions.
    "UndefinedVar": {
        "only_ours": [
            "failures/F-ENV-02-arg-used-in-a-stage-that-does-not-declar.Docker"
            "file"
        ]
    },
}
# Files Docker cannot finish checking, each for a reason that is not a
# defect this checker should report: a placeholder digest or a tag that
# does not exist in the registry (authored corpus), a stage name used as
# an image (the failure being tested), a duplicate stage name (the
# failure being tested), or an unparseable file.
UNREACHABLE = 13


class TheRecordedCrossCheck(unittest.TestCase):
    def test_every_file_of_the_corpus_and_the_comfort_files_was_checked(self):
        names = {
            path.relative_to(ROOT).as_posix()
            for path in list((ROOT / "corpus").rglob("*.Dockerfile")) + list(
                (ROOT / "testdata" / "comfort").glob("*.Dockerfile")
            )
        }
        self.assertEqual(set(DATA["files"]), names)
        self.assertEqual(len(names), 136)

    def test_the_tool_that_ran_it_is_recorded(self):
        self.assertIn("buildx", DATA["tool"])

    def test_the_agreement_is_exactly_what_was_reviewed(self):
        report = docker_cross_check.compare(DATA, EXPECTED)
        for docker_rule, found in report.items():
            with self.subTest(docker_rule=docker_rule):
                settled = SETTLED.get(docker_rule, {})
                self.assertEqual(
                    found["only_docker"], settled.get("only_docker", [])
                )
                self.assertEqual(
                    found["only_ours"], settled.get("only_ours", [])
                )

    def test_every_docker_check_that_fired_has_a_counterpart_rule(self):
        fired = set(
            chain.from_iterable(
                result["warnings"] for result in DATA["files"].values()
            )
        )
        self.assertEqual(
            sorted(fired - set(docker_cross_check.SAME_DEFECT)), []
        )

    def test_the_files_docker_could_not_finish_are_the_reviewed_number(self):
        self.assertEqual(
            sum(1 for result in DATA["files"].values() if result["error"]),
            UNREACHABLE,
        )

    def test_every_check_the_standard_names_is_a_real_docker_check(self):
        standard = (ROOT / "docs" / "dockerfile-standard.md").read_text(
            encoding="utf-8"
        )
        named = set(
            re.findall(r"Docker build checks?: ([A-Za-z, `]+)\.\)", standard)
        )
        names = {name.strip("` ") for name in ",".join(named).split(",")}
        self.assertEqual(
            sorted(names - set(docker_cross_check.SAME_DEFECT)), []
        )
        self.assertGreaterEqual(len(names), 8)
