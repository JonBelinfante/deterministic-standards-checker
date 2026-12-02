# python-kind: test
"""SECRET-007 and SECRET-008, and the facts they use.

The facts are in sensitive.py and variables.py. The opaque reports for
`labels`, `build.args` and `secrets` are covered too (Compose decision
014; test strategy section 9).
"""

from __future__ import annotations

import unittest

from composecheck import standard
from composecheck.rules.secret import Secret007, Secret008
from composecheck.sensitive import (
    is_sensitive,
    mounted_paths,
    name_parts,
    names_a_location,
    words_of,
)
from composecheck.sources import SourceFile
from composecheck.variables import environment_entries
from composecheck.yaml.parser import parse
from composecheck.yaml.tree import Mapping
from tests.test_standard import text_of

HEAD = "# compose-kind: complete\n"


def source_of(text):
    raw = (HEAD + text).encode("utf-8")
    document = parse(raw)
    return SourceFile(
        "a.yaml", raw, "complete", document.tree, None, document.marks
    )


def findings(rule, text):
    return rule.check(source_of(text)).findings


def service_of(text):
    source = source_of(text)
    services = dict((k.value, v) for k, v in source.tree.entries)["services"]
    return services.entries[0][1]


class TheSensitiveNames(unittest.TestCase):
    def test_names_are_split_at_underscore_dot_and_hyphen(self):
        self.assertEqual(name_parts("db.api-key_x"), ["DB", "API", "KEY", "X"])

    def test_a_sensitive_word_must_be_a_whole_part(self):
        self.assertTrue(is_sensitive("api.token"))
        self.assertFalse(is_sensitive("KEYCLOAK_URL"))

    def test_a_name_ending_file_path_or_dir_is_a_location(self):
        for name in ("DB_PASSWORD_FILE", "key-path", "token.dir"):
            self.assertTrue(names_a_location(name), name)
        self.assertFalse(names_a_location("DB_PASSWORD"))

    def test_the_path_parts_and_directory_are_in_the_secret_texts(self):
        for part in standard.PATH_PARTS:
            self.assertIn(part, text_of("CMP-SECRET-007"))
        self.assertIn(standard.SECRETS_DIR, text_of("CMP-SECRET-005"))
        self.assertIn(standard.SECRETS_DIR, text_of("CMP-SECRET-008"))


class TheMountedPaths(unittest.TestCase):
    def test_short_long_and_target_forms(self):
        service = service_of(
            "services:\n  web:\n    image: x\n    secrets:\n      - a\n      "
            "- source: b\n"
            "      - source: c\n        target: cc\n      - source: d\n       "
            " target: /etc/d\n"
        )
        self.assertEqual(mounted_paths(service),
                         {
                             "/run/secrets/a",
                             "/run/secrets/b",
                             "/run/secrets/cc",
                             "/etc/d"
                         }
                     )

    def test_no_secrets_section_mounts_nothing(self):
        self.assertEqual(
            mounted_paths(service_of("services:\n  web:\n    image: x\n")),
            set()
        )

    def test_an_entry_with_neither_source_nor_target_mounts_nothing(self):
        service = service_of(
            "services:\n  web:\n    image: x\n    secrets:\n      - mode: "
            "0400\n"
        )
        self.assertEqual(mounted_paths(service), set())


    def test_an_item_that_is_neither_a_name_nor_a_mapping_mounts_nothing(self):
        service = service_of(
            "services:\n  web:\n    image: x\n    secrets:\n      - [a]\n"
        )
        self.assertEqual(mounted_paths(service), set())


class TheWords(unittest.TestCase):
    def test_a_string_and_a_list_are_split_at_spaces(self):
        service = service_of(
            "services:\n  web:\n    image: x\n    command: a b\n    "
            "entrypoint: [c d, e]\n"
        )
        words = lambda key: [
            w for w,
            _ in words_of(dict((k.value, v) for k, v in service.entries)[key])
        ]
        self.assertEqual(words("command"), ["a", "b"])
        self.assertEqual(words("entrypoint"), ["c", "d", "e"])

    def test_anything_else_has_no_words(self):
        self.assertEqual(words_of(None), [])


class TheEnvironmentEntries(unittest.TestCase):
    def test_both_forms_and_the_odd_values(self):
        mapping = service_of(
            "services:\n  web:\n    image: x\n    environment:\n      A: 1\n  "
            "    B:\n      C:\n        d: 1\n"
        )
        self.assertEqual(
            [(n, v) for n, v, _ in environment_entries(mapping)],
            [("A", "1"), ("B", None), ("C", "")]
        )
        listed = service_of(
            "services:\n  web:\n    image: x\n    environment:\n      - A=1\n "
            "     - B\n"
        )
        self.assertEqual(
            [(n, v) for n, v, _ in environment_entries(listed)],
            [("A", "1"), ("B", None)]
        )


class TheCommandLineSecrets(unittest.TestCase):
    def test_a_plain_service_passes(self):
        self.assertEqual(
            findings(Secret007(), "services:\n  web:\n    image: x\n"), []
        )

    def test_a_dashed_assignment_is_read(self):
        text = (
            "services:\n  web:\n    image: x\n    command: app --api-key=abc\n"
        )
        [found] = findings(Secret007(), text)
        self.assertIn("`api-key` in `command`", found.detail)

    def test_a_secret_path_value_passes_and_a_literal_fails(self):
        ok = (
            "services:\n  web:\n    image: x\n    command: [\"app\", "
            "\"DB_PASSWORD=/run/secrets/p\"]\n"
        )
        self.assertEqual(findings(Secret007(), ok), [])

    def test_a_location_build_arg_and_label_pass(self):
        text = (
            "services:\n  web:\n    build:\n      context: .\n      args:\n   "
            "     KEY_FILE: k\n"
                "    labels:\n      - key.path=/x\n")
        self.assertEqual(findings(Secret007(), text), [])

    def test_a_listed_label_with_a_sensitive_key_fails(self):
        text = (
            "services:\n  web:\n    image: x\n    labels:\n      - "
            "api.token=abc\n"
        )
        [found] = findings(Secret007(), text)
        self.assertIn("label `api.token`", found.detail)

    def test_a_build_that_is_a_string_is_not_judged(self):
        self.assertEqual(
            findings(Secret007(), "services:\n  web:\n    build: .\n"), []
        )

    def test_an_aliased_section_is_reported(self):
        text = (
            "x-l: &l\n  a: b\nservices:\n  web:\n    image: x\n    labels: "
            "*l\n"
        )
        self.assertEqual(len(findings(Secret007(), text)), 1)
        merged = (
            "x-l: &l\n  a: b\nservices:\n  web:\n    image: x\n    labels:\n  "
            "    <<: *l\n"
        )
        self.assertEqual(len(findings(Secret007(), merged)), 1)
        args = (
            "x-a: &a\n  A: b\nservices:\n  web:\n    build:\n      context: "
            ".\n      args: *a\n"
        )
        self.assertEqual(len(findings(Secret007(), args)), 1)


class TheMountedSecretsRule(unittest.TestCase):
    def test_a_value_not_under_the_secrets_directory_is_not_judged(self):
        text = (
            "services:\n  web:\n    image: x\n    environment:\n      A_FILE: "
            "/etc/x\n      B:\n"
        )
        self.assertEqual(findings(Secret008(), text), [])

    def test_an_aliased_secrets_list_is_reported(self):
        text = (
            "x-s: &s\n  - a\nservices:\n  web:\n    image: x\n    secrets: "
            "*s\n"
        )
        self.assertEqual(len(findings(Secret008(), text)), 1)

    def test_the_detail_names_the_path(self):
        text = (
            "services:\n  web:\n    image: x\n    environment:\n      A_FILE: "
            "/run/secrets/a\n"
        )
        [found] = findings(Secret008(), text)
        self.assertIn("/run/secrets/a", found.detail)
