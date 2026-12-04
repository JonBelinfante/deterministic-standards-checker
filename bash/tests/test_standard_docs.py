# python-kind: test
"""Test that the rule tables of the standard match the rule data.

The rule tables in docs/bash-standard.md are written from
bashcheck/data/rules.json, so the document cannot drift from the rules
the checker enforces (PRD AC5).
"""
from pathlib import Path
import re
import unittest

from bashcheck.catalogue import Catalogue
from bashcheck.config import Thresholds
from bashcheck.orchestrator import Orchestrator
from bashcheck.rules.registry import all_rules
from bashcheck.sources import SourceFile
from tests.helpers import ROOT
from tools import standard_docs


class TheStandardDocument(unittest.TestCase):
    def test_the_tables_are_exactly_what_the_rule_data_generates(self):
        with open(
            str(Path(ROOT, "docs", "bash-standard.md")), encoding="utf-8"
        ) as handle:
            document = handle.read()
        self.assertEqual(
            standard_docs.render(document, Catalogue.load()), document
        )

    def test_every_rule_of_the_catalogue_appears_in_a_table(self):
        with open(
            str(Path(ROOT, "docs", "bash-standard.md")), encoding="utf-8"
        ) as handle:
            document = handle.read()
        for rule in Catalogue.load().rules:
            with self.subTest(rule=rule.id):
                self.assertIn(
                    "| " + rule.id.replace("BSH-", "") + " |", document
                )

    def test_a_marker_without_rules_or_a_table_without_a_marker_is_refused(
        self,
    ):
        catalogue = Catalogue.load()
        with self.assertRaises(ValueError):
            standard_docs.render(
                "<!-- rules:begin NOPE -->\n<!-- rules:end NOPE -->", catalogue
            )
        with self.assertRaises(ValueError):
            standard_docs.render("no markers at all", catalogue)


class TheReferenceExample(unittest.TestCase):
    """Check that the worked example passes every rule.

    The standard says its worked example is a permanent golden case:
    every release passes it on every rule.
    """

    def test_the_example_in_the_standard_passes_every_rule(self):
        with open(
            str(Path(ROOT, "docs", "bash-standard.md")), encoding="utf-8"
        ) as handle:
            lines = handle.read().split("\n")
        start = lines.index("```bash") + 1
        end = lines.index("```", start)
        text = "\n".join(lines[start:end]) + "\n"

        verdict = Orchestrator(
            Catalogue.load(), all_rules(), Thresholds()
        ).check([SourceFile("rotate-logs.sh", text.encode("utf-8"))])
        self.assertEqual(
            [
                (handle.rule, handle.line, handle.column)
                for handle in verdict.files[0].findings
            ],
            [],
        )
        self.assertEqual(
            len(verdict.files[0].rules_applied)
            + len(verdict.files[0].rules_not_applicable),
            170,
        )

    def test_the_thresholds_in_the_standard_are_the_ones_the_checker_uses(
        self,
    ):
        with open(
            str(Path(ROOT, "docs", "bash-standard.md")), encoding="utf-8"
        ) as handle:
            document = handle.read()
        section = document.split("## 4. Tunable thresholds")[1].split(
            "## Appendix A"
        )[0]
        listed = {}
        for line in section.split("\n"):
            if line.startswith("| `max_"):
                name, value = [
                    cell.strip(" `|") for cell in line.strip("|").split("|")
                ]
                listed[name] = int(value)
        self.assertEqual(listed, Thresholds().as_dict())

    def test_every_rule_id_in_the_standard_exists_except_the_withdrawn(self):
        """Check every rule id in the standard exists except the.

        Check that every rule id the standard mentions exists apart from
        the withdrawn one.
        """
        with open(
            str(Path(ROOT, "docs", "bash-standard.md")), encoding="utf-8"
        ) as handle:
            mentioned = set(re.findall(r"\b([A-Z]{3}-\d{3})\b", handle.read()))
        known = {
            rule.id.replace("BSH-", "") for rule in Catalogue.load().rules
        }
        self.assertEqual(
            mentioned - known, {"PIP-003"}
        )  # PIP-003 was withdrawn when xargs was banned (PIP-004)


def _rule_ids(part):
    found = set()
    for family, number in re.findall(
        r"([A-Z]{3}-\d{3}) to [A-Z]{3}-(\d{3})", part
    ):
        found |= {
            f"{family[:4]}{index:03d}"
            for index in range(int(family[4:]), int(number) + 1)
        }
    return found | set(
        re.findall(
            r"\b([A-Z]{3}-\d{3})\b",
            re.sub(r"[A-Z]{3}-\d{3} to [A-Z]{3}-\d{3}", "", part),
        )
    )


class TheProseAgreesWithTheData(unittest.TestCase):
    def document(self):
        with open(
            str(Path(ROOT, "docs", "bash-standard.md")), encoding="utf-8"
        ) as handle:
            return handle.read()

    def test_the_tier_limited_rules_of_the_standard_match_the_data(self):
        """Check the tier limited rules of the standard match the data.

        Check that the rules the standard marks as tier limited are the
        ones in the data.
        """
        text = self.document()
        paragraph = next(
            line
            for line in text.split("\n")
            if line.startswith("Rules that apply to some tiers only")
        )
        medium_part, large_part = paragraph.split("**Large only**")

        data = {
            rule.id.replace("BSH-", ""): rule.tiers
            for rule in Catalogue.load().rules
        }
        self.assertEqual(
            {key for key, tier in data.items() if tier == "medium"},
            _rule_ids(medium_part),
        )
        self.assertEqual(
            {key for key, tier in data.items() if tier == "large"},
            _rule_ids(large_part.split(".")[0]),
        )

    def test_the_report_order_table_agrees_with_the_stage_of_each_rule(self):
        stages = {}
        for rule in Catalogue.load().rules:
            stages.setdefault(rule.stage, set()).add(
                rule.id.replace("BSH-", "")
            )
        self.assertEqual(
            stages[1], {"PRS-001", "PRS-002", "HDR-001", "HDR-002"}
        )
        self.assertTrue(
            all(
                name.split("-")[0] in ("FMT", "WSP", "LAY")
                for name in stages[2]
            )
        )
        self.assertEqual(
            {name for name in stages[2] if name.startswith("LAY")},
            {"LAY-001", "LAY-002", "LAY-003", "LAY-004", "LAY-011"},
        )
        families3 = {name.split("-")[0] for name in stages[3]}
        self.assertEqual(
            families3,
            {
                "HDR",
                "TIR",
                "REQ",
                "CLI",
                "VER",
                "OPT",
                "LOC",
                "ERR",
                "OBS",
                "LIB",
                "STX",
            },
        )
        self.assertTrue(
            stages[3] >= {"HDR-003", "HDR-004", "HDR-005"}
            and not (stages[3] & {"HDR-001", "HDR-002"})
        )
