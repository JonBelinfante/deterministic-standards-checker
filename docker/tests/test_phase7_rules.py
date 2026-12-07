# python-kind: test
"""SEC, HLTH, LABEL, ENV, MODE and MISC (P7-1 to P7-4).

Positions, details, applicability and the edges. The golden samples
prove each clause. These prove where a finding is, that it names a
variable or a fact and never a value, and what is left alone.
"""
import unittest

from dockerfilecheck import names
from dockerfilecheck.parser.words import split_words
from dockerfilecheck.rules.misc import (
    Env001,
    Env002,
    Hlth001,
    Label001,
    Misc001,
    Misc002,
    Mode001,
    names_admin_port,
    world_writable,
)
from dockerfilecheck.rules.secret import (
    Sec001,
    Sec002,
    Sec003,
    Sec004,
    is_secrets_file,
)
from dockerfilecheck.rules.secretuse import Sec005, literal_secret_word
from dockerfilecheck.rules.verification import Sec006, is_short_cluster_with_k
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


class TheWordSplitter(unittest.TestCase):
    def test_quotes_and_backslashes(self):
        self.assertEqual(
            split_words(
                'A="b c" d e\\ f ' "'g h'" ' ""'
            ),
            ["A=b c", "d", "e f", "g h", ""],
        )
        self.assertEqual(split_words('A="say \\"hi\\""'), ['A=say "hi"'])
        self.assertEqual(split_words("a\\"), ["a\\"])
        self.assertEqual(split_words("'open"), ["open"])
        self.assertEqual(split_words('"open'), ["open"])
        self.assertEqual(split_words("   "), [])


class TheNames(unittest.TestCase):
    def test_dns_labels(self):
        self.assertIsNone(names.dns_label_problem("org"))
        self.assertIn("empty", names.dns_label_problem(""))
        self.assertIn("longer", names.dns_label_problem("a" * 64))
        self.assertIn("'A'", names.dns_label_problem("Abc"))
        self.assertIn("start", names.dns_label_problem("-a"))
        self.assertIn("end", names.dns_label_problem("a-"))


class TheSecretsRules(unittest.TestCase):
    def test_sec_001_names_the_variable_and_the_instruction_never_the_value(
        self
    ):
        self.assertEqual(
            _found(
                Sec001,
                "ARG GIT_TOKEN=hunter2\nFROM a:1\nENV DB_PASSWORD hunter2\n",
            ),
            (
                True,
                [
                    (1, 1, "ARG GIT_TOKEN has a sensitive name"),
                    (3, 1, "ENV DB_PASSWORD has a sensitive name"),
                ],
            ),
        )

    def test_sec_001_an_arg_is_reported_even_with_a_secrets_path(self):
        self.assertEqual(
            len(
                _found(Sec001, "FROM a:1\nARG DB_PASSWORD=/run/secrets/x\n")[1]
            ),
            1,
        )

    def test_sec_001_is_not_applicable_without_env_or_arg(self):
        self.assertEqual(_found(Sec001, "FROM a:1\nRUN x\n"), (False, []))

    def test_sec_002_is_not_applicable_to_an_empty_file(self):
        self.assertEqual(_found(Sec002, ""), (False, []))

    def test_sec_002_never_quotes_the_url(self):
        _, findings = _found(Sec002, _run("git clone https://u:hunter2@h/r"))
        self.assertEqual(
            findings,
            [(2, 1, "RUN has a URL that carries a user and password")],
        )

    def test_sec_003_matches_by_name_suffix_and_prefix(self):
        for path, expected in (
            (".env", True),
            ("a/b/.env", True),
            ("x.pem", True),
            ("k.key", True),
            ("id_rsa", True),
            ("id_rsa.pub", True),
            (".npmrc", True),
            (".netrc", True),
            (".env.example", False),
            ("keys/", False),
            ("dir/", False),
            ("monkey", False),
        ):
            with self.subTest(path=path):
                self.assertEqual(is_secrets_file(path), expected)

    def test_sec_003_copy_from_a_stage_and_other_instructions_are_left(self):
        self.assertEqual(_found(Sec003, "FROM a:1\nRUN x\n"), (False, []))

    def test_sec_004_reports_the_command(self):
        self.assertEqual(
            _found(Sec004, _run("echo a | chpasswd")),
            (True, [(2, 14, "this RUN sets a password")]),
        )

    def test_sec_005_words(self):
        for word, expected in (
            ("TOKEN=abc", "TOKEN is set to a literal value on a command line"),
            (
                "--api-key=abc",
                "api-key is set to a literal value on a command line",
            ),
            ("TOKEN=$T", ""),
            ("PATH=/x", ""),
            ("--token-file=/x", ""),
            ("SECRET_KEY_BASE_DUMMY=1", ""),
            ("echo token=abc", ""),
            (
                "Authorization: Bearer abc",
                "the Authorization header carries a literal token",
            ),
            ("authorization: Bearer $T", ""),
            (
                "X-Auth-Token: abc",
                "the X-Auth-Token header carries a literal token",
            ),
            ("Authorization:", ""),
        ):
            with self.subTest(word=word):
                self.assertEqual(literal_secret_word(word), expected)

    def test_sec_005_is_reported_at_the_command(self):
        self.assertEqual(
            _found(Sec005, _run("a && mysqldump -phunter2 db")),
            (True, [(2, 10, "mysqldump -p carries a literal password")]),
        )

    def test_sec_005_a_long_option_starting_with_p_is_not_a_mysql_password(
        self
    ):
        self.assertEqual(
            _found(Sec005, _run("mysql --password=$P -p")), (True, [])
        )

    def test_sec_006_short_option_clusters(self):
        for argument, expected in (
            ("-k", True),
            ("-sk", True),
            ("-fsSLk", True),
            ("--insecure", False),
            ("-o", False),
            ("-key", True),
            ("-k1", False),
            ("-sfSLkxyz", False),
            ("k", False),
        ):
            with self.subTest(argument=argument):
                self.assertEqual(is_short_cluster_with_k(argument), expected)

    def test_sec_006_the_three_environment_switches(self):
        self.assertEqual(
            _found(Sec006, "FROM a:1\nENV GIT_SSL_NO_VERIFY=false\n")[1][0][2],
            "ENV GIT_SSL_NO_VERIFY switches verification off",
        )
        self.assertEqual(
            _found(Sec006, "FROM a:1\nENV PYTHONHTTPSVERIFY=0\n")[0], True
        )
        self.assertEqual(
            _found(Sec006, "FROM a:1\nENV NODE_TLS_REJECT_UNAUTHORIZED=1\n"),
            (True, []),
        )

    def test_sec_006_npm_in_both_forms(self):
        self.assertEqual(
            len(_found(Sec006, _run("npm config set strict-ssl=false"))[1]), 1
        )
        self.assertEqual(
            _found(Sec006, _run("npm config set strict-ssl true")), (True, [])
        )

    def test_sec_006_other_instructions_are_not_applicable(self):
        self.assertEqual(_found(Sec006, "FROM a:1\nUSER u\n"), (False, []))


class TheOtherRules(unittest.TestCase):
    def test_hlth_001_is_at_the_instruction(self):
        self.assertEqual(
            _found(
                Hlth001,
                "FROM a:1\nHEALTHCHECK --interval=5s CMD check || exit 0\n",
            ),
            (
                True,
                [
                    (
                        2,
                        1,
                        "this HEALTHCHECK ends in a command that makes it "
                        "always pass",
                    )
                ],
            ),
        )

    def test_hlth_001_none_and_an_empty_exec_form(self):
        self.assertEqual(
            _found(Hlth001, "FROM a:1\nHEALTHCHECK NONE\n"), (False, [])
        )
        self.assertEqual(
            _found(Hlth001, "FROM a:1\nHEALTHCHECK CMD []\n"), (True, [])
        )

    def test_label_001_names_the_key_not_the_value(self):
        self.assertEqual(
            _found(
                Label001,
                'FROM a:1\nLABEL maintainer="hunter2" com.example.x=y\n',
            ),
            (
                True,
                [
                    (
                        2,
                        1,
                        "the label key `maintainer` is not a reverse-DNS name "
                        "of at least three parts",
                    )
                ],
            ),
        )

    def test_label_001_a_key_with_a_variable_is_left_alone(self):
        self.assertEqual(
            _found(Label001, "FROM a:1\nLABEL ${K}=v\n"), (True, [])
        )

    def test_env_001(self):
        self.assertEqual(
            _found(Env001, "FROM a:1\nENV A b\n"),
            (True, [(2, 1, "ENV is written KEY value, not KEY=value")]),
        )
        self.assertEqual(_found(Env001, "FROM a:1\nARG A\n"), (False, []))

    def test_env_002_names_the_variable_once_at_its_first_use(self):
        text = "ARG V=1\nFROM a:1\nRUN echo ${V}\nRUN echo $V\n"
        self.assertEqual(
            _found(Env002, text),
            (
                True,
                [
                    (
                        3,
                        1,
                        "RUN uses ${V}, a global ARG that stage 1 does not "
                        "declare",
                    )
                ],
            ),
        )

    def test_env_002_a_file_with_no_global_arg_is_not_applicable(self):
        self.assertEqual(
            _found(Env002, "FROM a:1\nRUN echo $V\n"), (False, [])
        )

    def test_mode_001_modes(self):
        for mode, expected in (
            ("777", True),
            ("755", False),
            ("1777", True),
            ("0666", True),
            ("644", False),
            ("o+w", True),
            ("a+w", True),
            ("ugo+rwx", True),
            ("u+w", False),
            ("o-w", False),
            ("a=rw", True),
            ("g+w,o+w", True),
            ("+x", False),
            ("8", False),
            ("o", False),
        ):
            with self.subTest(mode=mode):
                self.assertEqual(world_writable(mode), expected)

    def test_mode_001_is_at_the_command_or_the_flag(self):
        self.assertEqual(
            _found(Mode001, _run("a && chmod -R 777 /x")),
            (True, [(2, 10, "chmod makes a file world-writable")]),
        )
        self.assertEqual(
            _found(Mode001, "FROM a:1\nCOPY --chmod=777 a b\n"),
            (True, [(2, 6, "COPY --chmod makes a file world-writable")]),
        )

    def test_mode_001_is_not_applicable_without_chmod_or_a_chmod_flag(self):
        self.assertEqual(_found(Mode001, _run("make")), (False, []))
        self.assertEqual(
            _found(Mode001, "FROM a:1\nCOPY --chmod a b\n"), (True, [])
        )

    def test_misc_001_quoted_and_empty(self):
        self.assertEqual(
            _found(Misc001, 'FROM a:1\nWORKDIR "/app dir"\n'), (True, [])
        )
        self.assertEqual(
            _found(Misc001, "FROM a:1\nWORKDIR app\n"),
            (True, [(2, 1, "WORKDIR is not an absolute path")]),
        )

    def test_misc_002_exec_form_and_applicability(self):
        self.assertEqual(
            _found(Misc002, 'FROM a:1\nCOPY ["a", "b"]\n')[1][0][2],
            "COPY to a relative destination comes before any WORKDIR",
        )
        self.assertEqual(_found(Misc002, "FROM a:1\nCOPY a /b\n"), (False, []))

    def test_misc_003_ports(self):
        for word, expected in (
            ("22", True),
            ("22/tcp", True),
            ("3389/udp", True),
            ("8080", False),
            ("20-25", True),
            ("2-3", False),
            ("${PORT}", False),
            ("20-", False),
            ("a-5", False),
            ("2200-2300", False),
        ):
            with self.subTest(word=word):
                self.assertEqual(names_admin_port(word), expected)
