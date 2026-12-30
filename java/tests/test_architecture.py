# python-kind: test
"""What may import what, and what the package may never call (C-6).

Design 4.5 of the solution design holds the layering as a table: see
`tests/architecture_table.py`. A module that is not in the table fails,
and so does an import that is not in its row. The package also fails on
the banned calls, attributes and imports of 4.5, and, in the modules
that read a file's text, on the string methods that read Unicode data
(Java decision 013).
"""

import unittest

from tests.test_architecture_checks import (
    covered,
    is_family,
    reads_text,
    sources,
    violations,
)
from tests.test_architecture_table import (
    BARE_METHODS,
    CHECKER,
    FACTS,
    FAMILY_CHECKER,
    FILE_MODULES,
    FOUNDATION,
    HASH_MODULES,
    STDLIB,
    SYNTAX,
    UNICODE_METHODS,
)


class ThePackage(unittest.TestCase):
    def test_no_module_breaks_the_layering_or_a_ban(self):
        for name, source in sources().items():
            with self.subTest(module=name):
                self.assertEqual(violations(name, source), [])

    def test_the_table_has_no_row_for_a_module_that_is_gone(self):
        names = set(sources())
        for table in (CHECKER, STDLIB):
            for name in table:
                with self.subTest(module=name):
                    self.assertIn(name, names)

    def test_every_module_has_a_row_in_both_tables(self):
        for name in sources():
            if not is_family(name):
                with self.subTest(module=name):
                    self.assertIn(name, CHECKER)
                    self.assertIn(name, STDLIB)

    def test_the_table_keeps_the_syntax_package_apart(self):
        for name, allowed in CHECKER.items():
            if name.startswith("syntax/"):
                with self.subTest(module=name):
                    self.assertEqual(allowed, SYNTAX)

    def test_only_the_modules_of_the_design_read_a_file(self):
        self.assertEqual(FILE_MODULES, ("sources.py", "catalogue.py"))


    def test_only_the_catalogue_and_the_trail_import_hashlib(self):
        found = {name for name, used in STDLIB.items() if "hashlib" in used}
        self.assertEqual(found, set(HASH_MODULES))

    def test_the_trail_imports_only_the_verdict(self):
        self.assertEqual(CHECKER["trail.py"], ("verdict",))

    def test_only_the_cli_imports_the_trail(self):
        for name, allowed in CHECKER.items():
            if name not in ("cli.py", "trail.py"):
                with self.subTest(module=name):
                    self.assertFalse(covered("trail", allowed))


class TheLayers(unittest.TestCase):
    def test_the_foundation_imports_nothing_outside_itself(self):
        for name in (
            "standard.py",
            "standard_verbs.py",
            "exits.py",
            "version.py",
        ):
            self.assertEqual(CHECKER[name], ())

    def test_the_facts_import_only_the_foundation_and_each_other(self):
        for fact in FACTS:
            allowed = set(CHECKER[f"{fact}.py"])
            self.assertLessEqual(allowed, set(FOUNDATION) | set(FACTS))

    def test_a_rule_module_may_not_import_what_runs_the_checker(self):
        for runner in ("cli", "orchestrator", "verdict", "rules.registry"):
            self.assertFalse(covered(runner, FAMILY_CHECKER))

    def test_the_facts_may_not_import_a_rule(self):
        for fact in FACTS:
            self.assertFalse(covered("rules.base", CHECKER[f"{fact}.py"]))

    def test_only_the_cli_composes_the_run(self):
        for name, allowed in CHECKER.items():
            if name not in ("cli.py", "__main__.py"):
                with self.subTest(module=name):
                    self.assertFalse(covered("cli", allowed))


IMPORT_CASES = {
    "an unknown module": ("brand_new.py", b"x = 1\n"),
    "a module in an unknown folder": ("other/x.py", b"x = 1\n"),
    "the parser importing the standard": (
        "syntax/tree_base.py",
        b"from javacheck import standard\n",
    ),
    "the parser importing a fact": (
        "syntax/tree_base.py",
        b"from javacheck.nodes import walk\n",
    ),
    "a fact importing a rule": (
        "nodes.py",
        b"from javacheck.rules import base\n",
    ),
    "a fact importing the cli": ("names.py", b"from javacheck import cli\n"),
    "a rule importing another rule": (
        "rules/doc.py",
        b"from javacheck.rules import naming\n",
    ),
    "a rule importing the cli": (
        "rules/doc.py",
        b"from javacheck import cli\n",
    ),
    "a rule importing the registry": (
        "rules/doc.py",
        b"from javacheck.rules import registry\n",
    ),
    "a rule importing the orchestrator": (
        "rules/doc.py",
        b"import javacheck.orchestrator\n",
    ),
    "the foundation importing a fact": (
        "standard.py",
        b"from javacheck import nodes\n",
    ),
    "the base importing the orchestrator": (
        "rules/base.py",
        b"from javacheck import orchestrator\n",
    ),
    "a rule importing the trail": (
        "rules/doc.py",
        b"from javacheck import trail\n",
    ),
    "the trail importing the catalogue": (
        "trail.py",
        b"from javacheck import catalogue\n",
    ),
    "the verdict importing the trail": (
        "verdict.py",
        b"from javacheck import trail\n",
    ),
    "a fact importing hashlib": ("names.py", b"import hashlib\n"),
    "the verdict importing hashlib": ("verdict.py", b"import hashlib\n"),
    "the trail opening a file": ("trail.py", b"open('x', 'wb')\n"),
    "a relative import": ("names.py", b"from . import ascii\n"),
    "a library outside the standard library": (
        "names.py",
        b"import requests\n",
    ),
    "a standard library module not in the row": ("names.py", b"import json\n"),
    "a standard library module in a rule": ("rules/doc.py", b"import json\n"),
}

BAN_CASES = {
    "eval": ("names.py", b"eval('1')\n"),
    "exec": ("names.py", b"exec('x')\n"),
    "compile": ("names.py", b"compile('x', 'f', 'exec')\n"),
    "__import__": ("names.py", b"__import__('os')\n"),
    "float call": ("names.py", b"float('1')\n"),
    "float annotation": ("names.py", b"def f(x: float): pass\n"),
    "float literal": ("names.py", b"x = 1.5\n"),
    "globals": ("names.py", b"globals()\n"),
    "locals": ("names.py", b"locals()\n"),
    "vars": ("names.py", b"vars(x)\n"),
    "breakpoint": ("names.py", b"breakpoint()\n"),
    "input": ("names.py", b"input()\n"),
    "system": ("cli.py", b"import sys\nsys.system('x')\n"),
    "popen": ("cli.py", b"import sys\nsys.popen('x')\n"),
    "environ": ("cli.py", b"import sys\nsys.environ\n"),
    "getenv": ("cli.py", b"import sys\nsys.getenv('x')\n"),
    "gethostname": ("cli.py", b"import sys\nsys.gethostname()\n"),
    "setrecursionlimit": ("cli.py", b"import sys\nsys.setrecursionlimit(9)\n"),
    "subprocess": ("cli.py", b"import subprocess\n"),
    "socket": ("cli.py", b"import socket\n"),
    "importlib": ("cli.py", b"import importlib\n"),
    "importlib.util": ("cli.py", b"import importlib.util\n"),
    "runpy": ("cli.py", b"import runpy\n"),
    "urllib": ("cli.py", b"import urllib.request\n"),
    "http": ("cli.py", b"from http import client\n"),
    "ast": ("cli.py", b"import ast\n"),
    "tokenize": ("cli.py", b"import tokenize\n"),
    "symtable": ("cli.py", b"import symtable\n"),
    "unicodedata": ("syntax/tree_base.py", b"import unicodedata\n"),
    "unicodedata in a fact": ("names.py", b"import unicodedata\n"),
    "locale": ("cli.py", b"import locale\n"),
    "re outside syntax": ("names.py", b"import re\n"),
    "re in a rule": ("rules/doc.py", b"import re\n"),
    "re imported from": ("cli.py", b"from re import compile\n"),
    "re.compile without ASCII": (
        "syntax/lexer.py",
        b"import re\nre.compile('x')\n",
    ),
    "re.match without ASCII": (
        "syntax/lexer.py",
        b"import re\nre.match('x', 'y', re.I)\n",
    ),
    "re.sub with another flag": (
        "syntax/lexer.py",
        b"import re\nre.sub('x', 'y', 'z', flags=re.M)\n",
    ),
    "a clock outside deadline": ("cli.py", b"import time\n"),
    "a date outside deadline": ("cli.py", b"import datetime\n"),
    "a clock call": ("cli.py", b"import sys\nsys.monotonic()\n"),
    "a read outside sources": ("names.py", b"open('x')\n"),
    "a path read": ("cli.py", b"p.read_bytes()\n"),
    "a path text read": ("config.py", b"p.read_text()\n"),
    "a path write": ("cli.py", b"p.write_text('x')\n"),
    "a path byte write": ("verdict.py", b"p.write_bytes(b'x')\n"),
    "a path open": ("verdict.py", b"p.open()\n"),
}

TEXT_PATHS = ("syntax/lexer.py", "sources.py", "standard.py", "rules/doc.py")


def _cases(names, template) -> dict[str, tuple[str, bytes]]:
    found = {}
    for name in sorted(names):
        for path in TEXT_PATHS:
            found[f"{path} {name}"] = (path, template.format(name).encode())
    return found


METHOD_CASES = _cases(UNICODE_METHODS, "x.{}\n")
BARE_CASES = _cases(BARE_METHODS, "x.{}()\n")


class TheBans(unittest.TestCase):
    def _fails(self, cases):
        for label, (name, source) in cases.items():
            with self.subTest(case=label):
                self.assertNotEqual(violations(name, source), [])

    def test_a_module_or_import_outside_the_table_fails(self):
        self._fails(IMPORT_CASES)

    def test_each_banned_call_attribute_and_import_fails(self):
        self._fails(BAN_CASES)

    def test_each_unicode_method_fails_where_a_file_text_is_read(self):
        self._fails(METHOD_CASES)

    def test_a_split_or_strip_with_no_argument_fails(self):
        self._fails(BARE_CASES)

    def test_a_split_or_strip_with_none_fails(self):
        self._fails({"none": ("sources.py", b"x.strip(None)\n")})

    def test_the_unicode_methods_are_banned_in_each_text_module(self):
        for name in (
            "syntax/ascii.py",
            "syntax/decode.py",
            "sources.py",
            "standard.py",
            "rules/base.py",
            "rules/doc.py",
        ):
            with self.subTest(module=name):
                self.assertTrue(reads_text(name))


class ThePasses(unittest.TestCase):
    def test_the_unicode_methods_are_allowed_elsewhere(self):
        for name in ("catalogue.py", "cli.py", "verdict.py", "config.py"):
            with self.subTest(module=name):
                self.assertEqual(
                    violations(name, b"x.lower()\nx.strip()\n"), []
                )

    def test_a_split_or_strip_with_an_argument_passes(self):
        source = b"x.split(',')\nx.strip(' ')\nx.lstrip(chars='a')\n"
        self.assertEqual(violations("sources.py", source), [])

    def test_re_with_ascii_passes_inside_the_parser(self):
        source = b"import re\nre.compile('x', re.ASCII)\n"
        self.assertEqual(violations("syntax/lexer.py", source), [])

    def test_re_with_ascii_among_other_flags_passes(self):
        source = b"import re\nre.compile('x', re.ASCII | re.M)\n"
        self.assertEqual(violations("syntax/lexer.py", source), [])

    def test_a_clean_module_in_its_row_passes(self):
        source = b"from javacheck.syntax import ascii\nimport pathlib\n"
        self.assertEqual(violations("sources.py", source), [])

    def test_the_file_modules_may_read(self):
        self.assertEqual(violations("sources.py", b"p.read_bytes()\n"), [])
        self.assertEqual(violations("catalogue.py", b"open('x')\n"), [])

    def test_a_rule_module_may_import_the_base_and_the_facts(self):
        source = (
            b"from javacheck.rules import base\n"
            b"from javacheck import nodes, standard\n"
            b"from javacheck.syntax.tree_base import Node\n"
            b"import dataclasses\n"
        )
        self.assertEqual(violations("rules/doc.py", source), [])

    def test_the_deadline_may_use_the_clock(self):
        source = b"import time\ntime.monotonic()\n"
        self.assertEqual(violations("deadline.py", source), [])

    def test_the_messages_name_the_module_and_never_a_value(self):
        found = violations("names.py", b"x = 'secret'\neval('secret')\n")
        self.assertEqual(found, ["names.py:2: calls eval"])
