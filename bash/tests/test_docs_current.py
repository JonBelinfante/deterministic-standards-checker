# python-kind: test
"""Test the counts, versions and links that the documents state.

The documents state the counts and versions the checker really has, and
their links work (decision 024).

A document that says "168 rules" when there are 169 is wrong the day the
rule is added. This test reads the real numbers (the rule data, the
clause lists) and checks the sentences in the current documents that
state them, so a commit that changes a count without changing its
documents fails. It is a guard on the documents, not a rule of the
product. What it deliberately leaves alone:

- the history: decisions, the CHANGELOG, the release records, and
  sentences that describe an earlier state (listed in HISTORY below,
  each by the words that make it history);
- a section whose heading says it is *planned*, because it describes
  something not built yet;
- the number of tests, which changes in nearly every commit.
"""
from __future__ import annotations
import glob
import json
from pathlib import Path
import re
import unittest

from tests.helpers import lexical_absolute, ROOT

REPOSITORY = str(Path(ROOT).parent)

# The current documents. Decisions, the CHANGELOG and docs/releases are
# history and are not read for counts.
DOCUMENTS = [
    "README.md",
    "CLAUDE.md",
    "bash/README.md",
    "bash/docs/bash-standard.md",
    "bash/docs/releasing.md",
    "bash/docs/design/bash-checker-solution-design.md",
    "bash/docs/design/bash-checker-test-strategy.md",
    "bash/plugin/skills/bash-standard/SKILL.md",
    "bash/plugin/skills/bash-check/SKILL.md",
]
# Not listed on purpose: bash/docs/design/clause-coverage.md. It is
# generated from the clause lists (tools/clause_report.py) and git
# ignores it, so it exists on a developer's machine and not in a clean
# clone or in CI.

# A sentence that states an earlier count on purpose. Each entry is part
# of the sentence; a line that contains one is not checked. If the
# sentence is reworded the entry stops matching and the test names the
# line to look at.
HISTORY = (
    # test strategy: what stayed unchanged when names were added
    "The 1,179 clauses of the other rules",
    "163 rules in all",  # standard: version 3
    "with 163 rules (decision 018)",
    "165 rules (decision 021)",  # standard: version 5
    "Version 5, amended 14 November 2026",  # standard: version history
    "Version 4 (13 November 2026)",
    "Version 3 (12 November 2026)",
    "1,205 clauses",  # standard: version 4
    "1,236 clauses",  # standard: version 5
    "168 rules, 1,278 clauses.",  # standard: the version 6 history entry
    # standard: version 6 history bullet
    "The version has 168 rules (decision 023).",
    # standard: version 6 history paragraph, reworded in the writing
    # pass
    "The version had 168 rules and 1,278 clauses.",
    "1,278 clauses)",  # standard: version 6 history entry
    # standard: the version 7 and 8 history entries and the version 7
    # decision
    "169 rules, 1,293 clauses. Breaking",
    "(decision 024). The version has 169 rules.",
    "The version had 170 rules and 1,304 clauses.",
    "The version has 170 rules (decision 025).",  # standard: version 8
    "The version has 177 rules (decision 030).",  # standard: version 9
    "the 1,672 sample scripts",
    "(14 November 2026, Bash standard version 6, with the release "
    "pack",  # CLAUDE.md: what release 0.5.0 was
    # standard: the version 6 bullet of section 5
    "168 rules (LIB-003 to LIB-005 are new;",
)

COUNTS = (
    (
        "rules",
        re.compile(
            r"""
                \b(\d{3})\   # a count of three digits
                (?:rules?|rule\ classes|rule\ texts)\b
                (?!\ for\ every\ tier)
            """,
            re.VERBOSE,
        ),
    ),
    ("rules", re.compile(r"rules checked (\d{3}) of (\d{3})")),
    ("rules", re.compile(r'"rulesInStandard": (\d{3})')),
    ("rules", re.compile(r'"rulesChecked": (\d{3})')),
    ("clauses", re.compile(r"\b(\d,\d{3}) clauses\b")),
    ("families", re.compile(r"\b(\d{2}) families\b")),
    ("standard", re.compile(r"Bash standard,? version (\d+)\b")),
    ("standard", re.compile(r'"standardVersion":\s*(\d+)')),
    (
        "standard",
        re.compile(
            r"""
                Built\.\ Version\ \d+\.\d+\.\d+,\   # the checker's version
                standard\ version\ (\d+)
            """,
            re.VERBOSE,
        ),
    ),  # the status row of the README
)


def facts() -> dict[str, int]:
    """Read the real counts and versions.

    Returns:
        The numbers, by name.
    """
    with open(
        str(Path(ROOT, "bashcheck", "data", "rules.json")), encoding="utf-8"
    ) as handle:
        data = json.load(handle)
    clauses = 0
    for path in glob.glob(
        str(Path(ROOT, "testdata", "golden", "*", "clauses.txt"))
    ):
        with open(path, encoding="utf-8") as handle:
            clauses += sum(1 for line in handle if line.strip())
    return {
        "rules": len(data["rules"]),
        "families": len({rule["family"] for rule in data["rules"]}),
        "clauses": clauses,
        "standard": data["standard"]["version"],
    }


def lines_to_check(text: str) -> list[tuple[int, str]]:
    """Give the lines outside any section that is only planned.

    (line number, line) for each line outside a section whose heading
    says `planned` (the section runs to the next heading of the same or
    a higher level). Line numbers are those of the whole document.

    Args:
        text: The document.

    Returns:
        Pairs of line number, counted in the whole document, and line.
    """
    kept, skipping = [], None
    for number, line in enumerate(text.split("\n"), 1):
        heading = re.match(r"^(#{1,6}) ", line)
        if heading:
            level = len(heading.group(1))
            if skipping is not None and level <= skipping:
                skipping = None
            if skipping is None and re.search(r"\bplanned\b", line, re.I):
                skipping = level
        if skipping is None:
            kept.append((number, line))
    return kept


def counts_in(text):
    """Walk the counts that a text states.

    Args:
        text: The text.

    Yields:
        The fact, the statement that gives it and the number stated.
    """
    for fact, pattern in COUNTS:
        for match in pattern.finditer(text):
            for group in match.groups():
                yield fact, match.group(0), int(group.replace(",", ""))


def mismatches(
    name: str, text: str, real: dict[str, int], history=HISTORY
) -> list[tuple[str, int, str, int, int]]:
    """List the counts in a text that are not the real ones.

    (file, line number, statement, found, expected) for each count in
    the text that is not the real one.

    Args:
        name: The document name.
        text: Its text.
        real: The real numbers.
        history: Words that make a line history.

    Returns:
        The wrong counts.
    """
    found = []
    for number, line in lines_to_check(text):
        if any(marker in line for marker in history):
            continue
        found.extend(
            (name, number, statement, value, real[fact])
            for fact, statement, value in counts_in(line)
            if value != real[fact]
        )
    return found


def links_that_do_not_resolve(base: str, text: str) -> list[str]:
    """Find the links of a document that lead nowhere.

    Args:
        base: The folder of the document.
        text: Its text.

    Returns:
        The broken links.
    """
    broken = []
    for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
        if link.startswith(("http://", "https://", "mailto:")):
            continue
        if not Path(lexical_absolute(str(Path(base, link)))).exists():
            broken.append(link)
    return broken


REAL = {"rules": 168, "families": 29, "clauses": 1278, "standard": 7}


class TheGuardItself(unittest.TestCase):
    """Show that the guard catches a wrong count.

    The guard is shown to catch a wrong count and to leave history and
    planned sections alone.
    """

    def test_a_wrong_count_is_reported_with_its_place(self):
        text = (
            "line one\nThe standard has 150 rules in 28 families, "
            "1,111 clauses, Bash standard version 5.\n"
        )
        found = mismatches("a.md", text, REAL)
        self.assertEqual(
            [(item[1], item[2], item[3], item[4]) for item in found],
            [
                (2, "150 rules", 150, 168),
                (2, "1,111 clauses", 1111, 1278),
                (2, "28 families", 28, 29),
                (2, "Bash standard version 5", 5, 7),
            ],
        )

    def test_the_right_counts_pass(self):
        text = (
            "168 rules in 29 families, 1,278 clauses, rules checked "
            "168 of 168, Bash standard, version 7."
        )
        self.assertEqual(mismatches("a.md", text, REAL), [])

    def test_the_status_row_of_the_readme_is_read(self):
        row = (
            "| Bash | Built. Version 0.7.0, standard version 6, 169 "
            "rules; released on GitHub |"
        )
        self.assertEqual(
            [
                (item[2], item[3], item[4])
                for item in mismatches("README.md", row, REAL)
            ],
            [
                ("169 rules", 169, 168),
                ("Built. Version 0.7.0, standard version 6", 6, 7),
            ],
        )

    def test_json_in_a_document_is_read(self):
        self.assertEqual(
            len(
                mismatches(
                    "a.md",
                    '  "rulesInStandard": 167,\n  "rulesChecked": 168,\n',
                    REAL,
                )
            ),
            1,
        )

    def test_other_numbers_are_not_counts(self):
        self.assertEqual(
            mismatches(
                "a.md",
                "156 rules for every tier; 12 tier-limited; 1,361 "
                "tests; 5 rules",
                REAL,
            ),
            [],
        )

    def test_a_history_sentence_is_left_alone_and_a_reworded_one_is_not(self):
        history = ("with 163 rules (decision 018)",)
        self.assertEqual(
            mismatches(
                "a.md",
                "It became version 3, with 163 rules (decision 018).",
                REAL,
                history,
            ),
            [],
        )
        self.assertEqual(
            len(
                mismatches(
                    "a.md",
                    "It became version 3, with 163 rules.",
                    REAL,
                    history,
                )
            ),
            1,
        )

    def test_a_planned_section_is_skipped_to_the_next_peer_heading(self):
        """Check a planned section is skipped to the next peer heading.

        Check that a planned section is skipped to the next heading of
        the same level.
        """
        text = (
            "## Now\n168 rules.\n### 3.13 The log (planned)\nIt will make 169 "
            "rules.\n#### Detail\nMore: 169 rules.\n"
            "### 3.14 Next\n167 rules.\n"
        )
        self.assertEqual(
            [item[1] for item in mismatches("a.md", text, REAL)], [8]
        )

    def test_a_link_to_a_missing_file_is_reported(self):
        self.assertEqual(
            links_that_do_not_resolve(
                REPOSITORY,
                "[a](README.md) [b](no/such.md#x) [c](https://x.y/z)",
            ),
            ["no/such.md"],
        )


class TheDocumentsMatchTheData(unittest.TestCase):
    def test_every_current_statement_of_a_count_or_version_is_right(self):
        real = facts()
        found = []
        for name in DOCUMENTS:
            with open(str(Path(REPOSITORY, name)), encoding="utf-8") as handle:
                found += mismatches(name, handle.read(), real)
        self.assertEqual(
            found,
            [],
            "a document states a count the checker does not have (file, line, "
            "text, found, real); "
            "fix the document, or if the sentence is history add it to "
            "HISTORY with a reason",
        )

    def test_the_documents_are_not_silent_about_the_counts(self):
        """Require each main document to state the key counts.

        The guard would pass if the sentences vanished, so each main
        document must still state the key counts.
        """
        real = facts()
        for name, fact in (
            ("README.md", "rules"),
            ("README.md", "clauses"),
            ("CLAUDE.md", "rules"),
            ("CLAUDE.md", "clauses"),
            ("bash/docs/bash-standard.md", "rules"),
            ("bash/docs/bash-standard.md", "clauses"),
            ("bash/docs/design/bash-checker-solution-design.md", "rules"),
        ):
            with open(str(Path(REPOSITORY, name)), encoding="utf-8") as handle:
                text = "\n".join(
                    line for _, line in lines_to_check(handle.read())
                )
            states = any(
                value == real[fact]
                for kind, _, value in counts_in(text)
                if kind == fact
            )
            with self.subTest(file=name, fact=fact):
                self.assertTrue(
                    states,
                    f"{name} no longer states the {fact} count {real[fact]}",
                )

    def test_every_link_in_the_documents_resolves(self):
        broken = []
        for path in sorted(
            glob.glob(str(Path(REPOSITORY, "**", "*.md")), recursive=True)
        ):
            relative = str(Path(path).relative_to(REPOSITORY))
            if (
                relative.startswith(("bash/dist", "dist", ".git"))
                or "/dist/" in relative
                or "node_modules" in relative
                or "/testdata/" in relative
                or "/corpus/" in relative
                or relative.startswith("markdown/")
            ):
                continue
            with open(path, encoding="utf-8") as handle:
                broken += [
                    (relative, link)
                    for link in links_that_do_not_resolve(
                        str(Path(path).parent), handle.read()
                    )
                ]
        self.assertEqual(broken, [])
