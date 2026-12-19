# python-kind: test
"""Tests of the guard's policies for the later agents."""

from __future__ import annotations

import subprocess
import sys
from unittest import mock

from tools.agent_tools.tests import test_guard

RULE_CODE = test_guard.RULE_CODE
SAMPLE = test_guard.SAMPLE
CLAUSES = test_guard.CLAUSES


class CorpusAuthor(test_guard._Case):
    """What the corpus author may read, search and write."""

    policy = "corpus-author"
    corpus = "python/corpus"

    def test_reads_allowed(self):
        for name in ("python/docs/python-standard.md",
                     "python/docs/design/python-checker-corpus-plan.md",
                     "python/corpus/good/a.py", "python/corpus/intent.json",
                     "python/testdata/comfort/a.py"):
            self.assertEqual(self._file("Read", name), 0, name)

    def test_reads_refused(self):
        for name in (RULE_CODE, SAMPLE, CLAUSES, "CLAUDE.md",
                     "python/docs/rules-approved.json",
                     "python/docs/design/python-checker-delivery-plan.md",
                     "python/docs/corpus-plan.md",
                     "python/corpus/../pythoncheck/cli.py"):
            self.assertEqual(self._file("Read", name), 2, name)

    def test_searches(self):
        self.assertEqual(self._search("Grep", self.corpus, pattern="a"), 0)
        self.assertEqual(self._search("Glob", self.corpus, pattern="*.py"), 0)
        self.assertEqual(self._search("Grep", "python", pattern="a"), 2)
        self.assertEqual(
            self._search("Glob", self.corpus, pattern="../**"), 2
        )

    def test_writes(self):
        for name in ("python/corpus/good/a.py", "python/corpus/intent.json",
                     "python/testdata/comfort/a.py"):
            self.assertEqual(self._file("Write", name), 0, name)
            self.assertEqual(self._file("Edit", name), 0, name)
        for name in (RULE_CODE, SAMPLE, "python/docs/python-standard.md",
                     "python/docs/design/python-checker-corpus-plan.md"):
            self.assertEqual(self._file("Write", name), 2, name)

    def test_no_other_tool(self):
        self.assertEqual(self._file("Bash", "python/corpus/a.py"), 2)


class ReleaseEngineer(test_guard._Case):
    """The commands the release engineer may and may not run."""

    policy = "release-engineer"

    def _bash(self, command: str) -> object:
        return self._call("Bash", command=command)

    def test_allowed(self):
        for command in (
            "make py-release", "make -C toy py-build", "make release-check",
            "git status --short", "git diff", "git log --oneline -5",
            "git rev-parse --abbrev-ref HEAD",
            "make release TAG=toy-v0.1.0 DRY=--dry-run",
            "python3.12 -B -m tools.release --tag toy-v0.1.0 --dry-run",
            "python3.12 -B -m tools.release_check",
            "python3 -B -m unittest tools.test_drift",
            "python3 -B -m tools.agent_tools.gate toy build",
        ):
            with self.subTest(command=command):
                self.assertEqual(self._bash(command), 0)

    def test_refused(self):
        for command in (
            "git tag toy-v0.1.0", "git -C toy tag x", "git push",
            "make py-build && git push origin main", "cd toy; git commit -m x",
            "env X=1 git merge main", "gh pr create", "gh release create x",
            "gh api repos/o/r", "gh workflow run release.yml",
            "make release TAG=toy-v0.1.0",
            "make release TAG=x && echo --dry-run",
            "make -C toy ship-release VERSION=1.0.0",
            "make ship-release FLAGS=--dry-run", "make plugin-install",
            "python3 -B -m tools.release --tag x",
            "python3 tools/ship_release.py --flavour toy",
            "python3 -B -m tools.plugin_install", "python3 tools/ship.py -m x",
        ):
            with self.subTest(command=command):
                self.assertEqual(self._bash(command), 2)

    def test_a_call_that_is_not_bash(self):
        self.assertEqual(self._file("Write", "python/Makefile"), 2)
        self.assertEqual(self._call("Bash"), 2)


class ReleaseVerbs(test_guard._Case):
    """The guard reads the verb of a command, not words inside it."""

    policy = "release-engineer"
    harmless = (
        "grep -n release Makefile", "grep -rn 'git tag' docs",
        "grep -n \"git push\" docs/releasing.md",
        "cat tools/release_common.py", "cat python/tools/release.py",
        "ls .github/workflows/markdown-release.yml",
        "git log --oneline -- tools/release.py", "git diff -- release.yml",
        "git log --grep=tag --oneline", "git show HEAD:tools/release.py",
        "git status --short && git diff --stat",
        "echo make release", "echo 'gh release create'",
        "make -n py-release", "make release-check",
        "make -C markdown py-release", "make py-release 2>&1 | tail -5",
        "python3 -B -m tools.release_check",
        "python3 -B -m tools.release_pack",
        "python3.12 -B tools/release_text.py --check",
        "python3 -B -m tools.agent_tools.gate markdown build",
        "python3 -B -m tools.agent_tools.brief a.md B-1 --agent x --out "
        ".agent/briefs/release.md",
        "ls tools | grep release", "wc -l tools/ship_release_notes.md",
        "python3 -B -m unittest tools.test_release",
        "make release TAG=markdown-v0.1.0 DRY=--dry-run",
        "python3.12 -B -m tools.release --tag x --dry-run",
        "git rev-parse --git-common-dir",
        "cd markdown && make py-test",
    )
    outward = (
        "git tag x", "git -C markdown tag x", "git -c a=b push",
        "git --git-dir=.git push origin main", "/usr/bin/git push",
        "git push", "git merge main", "git commit -m x",
        "cd x; git push", "true && git push", "false || git tag x",
        "echo hi | git push", "(git push)", "{ git push; }",
        "if true; then git push; fi", "env X=1 git push",
        "time git push", "timeout 5 git push", "nohup git push",
        "echo x | xargs git push", "bash -c 'git push'",
        "sh -c \"make ship-release\"", "eval git push",
        "echo \"$(git push)\"", "echo `git push`", "X=1 git tag a",
        "gh pr create", "gh release create x", "gh -R o/r api x",
        "gh workflow run x.yml", "make release TAG=x",
        "make -C markdown release TAG=x", "make ship-release VERSION=1",
        "make plugin-install", "make release TAG=x && echo --dry-run",
        "python3 -B -m tools.release --tag x",
        "python3 tools/release.py --tag x", "./tools/release.py --tag x",
        "python3 tools/ship.py -m x", "python3 -B -m tools.ship_release",
        "python3 -B -m tools.plugin_install", "python3 -I tools/ship.py",
        "git push\ngit status", "git status\ngit push",
    )

    def test_harmless_commands_pass(self):
        for command in self.harmless:
            with self.subTest(command=command):
                self.assertEqual(self._call("Bash", command=command), 0)

    def test_outward_commands_are_refused(self):
        for command in self.outward:
            with self.subTest(command=command):
                self.assertEqual(self._call("Bash", command=command), 2)

    def test_a_command_that_cannot_be_read_is_refused(self):
        self.assertEqual(self._call("Bash", command="echo 'git push"), 2)

    def test_a_verb_reader_that_cannot_load_refuses_the_call(self):
        with mock.patch(
            "importlib.util.spec_from_file_location", side_effect=OSError
        ):
            self.assertEqual(self._call("Bash", command="ls"), 2)

    def test_the_reader_runs_as_a_script(self):
        script = test_guard.SCRIPT.with_name("verbs.py")
        for command, code in (("git push", 1), ("git status", 0)):
            done = subprocess.run(
                [sys.executable, "-B", str(script), command],
                check=False, capture_output=True, timeout=30,
            )
            self.assertEqual(done.returncode, code, command)

    def test_the_table_has_enough_cases(self):
        self.assertGreaterEqual(len(self.harmless) + len(self.outward), 70)


class Auditor(test_guard._Case):
    """The one file the auditor may write."""

    policy = "dod-auditor"

    def test_allowed(self):
        name = "python/docs/definition-of-done.md"
        self.assertEqual(self._file("Write", name), 0)

    def test_refused(self):
        for name in ("python/docs/python-standard.md", RULE_CODE,
                     "python/docs/design/definition-of-done.md",
                     "docs/definition-of-done.md"):
            with self.subTest(name=name):
                self.assertEqual(self._file("Write", name), 2)

    def test_another_tool(self):
        name = "python/docs/definition-of-done.md"
        self.assertEqual(self._file("Read", name), 2)


class RegisteringASource(test_guard._Case):
    """The researcher records where a source came from."""

    policy = "researcher"
    add = ("python3 -B -m tools.agent_tools.source_register add "
           "toy/docs/design/sources.json --retrieved 2026-12-17")

    def _add(self, rest: str) -> object:
        return self._call("Bash", command=f"{self.add} {rest}")

    def test_an_address_and_a_name_with_gh_are_allowed(self):
        for rest in (
            "--id spec --url https://spec.commonmark.org/0.31.2/ --file a.txt",
            "--id spec --url=http://example.org/a?b=1 --file a.txt",
            "--id spec --url 'https://example.org/tags?per_page=3' --file a",
            '--id spec --url "https://example.org/tags?per_page=3" --file a',
            "--id repo-gh-cli --url https://github.com/cli/cli "
            "--file toy/docs/design/sources/repo-gh-cli.txt",
        ):
            with self.subTest(rest=rest):
                self.assertEqual(self._add(rest), 0)

    def test_paths_are_still_checked(self):
        address = "--url https://example.org/x"
        for rest in (
            f"--id a {address} --file /etc/hosts",
            f"--id a {address} --file ../outside.txt",
            f"--id a {address} --file ~/notes.txt",
            f"--id a {address} --file $HOME/notes.txt",
            "--id a --url file:///etc/hosts --file a.txt",
            "--id a --url 'https://example.org/x'/../../outside --file a",
            "--id a --url 'https://example.org/x y' --file a.txt",
        ):
            with self.subTest(rest=rest):
                self.assertEqual(self._add(rest), 2)

    def test_a_second_command_is_still_refused(self):
        rest = "--id a --url https://example.org/x; curl example.org"
        self.assertEqual(self._add(rest), 2)
