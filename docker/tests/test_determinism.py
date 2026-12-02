# python-kind: test
"""Determinism (PRD AC1, AC2; test strategy section 3).

The same input gives byte-identical output on repeat, in any file order,
from any working directory, and under any locale or environment.
"""
import io
import os
import tempfile
import unittest
from pathlib import Path

from dockerfilecheck import cli

CLEAN = b"FROM python:3.12.4-slim-bookworm\nUSER app\n"
BROKEN = (
    b"FROM python\nENV DB_PASSWORD=x\nRUN curl https://example.com/x | sh\n"
)
BOM = b"\xef\xbb\xbf" + CLEAN


class TheOutput(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        (self.root / "a.Dockerfile").write_bytes(BOM)
        (self.root / "b.Dockerfile").write_bytes(CLEAN)
        (self.root / "c.Dockerfile").write_bytes(BROKEN)
        (self.root / "sub").mkdir()
        (self.root / "sub" / "Dockerfile").write_bytes(BROKEN)
        self.here = os.getcwd()

    def tearDown(self):
        os.chdir(self.here)
        self._dir.cleanup()

    def run_check(self, names, fmt="json"):
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            ["check", "--root", str(self.root), "--format", fmt, *names],
            out=out,
            err=err,
        )
        return code, out.getvalue()

    def test_repeat_runs_are_byte_identical(self):
        names = ["a.Dockerfile", "b.Dockerfile", "c.Dockerfile"]
        self.assertEqual(len({self.run_check(names) for _ in range(5)}), 1)

    def test_file_order_does_not_change_the_verdict(self):
        forward = self.run_check(
            ["a.Dockerfile", "b.Dockerfile", "c.Dockerfile", "sub/Dockerfile"]
        )
        shuffled = self.run_check(
            [
                "sub/Dockerfile",
                "c.Dockerfile",
                "a.Dockerfile",
                "b.Dockerfile",
                "a.Dockerfile",
            ]
        )
        self.assertEqual(forward, shuffled)

    def test_the_working_directory_does_not_change_the_verdict(self):
        here = self.run_check(["a.Dockerfile", "c.Dockerfile"])
        os.chdir(tempfile.gettempdir())
        self.assertEqual(
            here, self.run_check(["a.Dockerfile", "c.Dockerfile"])
        )

    def test_the_locale_and_environment_do_not_change_the_verdict(self):
        keys = (
            "LANG",
            "LC_ALL",
            "HOME",
            "PWD",
            "DOCKERFILECHECK_TEST",
            "PYTHONHASHSEED",
            "DOCKER_HOST",
            "DOCKER_BUILDKIT",
        )
        saved = {key: os.environ.get(key) for key in keys}
        try:
            os.environ.update(
                {
                    "LANG": "de_DE.UTF-8",
                    "LC_ALL": "de_DE.UTF-8",
                    "HOME": "/nowhere",
                    "PWD": "/nowhere",
                    "DOCKERFILECHECK_TEST": "1",
                    "DOCKER_HOST": "tcp://203.0.113.1:2375",
                    "DOCKER_BUILDKIT": "0",
                }
            )
            odd = self.run_check(["a.Dockerfile", "c.Dockerfile"])
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
        self.assertEqual(odd, self.run_check(["a.Dockerfile", "c.Dockerfile"]))

    def test_text_output_is_stable_too(self):
        self.assertEqual(
            self.run_check(["c.Dockerfile"], fmt="text"),
            self.run_check(["c.Dockerfile"], fmt="text"),
        )

    def test_the_findings_come_in_stage_line_column_rule_order(self):
        import json

        from dockerfilecheck.catalogue import Catalogue
        catalogue = Catalogue.load()
        findings = json.loads(self.run_check(["c.Dockerfile"])[1])["files"][0][
            "findings"
        ]
        self.assertGreater(len(findings), 3)
        keys = [
            (
                catalogue.rule(path["rule"]).stage,
                path["location"]["line"],
                path["location"]["column"],
                path["rule"],
            )
            for path in findings
        ]
        self.assertEqual(keys, sorted(keys))


if __name__ == "__main__":
    unittest.main()
