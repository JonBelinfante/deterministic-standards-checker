# python-kind: test
"""Tests for the shared facts the rule families read: header, canonical blocks, options and tier."""
import glob
from pathlib import Path
import unittest

from bashcheck import blocks, header, options, tier
from bashcheck.canonical import BLOCKS
from tests.helpers import ROOT, TESTDATA, read_text, source


class Canonical(unittest.TestCase):
    def test_the_text_in_the_program_equals_the_reference_files(self):
        files = sorted(
            glob.glob(str(Path(ROOT, "standard", "bash", "canonical", "*.sh")))
        )
        self.assertEqual(
            sorted(BLOCKS), sorted(Path(f).name[:-3] for f in files)
        )
        for path in files:
            with open(path, encoding="utf-8") as f:
                code = [
                    line.strip()
                    for line in f.read().split("\n")
                    if line.strip() and not line.lstrip().startswith("#")
                ]
            with self.subTest(block=Path(path).name):
                self.assertEqual(
                    blocks.canonical_lines(Path(path).name[:-3]), code
                )


class Header(unittest.TestCase):
    TEXT = (
        "#!/usr/bin/env bash\n# script-kind: executable\n# Purpose: Do it.\n# Requires: awk sed\n"
        "# Exit codes: 0 ok\nset -Eeuo pipefail\n"
    )

    def test_fields_in_order(self):
        h = header.header_of(source(self.TEXT))
        self.assertEqual(h.shebang, "#!/usr/bin/env bash")
        self.assertEqual(
            [(f.name, f.line) for f in h.fields],
            [
                ("script-kind", 2),
                ("Purpose", 3),
                ("Requires", 4),
                ("Exit codes", 5),
            ],
        )
        self.assertEqual((h.kind, h.requires), ("executable", ["awk", "sed"]))

    def test_requires_none(self):
        self.assertEqual(
            header.header_of(source("# Requires: none\n:\n")).requires, []
        )

    def test_no_header(self):
        h = header.header_of(source("set -e\n# Purpose: late\n"))
        self.assertEqual(
            (h.shebang, h.fields, h.kind, h.requires), (None, [], None, None)
        )

    def test_the_block_ends_at_a_blank_line(self):
        h = header.header_of(
            source("#!/bin/sh\n# Purpose: a\n\n# Usage: b\n:\n")
        )
        self.assertEqual([f.name for f in h.fields], ["Purpose"])


class Blocks(unittest.TestCase):
    def test_canonical_die_with_other_comments_and_layout(self):
        text = (
            '# my own words\ndie() {\n    local status="${1:?status required}"\n'
            '  local message="${2:?message required}"  # why\n\n  log ERROR "${message}"\n  exit "${status}"\n}\n'
        )
        self.assertTrue(blocks.function_is_canonical(source(text), "die"))

    def test_changed_die(self):
        self.assertFalse(
            blocks.function_is_canonical(
                source("die() {\n  exit 1\n}\n"), "die"
            )
        )

    def test_missing_function(self):
        self.assertIsNone(
            blocks.function_is_canonical(source("f() {\n  :\n}\n"), "die")
        )

    def test_the_version_guard_is_found_from_the_tree_not_from_the_text(
        self,
    ):  # code-quality proposal 7
        body = source(
            "if x; then # BASH_VERSINFO\n  y\nfi\nif (( BASH_VERSINFO[0] < 4 )); then\n  z\nfi\n"
            'echo "BASH_VERSINFO"\n'
        ).outline.script.body
        self.assertEqual(
            [blocks.is_version_guard(node) for node in body],
            [False, True, False],
        )

    def test_the_configuration_line_ignores_a_trailing_comment_but_not_other_text(
        self,
    ):
        text = (
            '[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}" # '
            'canonical\n[[ -n "${CONFIG_FILE}" ]] && source '
            '"${CONFIG_FILE}"\n'
        )
        s = source(text)
        self.assertEqual(
            [blocks.is_config_load(s, node) for node in s.outline.script.body],
            [True, False],
        )


class Options(unittest.TestCase):
    MAIN = (
        'main() {\n  while (( $# > 0 )); do\n    case "${1}" in\n      -h | --help) usage ;;\n'
        '      --keep-days) keep="${2}"; shift 2 ;;\n      -v | --verbose) v=1; shift ;;\n'
        "      -*) die 2 x ;;\n    esac\n  done\n}\n"
    )

    def test_value_and_flag(self):
        main = blocks.functions(source(self.MAIN))["main"]
        self.assertEqual(
            [
                (o.patterns, o.takes_value)
                for o in options.option_branches(main)
            ],
            [(["--keep-days"], True), (["-v", "--verbose"], False)],
        )


class Tier(unittest.TestCase):
    def tier(self, text, small=20, medium=99):
        return tier.tier_of(source(text), small, medium)

    def test_small(self):
        self.assertEqual(self.tier("echo a\n"), "small")

    def test_mktemp_makes_medium(self):
        self.assertEqual(
            self.tier('f() {\n  local t\n  t="$(mktemp)"\n}\n'), "medium"
        )

    def test_trap_makes_medium(self):
        self.assertEqual(self.tier("trap cleanup EXIT\n"), "medium")

    def test_option_with_value_makes_medium(self):
        self.assertEqual(self.tier(Options.MAIN), "medium")

    def test_size_decides(self):
        body = "".join(f"echo {index}\n" for index in range(21))
        self.assertEqual(self.tier(body), "medium")
        self.assertEqual(self.tier(body, small=21), "small")
        self.assertEqual(self.tier(body, small=5, medium=20), "large")

    def test_template_and_comments_are_not_own_code(self):
        text = (
            "# c\nset -Eeuo pipefail\nshopt -s "
            'inherit_errexit\nreadonly SCRIPT_NAME="${0##*/}"\n\nmain '
            '"$@"\n'
        )
        self.assertEqual(tier.own_code_lines(source(text)), 0)

    def test_a_library_has_no_tier(self):
        self.assertIsNone(self.tier("# script-kind: library\necho a\n"))

    def test_unparseable_has_no_tier(self):
        self.assertIsNone(self.tier("if then\n"))

    def test_the_reference_example_is_94_lines_and_medium(self):
        s = source(read_text(TESTDATA, "comfort", "rotate-logs.sh"))
        self.assertEqual(
            (tier.own_code_lines(s), tier.tier_of(s, 20, 99)), (94, "medium")
        )

    def test_the_whole_script_proof_is_large_and_meets_the_large_only_rules(
        self,
    ):
        from bashcheck.config import Thresholds
        from bashcheck.rules.registry import all_rules

        with open(
            str(Path(TESTDATA, "comfort", "whole-script-proof.sh")),
            encoding="utf-8",
        ) as handle:
            s = source(handle.read())
        self.assertEqual(tier.tier_of(s, 20, 99), "large")
        self.assertGreaterEqual(tier.own_code_lines(s), 100)
        outcomes = {r.id: r.check(s, Thresholds()) for r in all_rules()}
        for rule_id in (
            "BSH-REQ-004",
            "BSH-OBS-006",
        ):  # the rules that apply to large scripts only
            with self.subTest(rule=rule_id):
                self.assertTrue(outcomes[rule_id].applicable)
        self.assertEqual(
            {k: v.findings for k, v in outcomes.items() if v.findings}, {}
        )
