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
