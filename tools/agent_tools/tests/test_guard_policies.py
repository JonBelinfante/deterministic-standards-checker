# python-kind: test
"""Tests of the guard's policies for the later agents."""

from __future__ import annotations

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
