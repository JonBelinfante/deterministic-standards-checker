# python-kind: test
"""Each ban fails the architecture test, and each rule row holds.

The bans on imports, calls, attributes and methods, and what a rule
family may import, are tried on small packages written for the purpose,
through the same function that the architecture test runs on the
checker (design 4.5, Markdown decision 001).
"""

import unittest

from tests import test_architecture


def _found(path: str, text: str) -> list[str]:
    return test_architecture.problems_in({path: text})


class TheBannedCalls(unittest.TestCase):
    def test_each_banned_call_is_refused(self):
        for call in (
            "eval('1')",
            "exec('1')",
            "compile('1', 'x', 'exec')",
            "__import__('os')",
            "float('1')",
            "globals()",
            "locals()",
            "vars()",
            "breakpoint()",
            "input()",
        ):
            name = call.split("(")[0]
            with self.subTest(call=call):
                self.assertEqual(
                    _found("exits.py", f"x = {call}\n"),
                    [f"exits calls {name}"],
                )

    def test_a_method_with_the_name_of_a_banned_call_is_not_one(self):
        self.assertEqual(_found("exits.py", "x = y.eval()\n"), [])

    def test_each_banned_attribute_is_refused(self):
        for name in ("system", "popen", "environ", "getenv", "gethostname"):
            with self.subTest(name=name):
                self.assertEqual(
                    _found("exits.py", f"x = y.{name}\n"),
                    [f"exits uses {name}"],
                )

    def test_a_float_is_refused(self):
        self.assertEqual(
            _found("exits.py", "x = 1.5\n"), ["exits has a float"]
        )

    def test_a_whole_number_is_not_a_float(self):
        self.assertEqual(_found("exits.py", "x = 15\n"), [])


class TheFiles(unittest.TestCase):
    USES = (
        ("x = open('f')\n", "open"),
        ("x = y.open()\n", "open"),
        ("x = y.read_text()\n", "read_text"),
        ("x = y.read_bytes()\n", "read_bytes"),
        ("y.write_text('a')\n", "write_text"),
        ("y.write_bytes(b'a')\n", "write_bytes"),
        ("x = y.get_data('p', 'f')\n", "get_data"),
        ("x = map(open, y)\n", "open"),
    )

    def test_a_file_is_not_read_or_written_outside_the_input_modules(self):
        for text, name in self.USES:
            for module in ("cli", "verdict", "outline"):
                with self.subTest(text=text, module=module):
                    self.assertEqual(
                        _found(f"{module}.py", text),
                        [f"{module} reads or writes a file with {name}"],
                    )

    def test_the_two_input_modules_read_and_write_files(self):
        for text, _ in self.USES:
            for module in ("sources", "catalogue"):
                with self.subTest(text=text, module=module):
                    self.assertEqual(_found(f"{module}.py", text), [])

    def test_writing_to_a_stream_is_not_writing_a_file(self):
        self.assertEqual(_found("cli.py", "out.write('a')\n"), [])


class TheClock(unittest.TestCase):
    NAMES = (
        "monotonic", "monotonic_ns", "perf_counter", "perf_counter_ns",
        "time_ns",
    )

    def test_the_deadline_reads_the_clock(self):
        for name in self.NAMES:
            with self.subTest(name=name):
                self.assertEqual(
                    _found("deadline.py", f"x = y.{name}()\n"), []
                )

    def test_no_other_module_reads_a_clock(self):
        for name in self.NAMES:
            with self.subTest(name=name):
                self.assertEqual(
                    _found("orchestrator.py", f"x = y.{name}()\n"),
                    [f"orchestrator uses {name}, a clock"],
                )


class ThePatterns(unittest.TestCase):
    def test_re_outside_the_parser_is_refused(self):
        for path, module in (
            ("sources.py", "sources"),
            ("standard.py", "standard"),
            ("outline.py", "outline"),
            ("rules/body.py", "rules.body"),
            ("cli.py", "cli"),
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    _found(path, "import re\n"), [f"{module} imports re"]
                )

    def test_a_pattern_compiled_with_the_ascii_flag_is_allowed(self):
        for flags in (
            "re.ASCII",
            "re.ASCII | re.VERBOSE",
            "re.VERBOSE | re.ASCII",
            "re.DOTALL | re.ASCII | re.VERBOSE",
            "flags=re.ASCII",
        ):
            text = f"import re\nx = re.compile('a', {flags})\n"
            with self.subTest(flags=flags):
                self.assertEqual(_found("syntax/atx.py", text), [])

    def test_a_pattern_compiled_without_the_ascii_flag_is_refused(self):
        for arguments in (
            "'a'",
            "'a', re.DOTALL",
            "'a', re.DOTALL | re.VERBOSE",
            "'a', flags=re.VERBOSE",
            "'a', 0",
            "'a', flags",
        ):
            text = f"import re\nx = re.compile({arguments})\n"
            with self.subTest(arguments=arguments):
                self.assertEqual(
                    _found("syntax/atx.py", text),
                    ["syntax.atx calls re.compile without re.ASCII"],
                )

    def test_a_function_of_re_that_takes_a_pattern_as_text_is_refused(self):
        for name in (
            "match", "search", "fullmatch", "sub", "findall", "finditer"
        ):
            text = f"import re\nx = re.{name}('a', y)\n"
            with self.subTest(name=name):
                self.assertEqual(
                    _found("syntax/atx.py", text),
                    [f"syntax.atx uses re.{name}"],
                )

    def test_a_compiled_pattern_and_its_types_are_allowed(self):
        text = (
            "import re\n"
            "def end(step: re.Pattern[str], text: str) -> re.Match[str]:\n"
            "    return step.match(text)\n"
        )
        self.assertEqual(_found("syntax/scan.py", text), [])

    def test_re_under_another_name_is_refused(self):
        self.assertEqual(
            _found("syntax/atx.py", "import re as patterns\n"),
            ["syntax.atx imports re under another name"],
        )

    def test_a_name_taken_out_of_re_is_refused(self):
        self.assertEqual(
            _found("syntax/atx.py", "from re import compile as make\n"),
            ["syntax.atx imports names out of re"],
        )


class TheStringMethods(unittest.TestCase):
    def test_each_method_that_reads_unicode_data_is_refused(self):
        for name in (
            "splitlines",
            "casefold",
            "lower",
            "upper",
            "isspace",
            "isalpha",
            "isalnum",
            "isdigit",
            "isdecimal",
            "isnumeric",
            "isprintable",
            "title",
            "swapcase",
            "capitalize",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    _found("standard.py", f"x = y.{name}()\n"),
                    [f"standard calls {name}"],
                )

    def test_splitting_or_stripping_with_no_argument_is_refused(self):
        for name in ("split", "strip", "lstrip", "rstrip"):
            with self.subTest(name=name):
                self.assertEqual(
                    _found("standard.py", f"x = y.{name}()\n"),
                    [f"standard calls {name} with no argument"],
                )

    def test_an_argument_that_is_none_is_no_argument(self):
        for call, name in (
            ("y.split(None)", "split"),
            ("y.split(None, 1)", "split"),
            ("y.split(maxsplit=1)", "split"),
            ("y.split(sep=None)", "split"),
            ("y.strip(chars=None)", "strip"),
            ("str.split(y)", "split"),
            ("str.strip(y)", "strip"),
        ):
            with self.subTest(call=call):
                self.assertEqual(
                    _found("standard.py", f"x = {call}\n"),
                    [f"standard calls {name} with no argument"],
                )

    def test_splitting_or_stripping_on_named_characters_is_allowed(self):
        for call in (
            r'y.split("\n")',
            'y.split(sep="|")',
            r'y.strip(" \t")',
            r'y.lstrip(" ")',
            r'y.rstrip(chars=" ")',
            'str.split(y, "|")',
        ):
            with self.subTest(call=call):
                self.assertEqual(_found("standard.py", f"x = {call}\n"), [])

    def test_a_banned_method_handed_to_a_call_is_refused(self):
        for name in ("lower", "splitlines", "strip"):
            with self.subTest(name=name):
                self.assertEqual(
                    _found("standard.py", f"x = map(str.{name}, y)\n"),
                    [f"standard passes str.{name}"],
                )

    def test_a_field_with_the_name_of_a_method_is_allowed(self):
        self.assertEqual(_found("rules/body.py", "x = node.title\n"), [])

    def test_every_module_that_reads_a_files_text_is_held_to_this(self):
        for path, module in (
            ("syntax/atx.py", "syntax.atx"),
            ("sources.py", "sources"),
            ("standard.py", "standard"),
            ("outline.py", "outline"),
            ("rules/base.py", "rules.base"),
            ("rules/body.py", "rules.body"),
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    _found(path, "x = y.lower()\n"), [f"{module} calls lower"]
                )

    def test_the_modules_that_read_only_the_checkers_own_data_are_not(self):
        for path in ("catalogue.py", "verdict.py", "cli.py"):
            with self.subTest(path=path):
                self.assertEqual(
                    _found(path, "x = y.strip()\nz = y.lower()\n"), []
                )


class TheRuleFamilies(unittest.TestCase):
    def test_a_rule_may_use_the_base_the_file_the_tree_and_the_facts(self):
        text = (
            "from typing import override\n"
            "from markdowncheck import outline, standard\n"
            "from markdowncheck.rules import base\n"
            "from markdowncheck.sources import Source\n"
            "from markdowncheck.syntax import ascii as chars, tree\n"
        )
        files = {
            "outline.py": "",
            "standard.py": "",
            "sources.py": "",
            "rules/base.py": "",
            "syntax/ascii.py": "",
            "syntax/tree.py": "",
            "rules/body.py": text,
        }
        self.assertEqual(test_architecture.problems_in(files), [])

    def test_a_rule_may_not_import_another_rule(self):
        files = {
            "rules/files.py": "",
            "rules/body.py": "from markdowncheck.rules import files\n",
        }
        self.assertEqual(
            test_architecture.problems_in(files),
            ["rules.body imports markdowncheck.rules.files"],
        )

    def test_a_rule_may_not_import_the_catalogue_or_a_runner(self):
        for name in (
            "catalogue", "deadline", "cli", "orchestrator", "verdict"
        ):
            files = {
                f"{name}.py": "",
                "rules/body.py": f"from markdowncheck import {name}\n",
            }
            with self.subTest(name=name):
                self.assertEqual(
                    test_architecture.problems_in(files),
                    [f"rules.body imports markdowncheck.{name}"],
                )

    def test_the_registry_may_import_the_base_and_every_family(self):
        files = {
            "rules/base.py": "",
            "rules/body.py": "",
            "rules/registry.py": (
                "from markdowncheck.rules import base, body\n"
            ),
        }
        self.assertEqual(test_architecture.problems_in(files), [])

    def test_the_registry_may_not_import_a_shared_fact(self):
        files = {
            "outline.py": "",
            "rules/registry.py": "from markdowncheck import outline\n",
        }
        self.assertEqual(
            test_architecture.problems_in(files),
            ["rules.registry imports markdowncheck.outline"],
        )


class TheBannedImports(unittest.TestCase):
    def test_each_banned_import_is_refused(self):
        for name in (
            "subprocess",
            "socket",
            "importlib",
            "runpy",
            "urllib",
            "http",
            "html",
            "unicodedata",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    _found("standard.py", f"import {name}\n"),
                    [f"standard imports {name}, which is banned"],
                )

    def test_a_name_or_a_part_of_a_banned_import_is_refused(self):
        for text, name in (
            ("from html import unescape\n", "html"),
            ("import urllib.parse\n", "urllib"),
            ("from http.client import HTTPConnection\n", "http"),
            ("from importlib import resources\n", "importlib"),
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    _found("cli.py", text),
                    [f"cli imports {name}, which is banned"],
                )


class TheClockImports(unittest.TestCase):
    def test_the_deadline_may_import_time(self):
        self.assertEqual(_found("deadline.py", "import time\n"), [])

    def test_no_other_module_imports_a_clock(self):
        for name in ("time", "datetime", "timeit"):
            for module in ("sources", "cli", "orchestrator"):
                with self.subTest(name=name, module=module):
                    self.assertEqual(
                        _found(f"{module}.py", f"import {name}\n"),
                        [f"{module} imports {name}, a clock"],
                    )


class TheRuleImportsOfThePackage(unittest.TestCase):
    def test_a_rule_may_bring_in_the_standard_or_the_outline(self):
        for name in ("standard", "outline"):
            with self.subTest(name=name):
                files = {
                    f"{name}.py": "",
                    "rules/body.py": f"from markdowncheck import {name}\n",
                }
                runners = test_architecture.runner_imports_in(files)
                self.assertEqual(runners, [])
                self.assertEqual(test_architecture.problems_in(files), [])

    def test_a_rule_may_not_bring_in_what_runs_the_checker(self):
        for name in test_architecture.RUNNERS:
            with self.subTest(name=name):
                files = {
                    f"{name}.py": "",
                    "rules/body.py": f"from markdowncheck import {name}\n",
                }
                self.assertEqual(
                    test_architecture.runner_imports_in(files),
                    [f"markdowncheck.{name}"],
                )

    def test_a_runner_is_judged_the_same_from_inside_its_module(self):
        files = {
            "cli.py": "",
            "rules/body.py": "from markdowncheck.cli import main\n",
        }
        self.assertEqual(
            test_architecture.runner_imports_in(files), ["markdowncheck.cli"]
        )

    def test_a_runner_is_judged_the_same_for_a_plain_import(self):
        files = {
            "orchestrator.py": "",
            "rules/body.py": "import markdowncheck.orchestrator\n",
        }
        self.assertEqual(
            test_architecture.runner_imports_in(files),
            ["markdowncheck.orchestrator"],
        )

    def test_the_package_itself_is_not_a_runner(self):
        files = {"rules/body.py": "from markdowncheck import anything\n"}
        self.assertEqual(test_architecture.runner_imports_in(files), [])

    def test_each_name_of_one_statement_is_judged(self):
        files = {
            "cli.py": "",
            "standard.py": "",
            "rules/body.py": "from markdowncheck import standard, cli\n",
        }
        self.assertEqual(
            test_architecture.runner_imports_in(files), ["markdowncheck.cli"]
        )
