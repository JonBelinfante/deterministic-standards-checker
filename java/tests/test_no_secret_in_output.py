# python-kind: test
"""No value of a file is ever printed back (C-11, design 6).

A marker is written into every place where a value can sit: the text of
a string, a comment, a docstring, a default, a call, a line that does
not parse. The whole checker is run on each file, in both formats, and
the marker must not come out in standard output or standard error. A
rule task adds a file to `testdata/secret/` for each rule that sees a
value. A name is not a value: the name of a variable may be reported,
and the text of what it holds may not.
"""

import io
from pathlib import Path
import tempfile
import unittest

from javacheck import catalogue, cli
from javacheck.rules import base, registry

MARKER = "q9z7-VALUE-4411"
FOLDER = Path(__file__).resolve().parent.parent / "testdata" / "secret"
PROFILES = ("application", "library", "test")
FORMATS = ("text", "json")

SNIPPETS = {
    "assigned to a sensitive name": f'DB_PASSWORD = "{MARKER}"\n',
    "a token": f'API_TOKEN = "{MARKER}"\nSORT_KEY = "{MARKER}"\n',
    "a comment": f"x = 1  # {MARKER}\n# {MARKER}\n",
    "a docstring": f'"""{MARKER}"""\n',
    "a function docstring": f'def f():\n    """{MARKER}"""\n',
    "an f-string": f'y = 1\nx = f"{{y}} {MARKER}"\n',
    "bytes": f'x = b"{MARKER}"\n',
    "a default": f'def f(a="{MARKER}"):\n    return a\n',
    "a call": f'import subprocess\nsubprocess.run("{MARKER}", shell=True)\n',
    "an environment write": f'import os\nos.environ["K"] = "{MARKER}"\n',
    "a pattern": f'import re\nre.compile("{MARKER}(")\n',
    "a catastrophic pattern": f'import re\nre.compile("({MARKER}+)+")\n',
    "a raise": f'raise ValueError("{MARKER}")\n',
    "a print": f'print("{MARKER}")\n',
    "a log": f'import logging\nlogging.info("{MARKER} %s", 1)\n',
    "an assert": f'assert False, "{MARKER}"\n',
    "an eval": f'eval("{MARKER}")\n',
    "an open": f'open("{MARKER}")\n',
    "a repeated string": f'a = "{MARKER}"\nb = "{MARKER}"\nc = "{MARKER}"\n',
    "a long line": f'x = "{MARKER}" + "{"y" * 80}"\n',
    "a syntax error": f'x = ("{MARKER}"\ndef f(:\n',
    "a syntax error line": f"{MARKER} = = 1\n",
    "a null byte": f"x = '{MARKER}'\x00\n",
    "a newer form": f't"{MARKER} {{x}}"\n',
    "a type ignore": f"x = 1  # type: ignore[{MARKER}]\n",
    "a noqa": f"x = 1  # noqa: {MARKER}\n",
    "a type annotation": f'x: "{MARKER}" = 1\n',
    "a dictionary": f'd = {{"k": "{MARKER}", "{MARKER}": 1}}\n',
    "a join": f'",".join(["{MARKER}"])\n',
}


def _written(snippet: str, profile: str) -> bytes:
    return f"# python-kind: {profile}\n{snippet}".encode("utf-8")


def leaks(data: bytes, rules, catalogue_data) -> list[object]:
    """List the places where a secret came out.

    It also lists where the marker came out.

    Args:
        data: The data.
        rules: The rules.
        catalogue_data: The catalogue data.

    Returns:
        A description of each leak that was found.
    """
    found = []
    for output_format in FORMATS:
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.py").write_bytes(data)
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                ["check", "--root", folder, "--format", output_format,
                 "a.py"],
                data=catalogue_data, rules=rules, out=out, err=err)
        shown = (("output", out.getvalue()), ("error", err.getvalue()))
        found.extend(
            f"{output_format} {name}, exit {code}"
            for name, text in shown
            if MARKER in text
        )
    return found


class NothingIsPrintedBack(unittest.TestCase):
    def setUp(self):
        self.data = catalogue.Catalogue.load()
        self.rules = registry.all_rules()

    def test_no_snippet_leaks_in_any_profile_or_format(self):
        for name, snippet in SNIPPETS.items():
            for profile in PROFILES:
                with self.subTest(snippet=name, profile=profile):
                    found = leaks(_written(snippet, profile), self.rules,
                                  self.data)
                    self.assertEqual(found, [])

    def test_a_file_with_no_declaration_does_not_leak(self):
        for name, snippet in SNIPPETS.items():
            with self.subTest(snippet=name):
                found = leaks(snippet.encode("utf-8"), self.rules, self.data)
                self.assertEqual(found, [])

    def test_a_file_that_is_not_text_does_not_leak(self):
        data = _written(SNIPPETS["assigned to a sensitive name"], "application")
        found = leaks(data + b"\xff\xfe", self.rules, self.data)
        self.assertEqual(found, [])

    def test_every_file_added_by_a_rule_does_not_leak(self):
        for path in sorted(FOLDER.glob("*.py")):
            data = path.read_bytes()
            with self.subTest(sample=path.name):
                self.assertIn(MARKER.encode("utf-8"), data)
                self.assertEqual(leaks(data, self.rules, self.data), [])


class TheFrameworkFindsALeak(unittest.TestCase):
    """The check must catch a rule that prints a value."""

    def test_a_rule_that_quotes_a_value_is_caught(self):
        class Quotes(base.Rule):
            rule_id = "JAV-FAKE-001"
            judges_unparsed = True

            def check_source(self, source):
                text = source.text.splitlines()[1]
                return base.Outcome(True, (base.Finding(2, 1, text),))

        data = catalogue.Catalogue({
            "standard": {"name": "Java standard", "version": 1},
            "constitutionVersion": 1,
            "principles": [{"id": "P1", "name": "One"}],
            "rules": [{"id": "JAV-FAKE-001", "family": "FAKE", "stage": 3,
                       "principles": ["P1"], "text": "t", "why": "w",
                       "fix": "f", "profiles": ["A", "L", "T"]}],
        })
        found = leaks(
            _written(SNIPPETS["a print"], "application"), [Quotes()], data
        )
        self.assertEqual(found, ["text output, exit 1", "json output, exit 1"])

    def test_a_rule_that_raises_with_a_value_is_caught_in_the_error(self):
        class Raises(base.Rule):
            rule_id = "JAV-FAKE-001"

            def check_source(self, source):
                raise ValueError(source.text)

        data = catalogue.Catalogue({
            "standard": {"name": "Java standard", "version": 1},
            "constitutionVersion": 1,
            "principles": [{"id": "P1", "name": "One"}],
            "rules": [{"id": "JAV-FAKE-001", "family": "FAKE", "stage": 3,
                       "principles": ["P1"], "text": "t", "why": "w",
                       "fix": "f", "profiles": ["A", "L", "T"]}],
        })
        found = leaks(
            _written(SNIPPETS["a print"], "application"), [Raises()], data
        )
        self.assertEqual(found, [])

    def test_the_marker_is_in_every_snippet(self):
        for name, snippet in SNIPPETS.items():
            with self.subTest(snippet=name):
                self.assertIn(MARKER, snippet)
