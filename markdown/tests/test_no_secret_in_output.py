# python-kind: test
"""No value of a file is ever printed back (C-8, design 6).

A marker is written into every place where a value can sit in a Markdown
file: a heading, a paragraph, code, a link, an image, HTML, a comment, a
table, and a file that is not UTF-8. The whole checker is run on each
file, in both formats, with every built rule, and the marker must not
come out in standard output or standard error, in any letter case. A
rule that is added is run on every snippet here without a change to this
file. The checks are proved with fake rules, so they bite before the
first rule is built.
"""

from collections.abc import Callable, Sequence
import io
from pathlib import Path
import tempfile
from typing import NamedTuple, override
import unittest

from markdowncheck import catalogue, cli
from markdowncheck.rules import base, registry
from markdowncheck.sources import Source

# Letters and digits only, so that it can stand in a label, a tag name,
# a destination and an info string.
MARKER = "q9z7VALUE4411"
FORMATS = ("text", "json")
NAME = "a.md"

SNIPPETS = {
    "an ATX heading": f"# {MARKER}\n",
    "a second title": f"# {MARKER}\n\n# {MARKER}\n",
    "a setext heading": f"{MARKER}\n=====\n",
    "a heading that skips a level": f"# {MARKER}\n\n### {MARKER}\n",
    "repeated headings": f"# T\n\n## {MARKER}\n\n## {MARKER}\n",
    "a heading with punctuation": f"# {MARKER}:\n",
    "an empty heading before text": f"#\n\n{MARKER}\n",
    "a paragraph": f"Some {MARKER} text.\n",
    "a long line": f"{MARKER} {'y' * 500}\n",
    "trailing spaces": f"{MARKER}   \n{MARKER}\n",
    "a hard break": f"{MARKER}\\\n{MARKER}\n",
    "a tab": f"{MARKER}\t{MARKER}\n",
    "a backslash escape": f"\\*{MARKER}\\*\n",
    "emphasis": f"*{MARKER}* and __{MARKER}__\n",
    "a code span": f"Run `{MARKER}` now.\n",
    "an indented block": f"Text.\n\n    {MARKER}\n",
    "a fenced block": f"```text\n{MARKER}\n```\n",
    "a fence with no language": f"```\n{MARKER}\n```\n",
    "a tilde fence": f"~~~\n{MARKER}\n~~~\n",
    "an unclosed fence": f"```\n{MARKER}\n",
    "a fence info string": f"```{MARKER}\nx\n```\n",
    "a prompt in a fence": f"```sh\n$ {MARKER}\n```\n",
    "an inline link's text": f"See [{MARKER}](other.md).\n",
    "an inline link's destination": f"See [this]({MARKER}).\n",
    "an inline link's title": f'See [this](a.md "{MARKER}").\n',
    "a link with no destination": f"See [{MARKER}]().\n",
    "a link's URL": f"See [this](https://example.com/{MARKER}).\n",
    "a reference link's text": f"See [{MARKER}][a].\n\n[a]: a.md\n",
    "a reference label": f"See [this][{MARKER}].\n\n[{MARKER}]: a.md\n",
    "a label with no definition": f"See [this][{MARKER}].\n",
    "a shortcut reference": f"See [{MARKER}].\n\n[{MARKER}]: a.md\n",
    "a definition's destination": f"[a]: {MARKER}\n",
    "a definition's title": f'[a]: a.md "{MARKER}"\n',
    "an unused definition": f"Text.\n\n[{MARKER}]: {MARKER}\n",
    "a repeated definition": f"[{MARKER}]: a.md\n[{MARKER}]: b.md\n",
    "an image's alt text": f"![{MARKER}](a.png)\n",
    "an image's source": f"![An image]({MARKER}.png)\n",
    "an image with no alt text": f"![]({MARKER}.png)\n",
    "an autolink": f"<https://example.com/{MARKER}>\n",
    "an email autolink": f"<{MARKER}@example.com>\n",
    "a bare URL": f"See https://example.com/{MARKER} here.\n",
    "raw inline HTML": f'Some <span title="{MARKER}">text</span>.\n',
    "a tag name": f"Some <{MARKER}>text</{MARKER}>.\n",
    "an HTML block": f"<div>\n{MARKER}\n</div>\n",
    "an HTML comment": f"Text.\n\n<!-- {MARKER} -->\n",
    "an inline HTML comment": f"Text <!-- {MARKER} --> here.\n",
    "a linter comment": f"<!-- markdownlint-disable {MARKER} -->\n",
    "a processing instruction": f"<?{MARKER}?>\n",
    "a declaration": f"<!{MARKER}>\n",
    "a CDATA section": f"<![CDATA[{MARKER}]]>\n",
    "front matter": f"---\ntitle: {MARKER}\n---\n",
    "a table": f"| {MARKER} | b |\n| --- | --- |\n| {MARKER} | d |\n",
    "a table with no outer pipes": f"{MARKER} | b\n--- | ---\n",
    "a block quote": f"> {MARKER}\n",
    "a bullet list": f"- {MARKER}\n- two\n",
    "a star bullet": f"* {MARKER}\n",
    "a plus bullet": f"+ {MARKER}\n",
    "mixed bullets": f"- {MARKER}\n\n* {MARKER}\n",
    "an ordered list": f"7. {MARKER}\n9. {MARKER}\n",
    "a task list": f"- [x] {MARKER}\n",
    "strikethrough": f"~~{MARKER}~~\n",
    "a footnote": f"Text[^{MARKER}].\n\n[^{MARKER}]: {MARKER}\n",
    "a thematic break": f"{MARKER}\n\n***\n",
    "many blank lines": f"{MARKER}\n\n\n\n{MARKER}\n",
    "no final newline": f"# {MARKER}",
    "blank lines at the end": f"# {MARKER}\n\n\n",
    "CR LF line endings": f"# {MARKER}\r\n\r\n{MARKER}\r\n",
    "a lone CR": f"# {MARKER}\r{MARKER}\n",
    "a byte order mark": f"﻿# {MARKER}\n",
    "a null byte": f"# {MARKER}\n\n{MARKER}\x00\n",
    "characters outside ASCII": f"# {MARKER} café\n\n {MARKER} \n",
}

# A file that is not UTF-8, with the marker before and after the fault.
NOT_UTF8 = {
    "a bad byte after the marker": f"# {MARKER}\n".encode() + b"\xff\n",
    "a bad byte before the marker": b"\xff " + f"{MARKER}\n".encode(),
    "a bad byte and a CR": f"{MARKER}\r\n".encode() + b"\xfe\n",
}


def _files() -> dict[str, bytes]:
    plain = {name: text.encode("utf-8") for name, text in SNIPPETS.items()}
    return plain | NOT_UTF8


class _Run(NamedTuple):
    """One run of the checker on one file.

    Attributes:
        code: The exit code.
        output: What was written to standard output.
        error: What was written to standard error.
    """

    code: int
    output: str
    error: str


def _run(
    data: bytes,
    output_format: str,
    rules: Sequence[base.Rule],
    catalogue_data: catalogue.Catalogue,
) -> _Run:
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / NAME).write_bytes(data)
        out, err = io.StringIO(), io.StringIO()
        code = cli.main(
            ["check", "--root", folder, "--format", output_format, NAME],
            data=catalogue_data, rules=rules, out=out, err=err,
        )
    return _Run(code, out.getvalue(), err.getvalue())


def _shows(text: str) -> bool:
    return MARKER.lower() in text.lower()


def leaks(
    data: bytes,
    rules: Sequence[base.Rule],
    catalogue_data: catalogue.Catalogue,
) -> list[str]:
    """List the places where the marker came out of the checker.

    Args:
        data: The bytes of the file to check.
        rules: The rules to run.
        catalogue_data: The catalogue of those rules.

    Returns:
        The format, the stream and the exit code of each leak.
    """
    found = []
    for output_format in FORMATS:
        done = _run(data, output_format, rules, catalogue_data)
        shown = (("output", done.output), ("error", done.error))
        found += [
            f"{output_format} {name}, exit {done.code}"
            for name, text in shown
            if _shows(text)
        ]
    return found


class NothingIsPrintedBack(unittest.TestCase):
    def setUp(self):
        self.data = catalogue.Catalogue.load()
        self.rules = registry.all_rules()

    def test_no_file_leaks_in_any_format(self):
        for name, data in _files().items():
            with self.subTest(file=name):
                self.assertEqual(leaks(data, self.rules, self.data), [])

    def test_every_file_is_judged(self):
        # A run that stops with exit 2 or 3 prints no findings, so it
        # would show nothing about what the findings say.
        for name, data in _files().items():
            with self.subTest(file=name):
                done = _run(data, "json", self.rules, self.data)
                self.assertIn(done.code, (0, 1))
                self.assertEqual(done.error, "")

    def test_the_marker_is_in_every_file(self):
        for name, data in _files().items():
            with self.subTest(file=name):
                self.assertIn(MARKER.encode("utf-8"), data)


FAKE = catalogue.Catalogue({
    "standard": {"name": "Markdown standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P1", "name": "One"}],
    "rules": [{
        "id": "MKD-FAKE-001", "family": "FAKE", "stage": 3,
        "principles": ["P1"], "text": "t", "why": "w", "fix": "f",
    }],
})


class _Fake(base.Rule):
    """A rule whose detail is made from the file by a given function.

    Attributes:
        detail: What makes the detail of the finding from the file. It
            may raise.
    """

    rule_id = "MKD-FAKE-001"

    def __init__(self, detail: Callable[[Source], str]):
        self.detail = detail

    @override
    def check_source(self, source: Source) -> base.Outcome:
        return base.Outcome(True, (base.Finding(1, 1, self.detail(source)),))


def _quoted(source: Source) -> str:
    return source.lines[0]


def _folded(source: Source) -> str:
    return source.lines[0].lower()


def _named(source: Source) -> str:
    return "a heading"


def _raised(source: Source) -> str:
    raise ValueError(source.text)


class TheCheckFindsALeak(unittest.TestCase):
    """The check must catch a rule that prints a value."""

    data = SNIPPETS["an ATX heading"].encode("utf-8")

    def found(self, detail: Callable[[Source], str]) -> list[str]:
        return leaks(self.data, [_Fake(detail)], FAKE)

    def test_a_rule_that_quotes_a_value_is_caught_in_both_formats(self):
        self.assertEqual(
            self.found(_quoted), ["text output, exit 1", "json output, exit 1"]
        )

    def test_a_value_in_another_letter_case_is_caught(self):
        self.assertEqual(
            self.found(_folded), ["text output, exit 1", "json output, exit 1"]
        )

    def test_a_rule_that_names_the_construct_is_not_caught(self):
        self.assertEqual(self.found(_named), [])

    def test_a_rule_that_raises_with_a_value_prints_none_of_it(self):
        self.assertEqual(self.found(_raised), [])
        done = _run(self.data, "text", [_Fake(_raised)], FAKE)
        self.assertEqual((done.code, done.output), (3, ""))
        self.assertIn("MKD-FAKE-001", done.error)
        self.assertIn("ValueError", done.error)
