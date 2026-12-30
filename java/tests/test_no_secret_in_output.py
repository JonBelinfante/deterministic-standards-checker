# python-kind: test
"""No value of a file is ever printed back (C-11, design 6).

A marker is written into every place where a value can sit: an
identifier, the text of a string, a comment, a call, a line that does
not parse. The whole checker is run on each file, in both formats, and
the marker must not come out in standard output or standard error. A
rule task adds a file to `testdata/secret/` for each rule that sees a
value; such a file ends in `.txt`, because no `.java` file is kept
there. A name is not a value: the name of a type may be reported, and
the text of what a string holds may not.
"""

import io
from pathlib import Path
import tempfile
import unittest

from javacheck import catalogue, cli
from javacheck.rules import base, registry

MARKER = "q9z7-VALUE-4411"
NAME = MARKER.replace("-", "_")
FOLDER = Path(__file__).resolve().parent.parent / "testdata" / "secret"
PROFILES = ("application", "library", "test")
FORMATS = ("text", "json")
SUFFIX = ".txt"

SNIPPETS = {
    "a field name": f"class A {{ int {NAME}; }}\n",
    "a class name": f"class {NAME} {{}}\n",
    "a method name": f"class A {{ void {NAME}() {{}} }}\n",
    "a string": f'class A {{ String s = "{MARKER}"; }}\n',
    "a string with escapes": (
        f"class A {{ String s = \"\\u0041{MARKER}\\n\"; char c = 'x'; }}\n"
    ),
    "a text block": f'class A {{ String s = """\n    {MARKER}\n    """; }}\n',
    "a line comment": f"class A {{}} // {MARKER}\n// {MARKER}\n",
    "a block comment": f"/* {MARKER} */\nclass A {{}}\n",
    "a javadoc": f"/**\n * {MARKER}\n */\nclass A {{}}\n",
    "a waiver comment": f"class A {{}} // NOPMD {MARKER}\n",
    "an annotation": f'@SuppressWarnings("{MARKER}")\nclass A {{}}\n',
    "a package": f"package {NAME};\nclass A {{}}\n",
    "an import": f"import {NAME}.X;\nclass A {{}}\n",
    "a call": f'class A {{ void f() {{ g("{MARKER}"); }} }}\n',
    "a throw": f'class A {{ void f() {{ throw new E("{MARKER}"); }} }}\n',
    "a long line": f'class A {{ String s = "{MARKER}" + "{"y" * 120}"; }}\n',
    "a syntax error": f'class A {{ String s = "{MARKER}" \n void f( }}\n',
    "an unterminated string": f'class A {{ String s = "{MARKER}\n}}\n',
    "an unterminated comment": f"class A {{}} /* {MARKER}\n",
    "a null byte": f'class A {{ String s = "{MARKER}"; }}\x00\n',
}


def _written(snippet: str, profile: str) -> bytes:
    return f"// java-kind: {profile}\n{snippet}".encode("utf-8")


def leaks(data: bytes, rules, catalogue_data) -> list[object]:
    """List the places where the marker came out.

    Args:
        data: The bytes of the file to check.
        rules: The rules.
        catalogue_data: The catalogue data.

    Returns:
        A description of each leak that was found.
    """
    found = []
    for output_format in FORMATS:
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "A.java").write_bytes(data)
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                [
                    "check",
                    "--root",
                    folder,
                    "--format",
                    output_format,
                    "A.java",
                ],
                data=catalogue_data,
                rules=rules,
                out=out,
                err=err,
            )
        shown = (("output", out.getvalue()), ("error", err.getvalue()))
        found.extend(
            f"{output_format} {name}, exit {code}"
            for name, text in shown
            if MARKER in text or NAME in text
        )
    return found


def _fake_catalogue() -> catalogue.Catalogue:
    return catalogue.Catalogue(
        {
            "standard": {"name": "Java standard", "version": 1},
            "constitutionVersion": 1,
            "principles": [{"id": "P1", "name": "One"}],
            "rules": [
                {
                    "id": "JAV-FAKE-001",
                    "family": "FAKE",
                    "stage": 3,
                    "principles": ["P1"],
                    "text": "t",
                    "why": "w",
                    "fix": "f",
                    "profiles": ["A", "L", "T"],
                }
            ],
        }
    )


class NothingIsPrintedBack(unittest.TestCase):
    def setUp(self):
        self.data = catalogue.Catalogue.load()
        self.rules = registry.all_rules()

    def test_no_snippet_leaks_in_any_profile_or_format(self):
        for name, snippet in SNIPPETS.items():
            for profile in PROFILES:
                with self.subTest(snippet=name, profile=profile):
                    found = leaks(
                        _written(snippet, profile), self.rules, self.data
                    )
                    self.assertEqual(found, [])

    def test_a_file_with_no_declaration_does_not_leak(self):
        for name, snippet in SNIPPETS.items():
            with self.subTest(snippet=name):
                found = leaks(snippet.encode("utf-8"), self.rules, self.data)
                self.assertEqual(found, [])

    def test_a_file_that_is_not_text_does_not_leak(self):
        data = _written(SNIPPETS["a string"], "application")
        found = leaks(data + b"\xff\xfe", self.rules, self.data)
        self.assertEqual(found, [])

    def test_every_file_added_by_a_rule_does_not_leak(self):
        for path in sorted(FOLDER.glob(f"*{SUFFIX}")):
            data = path.read_bytes()
            with self.subTest(sample=path.name):
                self.assertTrue(
                    MARKER.encode("utf-8") in data
                    or NAME.encode("utf-8") in data
                )
                self.assertEqual(leaks(data, self.rules, self.data), [])


class TheFrameworkFindsALeak(unittest.TestCase):
    """The check must catch a rule that prints a value."""

    def test_a_rule_that_quotes_a_value_is_caught(self):
        class Quotes(base.Rule):
            rule_id = "JAV-FAKE-001"
            states = ("parsed", "newer", "not-parsed", "not-utf8")

            def check_source(self, source):
                text = source.lines[1]
                return base.Outcome(True, (base.Finding(2, 1, text),))

        found = leaks(
            _written(SNIPPETS["a string"], "application"),
            [Quotes()],
            _fake_catalogue(),
        )
        self.assertEqual(found, ["text output, exit 1", "json output, exit 1"])

    def test_a_rule_that_raises_with_a_value_is_not_printed(self):
        class Raises(base.Rule):
            rule_id = "JAV-FAKE-001"

            def check_source(self, source):
                raise ValueError(source.text)

        found = leaks(
            _written(SNIPPETS["a string"], "application"),
            [Raises()],
            _fake_catalogue(),
        )
        self.assertEqual(found, [])

    def test_the_marker_is_in_every_snippet(self):
        for name, snippet in SNIPPETS.items():
            with self.subTest(snippet=name):
                self.assertTrue(MARKER in snippet or NAME in snippet)

    def test_the_marker_is_in_an_identifier_a_string_and_a_comment(self):
        self.assertIn(NAME, SNIPPETS["a field name"])
        self.assertIn(MARKER, SNIPPETS["a string"])
        self.assertIn(MARKER, SNIPPETS["a line comment"])
