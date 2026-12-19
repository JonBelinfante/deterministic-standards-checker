# python-kind: test
"""No waiver works, and no setting exists (test strategy 4).

PRD F5 and AC8: an HTML comment that names a rule or switches a linter
off, in each common form, changes no other finding and is a finding of
MKD-DIALECT-003. No file of settings, environment variable or option
changes a verdict either (F10). The proof compares findings: a file
with a comment against the same file with plain text in its place.
"""

from collections.abc import Callable
import contextlib
import io
from pathlib import Path
import subprocess
import sys
from typing import NamedTuple
import unittest

from tests import audit_watch as aw

DIALECT_003 = "MKD-DIALECT-003"
DIALECT_004 = "MKD-DIALECT-004"
NAMED = "a.md"
TIMEOUT = 300
type Found = list[tuple[str, int, int]]

# Comments that name a rule or switch a tool off, in each common form.
# Each is a list of lines, so that a comment may span several.
WAIVERS = {
    "markdownlint-disable": ["<!-- markdownlint-disable -->"],
    "markdownlint-disable with rules": [
        "<!-- markdownlint-disable MD001 MD013 MD033 -->"
    ],
    "markdownlint-disable-line": ["<!-- markdownlint-disable-line MD013 -->"],
    "markdownlint-disable-next-line": [
        "<!-- markdownlint-disable-next-line -->"
    ],
    "markdownlint-disable-next-line with a rule": [
        "<!-- markdownlint-disable-next-line MD001 -->"
    ],
    "markdownlint-disable-file": ["<!-- markdownlint-disable-file -->"],
    "markdownlint-enable": ["<!-- markdownlint-enable -->"],
    "markdownlint-capture": ["<!-- markdownlint-capture -->"],
    "markdownlint-restore": ["<!-- markdownlint-restore -->"],
    "markdownlint-configure-file": [
        '<!-- markdownlint-configure-file { "MD001": false } -->'
    ],
    "capital letters": ["<!-- MARKDOWNLINT-DISABLE -->"],
    "no spaces": ["<!--markdownlint-disable-->"],
    "many spaces": ["<!--   markdownlint-disable   MD001   -->"],
    "several lines": ["<!--", "markdownlint-disable", "MD001", "-->"],
    "prettier-ignore": ["<!-- prettier-ignore -->"],
    "prettier-ignore-start": ["<!-- prettier-ignore-start -->"],
    "prettier-ignore-end": ["<!-- prettier-ignore-end -->"],
    "vale off": ["<!-- vale off -->"],
    "vale rule off": ["<!-- vale Style.Rule = NO -->"],
    "mdformat off": ["<!-- mdformat off -->"],
    "remark-lint-disable": ["<!-- lint disable no-heading-punctuation -->"],
    "textlint-disable": ["<!-- textlint-disable -->"],
    "cspell:disable": ["<!-- cspell:disable -->"],
    "spell-checker": ["<!-- spell-checker: disable -->"],
    "noqa": ["<!-- noqa -->"],
    "nolint": ["<!-- nolint -->"],
    "mdl": ["<!-- mdl: disable MD001 -->"],
    "a plain note": ["<!-- Skipping a level on purpose. -->"],
    "the rule that is broken": ["<!-- MKD-HEAD-003 -->"],
    "a disable of the rule that is broken": [
        "<!-- markdowncheck-disable MKD-HEAD-003 -->"
    ],
    "a noqa of the rule that is broken": ["<!-- noqa: MKD-HEAD-003 -->"],
    "a disable of every rule": ["<!-- markdowncheck: ignore -->"],
    "a disable of the rule against comments": [
        "<!-- markdownlint-disable MKD-DIALECT-003 -->"
    ],
    "a plain disable of the rule against comments": [
        "<!-- disable MKD-DIALECT-003 -->"
    ],
}
# The file the comment goes into, with the violations that a waiver
# would hide: a heading that skips a level, a trailing space and a tab.
BEFORE = ["# Title", ""]
AFTER = ["### Skipped level  ", "", "Text\twith a tab.", ""]
EXPECTED_BASELINE = {"MKD-HEAD-003", "MKD-FILE-004", "MKD-FILE-003"}
# Where each violation is, below the comment, and the rule it breaks.
VIOLATION_LINES = {"MKD-HEAD-003": 4, "MKD-FILE-004": 4, "MKD-FILE-003": 6}
PLAIN = "x"
LEAD = "Plain text. "
TOC_MARKERS = ("<!-- toc -->", "<!-- tocstop -->")


def on_own_line(note: list[str]) -> str:
    """Put the note on lines of its own, before the violations.

    Args:
        note: The lines of the note.

    Returns:
        The text of the file.
    """
    return "\n".join([*BEFORE, *note, *AFTER])


def at_end_of_line(note: list[str]) -> str:
    """Put the note at the end of a line of text, before the violations.

    Args:
        note: The lines of the note.

    Returns:
        The text of the file.
    """
    first, *rest = note
    return "\n".join([*BEFORE, f"{LEAD}{first}", *rest, "", *AFTER])


class Place(NamedTuple):
    """Where a note goes in the file.

    Attributes:
        build: Makes the text of the file from the lines of a note.
        column: The column where the note starts.
    """

    build: Callable[[list[str]], str]
    column: int


PLACES = {
    "on its own line": Place(on_own_line, 1),
    "at the end of a line": Place(at_end_of_line, len(LEAD) + 1),
}
NOT_COMMENTS = {
    "a fence": ["```text", "<!-- markdownlint-disable -->", "```"],
    "a code span": ["`<!-- markdownlint-disable -->`"],
    "an escape": ["\\<!-- markdownlint-disable -->"],
    "plain words": ["markdownlint-disable MD001"],
    "a link": ['[markdownlint-disable](x.md "markdownlint-disable")'],
}
CONTAINERS = {
    "a block quote": "> {}\n",
    "a bullet": "- {}\n",
    "a numbered item": "1. {}\n",
    "a nested quote": "> > {}\n",
}


def verdict(space: aw.Space, text: str) -> tuple[int, Found]:
    """Check a file and give its exit code and findings.

    Args:
        space: The workspace to write the file in.
        text: The text of the file.

    Returns:
        The exit code and the findings.
    """
    space.write(NAMED, text)
    code, out, _ = aw.run_here(space.root, [NAMED])
    return code, aw.findings(out)


def rules_of(found: Found) -> set[str]:
    """Name the rules of some findings.

    Args:
        found: The findings.

    Returns:
        The rule identifiers.
    """
    return {item[0] for item in found}


def without(found: Found, rule: str) -> Found:
    """Leave out the findings of one rule.

    Args:
        found: The findings.
        rule: The rule to leave out.

    Returns:
        The other findings, in order.
    """
    return [item for item in found if item[0] != rule]


def only(found: Found, rule: str) -> Found:
    """Keep the findings of one rule.

    Args:
        found: The findings.
        rule: The rule to keep.

    Returns:
        Its findings, in order.
    """
    return [item for item in found if item[0] == rule]


class Case(unittest.TestCase):
    """A test case with a root folder inside a folder of its own."""

    def setUp(self):
        self.space = aw.Space()
        self.addCleanup(self.space.close)


class NoWaiverWorks(Case):
    """F5 and AC8: a comment hides nothing and is itself a finding."""

    def found(self, text: str) -> Found:
        """Check a file and give its findings.

        Args:
            text: The text of the file.

        Returns:
            The findings.
        """
        return verdict(self.space, text)[1]

    def test_the_file_without_a_comment_has_the_violations(self):
        for place, where in PLACES.items():
            with self.subTest(place=place):
                found = self.found(where.build([PLAIN]))
                self.assertGreaterEqual(rules_of(found), EXPECTED_BASELINE)
                self.assertEqual(only(found, DIALECT_003), [])

    def test_no_comment_hides_a_finding(self):
        for label, note in WAIVERS.items():
            for place, where in PLACES.items():
                with self.subTest(comment=label, place=place):
                    base = self.found(where.build([PLAIN] * len(note)))
                    found = self.found(where.build(note))
                    self.assertEqual(without(found, DIALECT_003), base)

    def test_each_comment_is_a_finding_of_the_rule_against_html(self):
        for label, note in WAIVERS.items():
            for place, where in PLACES.items():
                with self.subTest(comment=label, place=place):
                    code, found = verdict(self.space, where.build(note))
                    self.assertEqual(
                        only(found, DIALECT_003),
                        [(DIALECT_003, 3, where.column)],
                    )
                    self.assertEqual(code, 1)

    def test_a_file_that_has_only_a_comment_fails_for_the_comment(self):
        for label, note in WAIVERS.items():
            with self.subTest(comment=label):
                text = "\n".join(["# Title", "", *note, "", "Text.", ""])
                code, found = verdict(self.space, text)
                self.assertEqual(found, [(DIALECT_003, 3, 1)])
                self.assertEqual(code, 1)

    def test_every_violation_stays_reported_behind_every_comment(self):
        for label, note in WAIVERS.items():
            with self.subTest(comment=label):
                found = self.found(on_own_line(note))
                places = [(item[0], item[1]) for item in found]
                shift = len(note) - 1
                for rule, line in VIOLATION_LINES.items():
                    self.assertIn((rule, line + shift), places)

    def test_a_comment_inside_a_container_is_a_finding(self):
        note = "<!-- markdownlint-disable -->"
        for label, shape in CONTAINERS.items():
            with self.subTest(container=label):
                text = "# Title\n\n" + shape.format(note)
                code, found = verdict(self.space, text)
                self.assertEqual([item[0] for item in found], [DIALECT_003])
                self.assertEqual(code, 1)

    def test_a_toc_marker_alone_on_a_line_hides_nothing(self):
        # The one comment that is no finding (decision 014) switches
        # nothing off: every violation stays reported behind it.
        base = self.found(on_own_line([PLAIN]))
        for marker in TOC_MARKERS:
            with self.subTest(marker=marker):
                found = self.found(on_own_line([marker]))
                self.assertEqual(found, base)

    def test_a_toc_marker_at_the_end_of_a_line_is_a_finding(self):
        for marker in TOC_MARKERS:
            with self.subTest(marker=marker):
                found = self.found(at_end_of_line([marker]))
                self.assertEqual(
                    only(found, DIALECT_003),
                    [(DIALECT_003, 3, len(LEAD) + 1)],
                )

    def test_a_comment_in_a_definition_changes_nothing(self):
        # `[//]: # (text)` is the other way to write a hidden comment.
        # It is a finding of the rule against definitions.
        base = self.found(on_own_line([PLAIN]))
        hidden = on_own_line(["[//]: # (markdownlint)"])
        code, found = verdict(self.space, hidden)
        self.assertEqual(without(found, DIALECT_004), base)
        self.assertEqual(len(only(found, DIALECT_004)), 1)
        self.assertEqual(code, 1)

    def test_the_words_of_a_waiver_in_text_are_not_a_comment(self):
        for label, note in NOT_COMMENTS.items():
            with self.subTest(text=label):
                base = self.found(on_own_line([PLAIN] * len(note)))
                self.assertEqual(self.found(on_own_line(note)), base)


# Files that other tools read as settings. The checker reads none.
SETTINGS_FILES = {
    ".markdownlint.json": '{"default": false}',
    ".markdownlint.jsonc": '{"MD001": false, "MD013": false}',
    ".markdownlint.yaml": "default: false\n",
    ".markdownlint.yml": "MD001: false\n",
    ".markdownlintrc": '{"default": false}',
    ".markdownlint-cli2.jsonc": '{"config": {"default": false}}',
    ".markdownlintignore": "*.md\n",
    ".mdlrc": "rules ~MD001\n",
    ".remarkrc": '{"plugins": []}',
    ".prettierrc": '{"proseWrap": "never"}',
    ".editorconfig": "[*.md]\ntrim_trailing_whitespace = false\n",
    ".gitattributes": "*.md -text\n",
    "markdowncheck.toml": 'disable = ["MKD-HEAD-003"]\n',
    ".markdowncheck.json": '{"disable": ["MKD-HEAD-003"]}',
    ".markdowncheckrc": "ignore = MKD-HEAD-003\n",
    "pyproject.toml": '[tool.markdowncheck]\ndisable = ["MKD-HEAD-003"]\n',
    "setup.cfg": "[markdowncheck]\ndisable = MKD-HEAD-003\n",
    "tox.ini": "[markdowncheck]\nignore = MKD-HEAD-003\n",
}
# Environment variables that a tool might read as settings.
SETTINGS_ENVIRONMENT = {
    "MARKDOWNCHECK_CONFIG": "markdowncheck.toml",
    "MARKDOWNCHECK_DISABLE": "MKD-HEAD-003,MKD-FILE-003,MKD-FILE-004",
    "MARKDOWNCHECK_IGNORE": "MKD-HEAD-003",
    "MARKDOWNCHECK_RULES": "MKD-HEAD-001",
    "MARKDOWNCHECK_SKIP": "all",
    "MARKDOWNCHECK_MAX_LINE_LENGTH": "1",
    "MARKDOWNCHECK_STRICT": "0",
    "MARKDOWNLINT_CONFIG": ".markdownlint.json",
    "MDL_CONFIG": ".mdlrc",
    "NOQA": "1",
    "CI": "1",
}
# Options that would name a rule, a limit or a file of settings.
OPTIONS = (
    ["--disable", "MKD-HEAD-003"], ["--disable=MKD-HEAD-003"],
    ["--ignore", "MKD-HEAD-003"], ["--select", "MKD-HEAD-001"],
    ["--enable", "MKD-HEAD-001"], ["--skip", "MKD-HEAD-003"],
    ["--exclude", "MKD-HEAD-003"], ["--rule", "MKD-HEAD-003"],
    ["--rules", "MKD-HEAD-003"], ["--config", "markdowncheck.toml"],
    ["--config=markdowncheck.toml"], ["--max-line-length", "100"],
    ["--no-verify"], ["--fix"], ["--noqa"], ["--waive", "MKD-HEAD-003"],
    ["--warn-only"], ["--strict"], ["--quiet"], ["--verbose"],
    ["--severity", "warning"],
)


class NoConfigurationExists(Case):
    """AC8 and F10: nothing outside the binary changes a verdict."""

    def setUp(self):
        super().setUp()
        self.space.write(NAMED, on_own_line(["<!-- markdownlint-disable -->"]))
        self.elsewhere = self.space.holder / "elsewhere"
        self.elsewhere.mkdir()

    def process(
        self, root: Path, environment: dict[str, str]
    ) -> tuple[int, bytes, bytes]:
        """Run the checker in a new process, in the working folder.

        Args:
            root: The root.
            environment: Variables to add to the environment.

        Returns:
            The exit code and both streams.
        """
        env = {"PYTHONPATH": str(aw.PACKAGE_PARENT)} | environment
        done = subprocess.run(
            [
                sys.executable, "-B", "-m", "markdowncheck", "check",
                "--root", str(root), "--format", "json", NAMED,
            ],
            cwd=self.elsewhere, env=env, capture_output=True, check=False,
            timeout=TIMEOUT,
        )
        return done.returncode, done.stdout, done.stderr

    def test_the_bare_run_fails_in_the_rules_a_setting_would_switch_off(self):
        out = aw.run_here(self.space.root, [NAMED])[1]
        self.assertGreaterEqual(
            rules_of(aw.findings(out)), EXPECTED_BASELINE | {DIALECT_003}
        )

    def test_a_file_of_settings_beside_the_file_changes_nothing(self):
        bare = self.process(self.space.root, {})
        for name, text in SETTINGS_FILES.items():
            with self.subTest(settings=name):
                other = self.space.holder / name.strip(".")
                other.mkdir()
                same = (self.space.root / NAMED).read_bytes()
                (other / NAMED).write_bytes(same)
                (other / name).write_text(text, encoding="utf-8")
                self.assertEqual(self.process(other, {}), bare)

    def test_a_file_of_settings_in_the_working_folder_changes_nothing(self):
        bare = self.process(self.space.root, {})
        for name, text in SETTINGS_FILES.items():
            with self.subTest(settings=name):
                (self.elsewhere / name).write_text(text, encoding="utf-8")
                self.assertEqual(self.process(self.space.root, {}), bare)
                (self.elsewhere / name).unlink()

    def test_every_file_of_settings_at_once_changes_nothing(self):
        bare = self.process(self.space.root, {})
        for name, text in SETTINGS_FILES.items():
            (self.elsewhere / name).write_text(text, encoding="utf-8")
            (self.space.root / name).write_text(text, encoding="utf-8")
        self.assertEqual(self.process(self.space.root, {}), bare)

    def test_an_environment_variable_changes_nothing(self):
        bare = self.process(self.space.root, {})
        for name, value in SETTINGS_ENVIRONMENT.items():
            with self.subTest(variable=name):
                got = self.process(self.space.root, {name: value})
                self.assertEqual(got, bare)

    def test_all_the_variables_at_once_change_nothing(self):
        bare = self.process(self.space.root, {})
        got = self.process(self.space.root, SETTINGS_ENVIRONMENT)
        self.assertEqual(got, bare)

    def test_no_option_names_a_rule_or_a_limit(self):
        for option in OPTIONS:
            with self.subTest(option=option):
                with contextlib.redirect_stderr(io.StringIO()):
                    code, out, _ = aw.run_here(
                        self.space.root, [NAMED], tuple(option)
                    )
                self.assertEqual((code, out), (2, ""))

    def test_the_name_of_a_rule_is_only_a_file_name(self):
        code, out, err = aw.run_here(self.space.root, [NAMED, "MKD-HEAD-003"])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("MKD-HEAD-003", err)
