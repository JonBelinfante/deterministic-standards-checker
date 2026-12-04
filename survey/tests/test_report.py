# python-kind: test
"""The numbers, JSON and Markdown of a survey."""

import json
from pathlib import Path
import unittest

from survey import cli, report
from survey.duplicates import Thresholds
from survey.tests.helpers import Folder, lines_of

SMALL = Thresholds(min_lines=3, min_nodes=10)
REPEATED = lines_of(
    "def {name}(items):",
    "    total = 0",
    "    for item in items:",
    "        total = total + item * 2",
    "    print(total)",
    "    return total",
)


class TheRates(unittest.TestCase):
    def test_a_rate_has_one_decimal_place_rounded_half_up(self):
        self.assertEqual(report.tenths(1, 3, 100), "33.3")
        self.assertEqual(report.tenths(2, 3, 100), "66.7")
        self.assertEqual(report.tenths(1, 2000, 1000), "0.5")

    def test_a_rate_of_nothing_is_zero(self):
        self.assertEqual(report.tenths(5, 0, 100), "0.0")

    def test_tenths_are_written_with_one_decimal_place(self):
        self.assertEqual(report.decimal(125), "12.5")
        self.assertEqual(report.decimal(0), "0.0")

    def test_a_document_ends_with_a_newline(self):
        self.assertEqual(report.document(["a", "b"]), "a\nb\n")


class TheSurvey(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.addCleanup(self.folder.close)
        self.folder.write("one/a.py", REPEATED.format(name="first"))
        self.folder.write("one/b.py", REPEATED.format(name="second"))
        self.folder.write("two/c.py", lines_of(
            REPEATED.format(name="third"),
            "def spare(x, y):",
            "    return x",
            "def helper():",
            "    pass",
            "for line in lines:",
            "    queue.pop(0)",
            "    print('%s' % line)",
        ))
        self.folder.write("tests/test_c.py", "from two.c import helper\n")
        self.found = cli.run_survey(
            self.folder.root, ["one", "two"], ["tests"], [], SMALL
        )

    def test_each_package_is_measured_and_all_of_them_last(self):
        rows = report.summary(self.found)
        self.assertEqual(list(rows), ["one", "two", report.TOTAL])
        self.assertEqual(rows["one"]["repeated_within"], 12)
        self.assertEqual(rows["two"]["repeated_within"], 0)
        self.assertEqual(rows["two"]["repeated_across"], 6)
        self.assertEqual(rows[report.TOTAL]["unused_definitions"], 4)
        self.assertEqual(rows[report.TOTAL]["unused_parameters"], 1)
        self.assertEqual(rows["two"]["candidates_per_kloc"], "76.9")
        self.assertEqual(rows[report.TOTAL]["test_only"], 1)

    def test_the_json_names_everything_found(self):
        document = json.loads(report.as_json(self.found))
        self.assertEqual(document["thresholds"], {
            "min_lines": 3, "min_nodes": 10,
        })
        self.assertEqual(len(document["repeated"]), 1)
        self.assertIn("PYT-IDIOM-002", document["findings"])
        self.assertEqual(len(document["candidates"]), 1)

    def test_the_markdown_has_the_tables_and_examples(self):
        text = report.as_markdown(self.found, "Title")
        self.assertTrue(text.startswith("# Title\n"))
        for heading in ("## Repeated and unused code",
                        "## Findings per 1,000 code lines",
                        "## Candidate patterns"):
            self.assertIn(heading, text)
        self.assertIn("- front of a list in a loop: 1 in all", text)
        self.assertIn("`one/a.py:1-6`", text)
        self.assertIn("function `helper` at `two/c.py:10`", text)

    def test_a_section_with_nothing_has_no_list(self):
        self.assertEqual(report.examples("Title", []), [
            "", "## Title", "", "0 in all.",
        ])

    def test_a_section_shows_ten_examples_at_most(self):
        lines = report.examples("Title", [str(item) for item in range(12)])
        self.assertEqual(lines[3], "12 in all.")
        self.assertEqual(len(lines), 15)

    def test_the_json_does_not_depend_on_the_order_or_folder(self):
        again = cli.run_survey(
            Path(self.folder.holder.name), ["two", "one"], ["tests"], [],
            SMALL,
        )
        first = report.as_json(self.found)
        self.assertEqual(json.loads(first)["summary"],
                         json.loads(report.as_json(again))["summary"])
        self.assertEqual(first, report.as_json(cli.run_survey(
            self.folder.root, ["one", "two"], ["tests"], [], SMALL
        )))
