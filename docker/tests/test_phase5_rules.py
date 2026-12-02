# python-kind: test
"""PKG, COPY and LAYER (P5-1 to P5-4).

Positions, details, applicability and the edges of each tool's command
line. The golden samples prove each clause. These prove where a finding
is, what it says, and what is left alone.
"""
import unittest

from dockerfilecheck import shellfacts
from dockerfilecheck.parser.parser import parse
from dockerfilecheck.rules.copying import (
    Copy001,
    Copy002,
    Copy003,
    Layer001,
    installs_dependencies,
)
from dockerfilecheck.rules.packages import (
    Pkg001,
    Pkg002,
    Pkg003,
    Pkg004,
    Pkg005,
    Pkg006,
    Pkg007,
)
from dockerfilecheck.sources import SourceFile, parsed


def _found(rule, text):
    raw = text.encode()
    tree, error = parsed(raw)
    outcome = rule().check(SourceFile("a.Dockerfile", raw, tree, error))
    return outcome.applicable, [
        (finding.line, finding.column, finding.detail)
        for finding in outcome.findings
    ]


def _run(command):
    return "FROM a:1\nRUN " + command + "\n"


class TheAptRules(unittest.TestCase):
    def test_a_finding_is_at_the_command_not_the_run(self):
        self.assertEqual(
            _found(Pkg001, _run("apt-get update && apt-get install -y curl")),
            (
                True,
                [(2, 23, "apt-get install has no --no-install-recommends")],
            ),
        )

    def test_a_run_without_apt_get_install_is_not_applicable(self):
        for rule in (Pkg001, Pkg002):
            self.assertEqual(
                _found(rule, _run("echo hi && apt-get update")), (False, [])
            )
        self.assertEqual(
            _found(Pkg003, _run("apt-get install -y curl")), (False, [])
        )

    def test_the_exec_form_is_judged_too(self):
        self.assertEqual(
            _found(Pkg001, _run('["apt-get", "install", "-y", "curl"]'))[1][0][
                2
            ],
            "apt-get install has no --no-install-recommends",
        )

    def test_a_directory_named_install_in_another_tool_is_not_apt(self):
        self.assertEqual(_found(Pkg001, _run("make install")), (False, []))

    def test_pkg_002_names_the_directory_never_a_package(self):
        self.assertEqual(
            _found(
                Pkg002,
                _run("apt-get install -y --no-install-recommends secretpkg"),
            )[1][0][2],
            "this RUN runs apt-get install and does not remove "
            "/var/lib/apt/lists",
        )

    def test_pkg_003_reports_the_update_that_stands_alone(self):
        self.assertEqual(
            _found(
                Pkg003,
                "FROM a:1\nRUN apt-get update\nRUN apt-get install -y x\n",
            ),
            (
                True,
                [
                    (
                        2,
                        5,
                        "apt-get update is not in the same RUN as an apt-get "
                        "install",
                    )
                ],
            ),
        )


class ThePipRule(unittest.TestCase):
    def test_a_finding_names_the_command_never_the_package(self):
        self.assertEqual(
            _found(Pkg004, _run("pip install --no-cache-dir hunter2-package")),
            (
                True,
                [
                    (
                        2,
                        5,
                        "pip install names a package that is not pinned with "
                        "==",
                    )
                ],
            ),
        )

    def test_option_values_and_paths_are_not_packages(self):
        for command in (
            "pip install -r r.txt -c c.txt",
            "pip install --index-url https://x/simple pkg==1",
            "pip install ./local",
            "pip install /wheels/x.whl",
            "pip install -e .",
            "pip install --upgrade",
        ):
            with self.subTest(command=command):
                self.assertEqual(_found(Pkg004, _run(command))[1], [])

    def test_a_pip_command_that_is_not_install_is_not_applicable(self):
        self.assertEqual(_found(Pkg004, _run("pip freeze")), (False, []))

    def test_pip3_is_pip(self):
        self.assertEqual(len(_found(Pkg004, _run("pip3 install flask"))[1]), 1)

    def test_one_finding_for_one_command_however_many_packages(self):
        self.assertEqual(len(_found(Pkg004, _run("pip install a b c"))[1]), 1)


class TheOtherPackageRules(unittest.TestCase):
    def test_npm_ci_install_and_i(self):
        self.assertEqual(_found(Pkg005, _run("npm ci")), (True, []))
        self.assertEqual(
            _found(Pkg005, _run("npm install")),
            (True, [(2, 5, "npm install is used, not npm ci")]),
        )
        self.assertEqual(_found(Pkg005, _run("npm run build")), (False, []))

    def test_apk_add(self):
        self.assertEqual(
            _found(Pkg006, _run("apk add git")),
            (True, [(2, 5, "apk add has no --no-cache")]),
        )
        self.assertEqual(_found(Pkg006, _run("apk info")), (False, []))

    def test_go_install_versions_and_paths(self):
        self.assertEqual(
            _found(Pkg007, _run("go install example.com/x@upgrade"))[1][0][2],
            "go install names no version, or latest",
        )
        self.assertEqual(
            _found(
                Pkg007,
                _run("go install example.com/x@v1.2.3 example.com/y@latest"),
            )[1][0][2],
            "go install names no version, or latest",
        )
        self.assertEqual(
            _found(Pkg007, _run("go install /abs/path")), (True, [])
        )
        self.assertEqual(_found(Pkg007, _run("go build ./...")), (False, []))

    def test_go_get_is_reported_at_the_command(self):
        self.assertEqual(
            _found(Pkg007, _run("go get example.com/x")),
            (True, [(2, 5, "go get is used in a build")]),
        )


class TheCopyRules(unittest.TestCase):
    def test_add_is_reported_at_the_keyword(self):
        self.assertEqual(
            _found(Copy001, "FROM a:1\nADD x.txt /\n"),
            (
                True,
                [
                    (
                        2,
                        1,
                        "ADD is used for something other than a local archive",
                    )
                ],
            ),
        )

    def test_the_json_form_of_add_is_judged(self):
        self.assertEqual(
            _found(Copy001, 'FROM a:1\nADD ["a b.tar", "/x"]\n'), (True, [])
        )
        self.assertEqual(
            _found(Copy002, 'FROM a:1\nADD ["https://x/y", "/x"]\n')[1][0][2],
            "ADD fetches a URL",
        )

    def test_a_copy_or_a_file_without_add_is_not_applicable(self):
        for rule in (Copy001, Copy002):
            self.assertEqual(_found(rule, "FROM a:1\nCOPY x /\n"), (False, []))

    def test_an_add_with_only_urls_is_not_copy_001s(self):
        self.assertEqual(
            _found(Copy001, "FROM a:1\nADD https://x/y /z\n"), (True, [])
        )

    def test_the_url_is_never_quoted(self):
        self.assertNotIn(
            "user:pass",
            repr(_found(Copy002, "FROM a:1\nADD https://user:pass@x/y /z\n")),
        )

    def test_copy_003_judges_only_the_final_stage_and_names_the_fact(self):
        text = "FROM a:1 AS b\nCOPY . .\nFROM a:1\nCOPY . /app\n"
        self.assertEqual(
            _found(Copy003, text),
            (True, [(4, 1, "the final stage copies the whole build context")]),
        )

    def test_copy_003_is_not_applicable_without_a_copy(self):
        self.assertEqual(_found(Copy003, "FROM a:1\nRUN x\n"), (False, []))


class TheLayerRule(unittest.TestCase):
    def test_the_finding_is_at_the_whole_copy(self):
        self.assertEqual(
            _found(Layer001, "FROM a:1\nCOPY . .\nRUN npm ci\n"),
            (
                True,
                [
                    (
                        2,
                        1,
                        "the whole build context is copied before "
                        "dependencies are installed",
                    )
                ],
            ),
        )

    def test_one_finding_for_a_stage_however_many_installs(self):
        self.assertEqual(
            len(
                _found(
                    Layer001,
                    "FROM a:1\nCOPY . .\nRUN npm ci\n"
                    "RUN pip install -r r.txt\n",
                )[1]
            ),
            1,
        )

    def test_a_stage_with_neither_is_not_applicable(self):
        self.assertEqual(_found(Layer001, "FROM a:1\nRUN make\n"), (False, []))

    def test_an_install_alone_is_applicable_and_passes(self):
        self.assertEqual(
            _found(Layer001, "FROM a:1\nRUN npm ci\n"), (True, [])
        )

    def test_what_counts_as_installing_dependencies(self):
        yes = [
            "pip install -r r.txt",
            "pip install --requirement r.txt",
            "pip install flask",
            "npm ci",
            "npm install",
            "npm i",
            "yarn install",
            "bundle install",
            "go mod download",
            "cargo fetch",
            "mvn dependency:go-offline",
            "mvn -B dependency:resolve",
        ]
        no = [
            "pip install .",
            "pip install -e ./pkg",
            "pip freeze",
            "npm run build",
            "go build ./...",
            "cargo build",
            "mvn package",
            "make",
            "go mod tidy",
            "yarn build",
        ]
        for command in yes:
            with self.subTest(command=command):
                self.assertTrue(
                    installs_dependencies(parse(_run(command)).instructions[1])
                )
        for command in no:
            with self.subTest(command=command):
                self.assertFalse(
                    installs_dependencies(parse(_run(command)).instructions[1])
                )
        self.assertFalse(
            installs_dependencies(
                parse("FROM a:1\nCOPY x y\n").instructions[1]
            )
        )


class TheShellFactsForPackages(unittest.TestCase):
    def command(self, text):
        return shellfacts.commands(parse(_run(text)).instructions[1])[0]

    def test_call_splits_the_program_and_normalises_pip(self):
        self.assertEqual(
            shellfacts.call(self.command("FOO=1 /usr/bin/pip3 install x")),
            ("pip", ("install", "x")),
        )
        self.assertEqual(
            shellfacts.call(self.command("python3 -m pip install x")),
            ("pip", ("install", "x")),
        )
        self.assertEqual(
            shellfacts.call(self.command("python3 app.py")),
            ("python3", ("app.py",)),
        )

    def test_a_command_of_only_assignments_has_no_program(self):
        self.assertEqual(shellfacts.call(self.command("A=1")), ("", ()))

    def test_operands(self):
        self.assertEqual(
            shellfacts.operands(("-x", "a", "--y=1", "-o", "v", "b"), ("-o",)),
            ["a", "b"],
        )
