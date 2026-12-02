# python-kind: test
"""The shared facts (phase 0b; design 4.4).

Sensitive names, references, stages, shell facts and the target.
"""
from pathlib import Path
import unittest

from dockerfilecheck import (
    images,
    sensitive,
    shellfacts,
    stages,
    standard,
    target,
)
from dockerfilecheck.catalogue import Catalogue
from dockerfilecheck.parser.parser import parse

STANDARD = (
    Path(__file__).resolve().parent.parent / "docs" / "dockerfile-standard.md"
).read_text(encoding="utf-8")


class TheHouseLists(unittest.TestCase):
    """Each list of `standard.py` appears in its source text.

    Each list of `standard.py` appears in the text it comes from: the
    rule text in `rules.json`, or, for the two lists the rules refer to
    as a definition (the sensitive words and the location endings), the
    standard's definitions (P8-6).
    """

    @staticmethod
    def text(rule_id):
        return Catalogue.load().rule(rule_id).text.lower()

    def test_every_word_of_every_list_is_in_its_rule_text(self):
        lists = {
            "STRUCT-007": [standard.WINDOWS_PREFIX],
            "RUN-004": standard.SHELL_NAMES,
            "COPY-001": standard.ARCHIVE_SUFFIXES,
            "LAYER-001": standard.MANIFESTS,
            "SEC-003": [
                "`.env`",
                "`*.pem`",
                "`*.key`",
                "`id_rsa*`",
                "`.npmrc`",
                "`.netrc`",
            ],
            "SEC-001": [standard.SECRETS_PATH],
            "MISC-003": [str(port) for port in standard.ADMIN_PORTS],
            "SEC-005": [
                standard.SECRETS_PATH,
                "`0`",
                "`1`",
                "`true`",
                "`false`",
                "`yes`",
                "`no`",
            ],
        }
        for rule_id, words in lists.items():
            for word in words:
                with self.subTest(rule=rule_id, word=word):
                    self.assertIn(word.lower(), self.text(rule_id))

    def test_the_secret_file_lists_make_up_the_names_of_sec_003(self):
        names = set(standard.SECRET_FILE_NAMES) | {
            "*" + stage for stage in standard.SECRET_FILE_SUFFIXES
        } | {prefix + "*" for prefix in standard.SECRET_FILE_PREFIXES}
        self.assertEqual(
            names, {".env", ".npmrc", ".netrc", "*.pem", "*.key", "id_rsa*"}
        )

    def test_the_command_limit_is_the_number_in_run_001(self):
        self.assertIn("at most five commands", self.text("RUN-001"))
        self.assertEqual(standard.COMMAND_LIMIT, 5)

    def test_the_ports_are_exactly_those_of_misc_003(self):
        self.assertIn("22, 23 or 3389", self.text("MISC-003"))
        self.assertEqual(standard.ADMIN_PORTS, (22, 23, 3389))

    def test_the_definitions_hold_the_sensitive_words_and_the_location_endings(
        self
    ):
        for word in standard.SENSITIVE_WORDS + standard.LOCATION_ENDINGS:
            with self.subTest(word=word):
                self.assertIn(word, STANDARD)
        self.assertEqual(len(standard.SENSITIVE_WORDS), 8)
        self.assertEqual(len(standard.LOCATION_ENDINGS), 7)

    def test_the_instruction_list_has_eighteen(self):
        self.assertEqual(len(standard.INSTRUCTIONS), 18)


class TheSensitiveNames(unittest.TestCase):
    def test_names(self):
        table = {
            "DB_PASSWORD": True,
            "api_key": True,
            "SSH_PRIVATE_KEY": True,
            "GITHUB_TOKEN": True,
            "SECRET": True,
            "AWS_CREDENTIALS": True,
            "PASSWD": True,
            "KEYCLOAK_URL": False,
            "MONKEY": False,
            "PATH": False,
            "REPO_KEY_SHA256": False,
            "TLS_KEY_PATH": False,
            "SECRET_FILE": False,
            "TOKEN_DIR": False,
            "KEY_DIGEST": False,
            "KEY_CHECKSUM": False,
            "SECRET_KEY_BASE_DUMMY": True,
            "NODE_ENV": False,
            "": False,
        }
        for name, expected in table.items():
            with self.subTest(name=name):
                self.assertEqual(sensitive.is_sensitive(name), expected)

    def test_values(self):
        table = {
            "hunter2": True,
            "$TOKEN": False,
            "${X}": False,
            "/run/secrets/x": False,
            "1": False,
            "TRUE": False,
            "": False,
            "no": False,
            "abc": True,
        }
        for value, expected in table.items():
            with self.subTest(value=value):
                self.assertEqual(sensitive.is_literal(value), expected)
        self.assertTrue(sensitive.is_secret_path("/run/secrets/pw"))
        self.assertFalse(sensitive.is_secret_path("/run/x"))


REFERENCES = [
    # text, registry, name, tag, digest, pinned
    (
        "python:3.12.4-slim-bookworm",
        None,
        "python",
        "3.12.4-slim-bookworm",
        None,
        True,
    ),
    ("python:3.12", None, "python", "3.12", None, True),
    ("ubuntu:24.04", None, "ubuntu", "24.04", None, True),
    (
        "debian:bookworm-20240612-slim",
        None,
        "debian",
        "bookworm-20240612-slim",
        None,
        True,
    ),
    ("nginx:1.27.0-alpine", None, "nginx", "1.27.0-alpine", None, True),
    ("node:20", None, "node", "20", None, False),
    ("node:20-alpine", None, "node", "20-alpine", None, False),
    ("node:latest", None, "node", "latest", None, False),
    ("node", None, "node", None, None, False),
    ("scratch", None, "scratch", None, None, False),
    (
        "gcr.io/distroless/static:nonroot",
        "gcr.io",
        "distroless/static",
        "nonroot",
        None,
        False,
    ),
    (
        "gcr.io/distroless/static-debian12:nonroot",
        "gcr.io",
        "distroless/static-debian12",
        "nonroot",
        None,
        False,
    ),
    (
        "gcr.io/distroless/static@sha256:abc",
        "gcr.io",
        "distroless/static",
        None,
        "sha256:abc",
        True,
    ),
    ("python:3.12@sha256:abc", None, "python", "3.12", "sha256:abc", True),
    ("python:slim@sha256:abc", None, "python", "slim", "sha256:abc", True),
    (
        "localhost:5000/team/app:1.2.3",
        "localhost:5000",
        "team/app",
        "1.2.3",
        None,
        True,
    ),
    ("localhost/app", "localhost", "app", None, None, False),
    (
        "registry.example.com:8443/app:2",
        "registry.example.com:8443",
        "app",
        "2",
        None,
        False,
    ),
    ("ghcr.io/org/app:v1.2.3", "ghcr.io", "org/app", "v1.2.3", None, True),
    ("library/node:20.1", None, "library/node", "20.1", None, True),
    (
        "mcr.microsoft.com/dotnet/aspnet:8.0",
        "mcr.microsoft.com",
        "dotnet/aspnet",
        "8.0",
        None,
        True,
    ),
    ("golang:1.22.5-bookworm", None, "golang", "1.22.5-bookworm", None, True),
    ("alpine:3", None, "alpine", "3", None, False),
    ("alpine:stable", None, "alpine", "stable", None, False),
    ("redis:7.2.5", None, "redis", "7.2.5", None, True),
    ("postgres:16", None, "postgres", "16", None, False),
    ("rust:1.79-slim", None, "rust", "1.79-slim", None, True),
    (
        "eclipse-temurin:21.0.3_9-jre",
        None,
        "eclipse-temurin",
        "21.0.3_9-jre",
        None,
        True,
    ),
    ("busybox:20240101", None, "busybox", "20240101", None, True),
    ("app:v1", None, "app", "v1", None, False),
    ("a/b/c:1.0", None, "a/b/c", "1.0", None, True),
]


class TheImages(unittest.TestCase):
    def test_references(self):
        self.assertGreaterEqual(len(REFERENCES), 30)
        for text, registry, name, tag, digest, pinned in REFERENCES:
            with self.subTest(reference=text):
                reference = images.parse(text)
                self.assertEqual(
                    (
                        reference.registry,
                        reference.name,
                        reference.tag,
                        reference.digest,
                    ),
                    (registry, name, tag, digest),
                )
                self.assertEqual(images.is_pinned(reference), pinned)

    def test_resolution_with_defaults(self):
        defaults = {"V": "3.12.4", "EMPTY": "", "NONE": None}
        table = [
            ("python:${V}", "python:3.12.4", True),
            ("python:$V", "python:3.12.4", True),
            ("python:${V:-1}", "python:3.12.4", True),
            ("python:${MISSING:-1.0}", "python:1.0", True),
            ("python:${MISSING-1.0}", "python:1.0", True),
            ("python:${MISSING}", "python:${MISSING}", False),
            ("python:$MISSING", "python:$MISSING", False),
            ("python:${NONE}", "python:${NONE}", False),
            ("python:${NONE:-9.9}", "python:9.9", True),
            ("x${EMPTY}y", "xy", True),
            ("plain", "plain", True),
            ("${V}:${V}", "3.12.4:3.12.4", True),
        ]
        for text, expected, complete in table:
            with self.subTest(text=text):
                self.assertEqual(
                    images.resolve(text, defaults), (expected, complete)
                )


class TheStages(unittest.TestCase):
    TEXT = (
        "ARG PY=3.12.4\nARG ONE\nARG TWO=2 THREE\nFROM python:${PY} AS Build\n"
        "ARG LOCAL=x\nWORKDIR /src\nCOPY . .\n"
        "FROM build AS test\nRUN a\nFROM scratch AS final\n"
        "COPY --from=build /a /a\nCOPY --from=0 /b /b\n"
        "COPY --from=nginx:1 /c /c\nCOPY --from=nope /d /d\nCOPY e f\n"
        "COPY --from=final /g /g\n"
    )

    def setUp(self):
        self.dockerfile = parse(self.TEXT)

    def test_global_and_stage_args(self):
        self.assertEqual(
            stages.global_args(self.dockerfile),
            {"PY": "3.12.4", "ONE": None, "TWO": "2", "THREE": None},
        )
        self.assertEqual(
            stages.stage_args(self.dockerfile.stages[0]), {"LOCAL": "x"}
        )

    def test_only_args_count_before_the_first_from(self):
        self.assertEqual(
            stages.global_args(parse("RUN x\nARG A=1\nFROM a\n")), {"A": "1"}
        )

    def test_base_stage_and_lineage(self):
        build, test, final = self.dockerfile.stages
        self.assertIsNone(stages.base_stage(self.dockerfile, build))
        self.assertIs(stages.base_stage(self.dockerfile, test), build)
        self.assertIsNone(stages.base_stage(self.dockerfile, final))
        self.assertEqual(
            [stage.name for stage in stages.lineage(self.dockerfile, test)],
            ["test", "build"],
        )

    def test_copy_sources(self):
        final = self.dockerfile.stages[2]
        kinds = [
            stages.copy_source(self.dockerfile, final, i)[0]
            for i in final.instructions
        ]
        self.assertEqual(
            kinds, ["stage", "stage", "image", "unknown", "none", "unknown"]
        )
        self.assertIs(
            stages.copy_source(self.dockerfile, final, final.instructions[0])[
                1
            ],
            self.dockerfile.stages[0],
        )
        self.assertIs(
            stages.copy_source(self.dockerfile, final, final.instructions[1])[
                1
            ],
            self.dockerfile.stages[0],
        )

    def test_workdir_set_before(self):
        build, test, _ = self.dockerfile.stages
        copy = build.instructions[2]
        self.assertTrue(
            stages.workdir_set_before(self.dockerfile, build, copy)
        )
        self.assertFalse(
            stages.workdir_set_before(
                self.dockerfile, build, build.instructions[0]
            )
        )
        self.assertTrue(
            stages.workdir_set_before(
                self.dockerfile, test, test.instructions[0]
            )
        )
        self.assertFalse(
            stages.workdir_set_before(
                self.dockerfile,
                self.dockerfile.stages[2],
                self.dockerfile.stages[2].instructions[0],
            )
        )

    def test_effective_shell(self):
        dockerfile = parse(
            'FROM a AS one\nRUN x\nSHELL ["/bin/bash", "-o", "pipefail", '
            '"-c"]\nRUN y\nFROM one AS two\nRUN z\n'
            'FROM a AS three\nRUN w\n'
        )
        one, two, three = dockerfile.stages
        self.assertEqual(
            stages.effective_shell(dockerfile, one, one.instructions[0]),
            ("/bin/sh", "-c"),
        )
        self.assertEqual(
            stages.effective_shell(dockerfile, one, one.instructions[2])[0],
            "/bin/bash",
        )
        self.assertEqual(
            stages.effective_shell(dockerfile, two, two.instructions[0])[0],
            "/bin/bash",
        )
        self.assertEqual(
            stages.effective_shell(dockerfile, three, three.instructions[0]),
            ("/bin/sh", "-c"),
        )


def _run(command):
    return parse("FROM a\nRUN " + command + "\n").stages[0].instructions[0]


class TheShellFacts(unittest.TestCase):
    def test_commands_and_programs(self):
        instruction = _run(
            "FOO=1 /usr/bin/curl -o x u && ./go build | tee log"
        )
        self.assertEqual(
            shellfacts.programs(instruction), ("curl", "go", "tee")
        )
        self.assertEqual(len(shellfacts.commands(instruction)), 3)

    def test_a_command_of_only_assignments_has_no_program(self):
        self.assertEqual(shellfacts.programs(_run("A=1 B=2")), ("",))

    def test_an_assignment_lookalike_is_a_program(self):
        self.assertEqual(shellfacts.programs(_run("1a=b x")), ("1a=b",))
        self.assertEqual(shellfacts.programs(_run("a-b=c x")), ("a-b=c",))

    def test_exec_form(self):
        instruction = _run('["/usr/bin/apt-get", "install"]')
        self.assertEqual(shellfacts.programs(instruction), ("apt-get",))
        self.assertFalse(shellfacts.has_pipe(instruction))
        self.assertEqual(shellfacts.constructs(instruction), ())

    def test_an_instruction_with_no_command(self):
        user = parse("FROM a\nUSER u\n").stages[0].instructions[0]
        self.assertEqual(shellfacts.commands(user), ())
        self.assertEqual(shellfacts.constructs(user), ())

    def test_constructs(self):
        self.assertEqual(
            shellfacts.constructs(_run("if a; then b; fi")), ("if",)
        )

    def test_pipes(self):
        instruction = _run("a | b && c | d $(e | f)")
        pairs = [
            (left.words[0], right.words[0])
            for left, right in shellfacts.pipes(instruction)
        ]
        self.assertEqual(pairs, [("a", "b"), ("c", "d"), ("e", "f")])
        self.assertTrue(shellfacts.has_pipe(instruction))
        self.assertFalse(shellfacts.has_pipe(_run("a && b")))

    def test_a_pipe_with_nothing_on_its_left_has_no_pair(self):
        self.assertEqual(shellfacts.pipes(_run("| b")), [])

    def test_the_left_of_a_pipe_skips_commands_in_substitutions(self):
        pairs = shellfacts.pipes(_run("a $(b) | c"))
        self.assertEqual(
            [(left.words[0], right.words[0]) for left, right in pairs],
            [("a", "c")],
        )

    def test_a_pipe_inside_quotes_is_not_a_pipe(self):
        self.assertFalse(shellfacts.has_pipe(_run('echo "a | b"')))

    def test_the_shell(self):
        self.assertEqual(shellfacts.shell_kind(("/bin/sh", "-c")), "sh")
        self.assertEqual(shellfacts.shell_kind(("/bin/bash", "-c")), "bash")
        self.assertEqual(shellfacts.shell_kind(("powershell",)), "other")
        self.assertEqual(shellfacts.shell_kind(()), "other")
        self.assertTrue(
            shellfacts.has_pipefail(("/bin/bash", "-o", "pipefail", "-c"))
        )
        self.assertFalse(shellfacts.has_pipefail(("/bin/bash", "-c")))
        self.assertFalse(shellfacts.has_pipefail(("/bin/bash", "-o")))


class TheTarget(unittest.TestCase):
    def test_linux_and_windows(self):
        table = [
            ("FROM python:3.12.4\n", "linux"),
            (
                "FROM mcr.microsoft.com/windows/servercore:ltsc2022\n",
                "windows",
            ),
            (
                "FROM MCR.microsoft.com/Windows/nanoserver:ltsc2022\n",
                "windows",
            ),
            ("# escape=`\nFROM a\n", "windows"),
            (
                "ARG B=mcr.microsoft.com/windows/servercore:ltsc2022\n"
                "FROM ${B}\n",
                "windows",
            ),
            (
                "FROM a AS b\nFROM mcr.microsoft.com/windows/nanoserver:1\n",
                "windows",
            ),
            ("FROM mcr.microsoft.com/dotnet/aspnet:8.0\n", "linux"),
            ("# escape=\\\nFROM a\n", "linux"),
            ("ARG X\n", "linux"),
        ]
        for text, expected in table:
            with self.subTest(text=text):
                self.assertEqual(target.target_of(parse(text)), expected)
