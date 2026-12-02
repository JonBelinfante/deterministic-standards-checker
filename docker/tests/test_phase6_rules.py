# python-kind: test
"""The RUN rules (P6-1 to P6-3).

Positions, details, applicability, the exec form and other shells. The
golden samples prove each clause. These prove where a finding is, that
it names a construct and never the command, and what is left alone.
"""
import unittest

from dockerfilecheck.rules.run import (
    Run001,
    Run002,
    Run003,
    Run004,
    Run005,
    Run006,
    Run007,
    Run008,
    Run009,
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


class TheSimpleLimits(unittest.TestCase):
    def test_the_count_is_in_the_detail_and_the_finding_is_at_the_run(self):
        self.assertEqual(
            _found(Run001, _run("a && b && c && d && e && f")),
            (True, [(2, 1, "this RUN chains 6 commands; the limit is 5")]),
        )

    def test_a_continued_run_counts_the_commands_of_every_line(self):
        self.assertEqual(
            len(
                _found(
                    Run001,
                    "FROM a:1\nRUN a && b \\\n && c && d \\\n && e && f\n",
                )[1]
            ),
            1,
        )

    def test_each_construct_is_reported_at_its_own_place_by_name(self):
        self.assertEqual(
            _found(
                Run002, _run("a; if b; then c; fi; for x in y; do z; done")
            ),
            (
                True,
                [(2, 8, "this RUN has `if`"), (2, 26, "this RUN has `for`")],
            ),
        )
        self.assertEqual(
            _found(Run002, _run("f() { a; }"))[1][0][2],
            "this RUN has a function definition",
        )

    def test_a_run_with_no_construct_is_applicable_and_passes(self):
        self.assertEqual(_found(Run002, _run("a && b")), (True, []))

    def test_the_exec_form_has_no_construct_and_no_here_document(self):
        self.assertEqual(_found(Run002, _run('["if", "for"]')), (True, []))
        self.assertEqual(_found(Run003, _run('["cat", "<<EOF"]')), (True, []))

    def test_a_here_document_is_reported_at_its_opener_without_its_body(self):
        text = "FROM a:1\nRUN cat <<EOF\nsecret-body\nEOF\n"
        _, findings = _found(Run003, text)
        self.assertEqual(findings, [(2, 9, "this RUN has a here-document")])
        self.assertNotIn("secret-body", repr(findings))

    def test_a_file_with_no_run_is_not_applicable(self):
        for rule in (
            Run001,
            Run002,
            Run003,
            Run004,
            Run005,
            Run006,
            Run007,
            Run008,
            Run009,
        ):
            with self.subTest(rule=rule.__name__):
                self.assertEqual(
                    _found(rule, "FROM a:1\nUSER u\n"), (False, [])
                )


class TheWordRules(unittest.TestCase):
    def test_a_pipe_into_a_shell_is_reported_at_the_shell(self):
        self.assertEqual(
            _found(Run004, _run("curl -fsSL https://x/i.sh | sh")),
            (True, [(2, 33, "a pipe runs its input in a shell")]),
        )

    def test_a_run_with_no_pipe_is_not_applicable_to_run_004(self):
        self.assertEqual(_found(Run004, _run("a && b")), (False, []))

    def test_each_of_the_four_shells(self):
        for shell in ("sh", "bash", "zsh", "dash"):
            with self.subTest(shell=shell):
                self.assertEqual(
                    len(_found(Run004, _run(f"curl u | {shell}"))[1]), 1
                )

    def test_eval_sudo_and_cd_are_reported_at_the_command(self):
        self.assertEqual(
            _found(Run005, _run("a && eval b")),
            (True, [(2, 10, "this RUN uses eval")]),
        )
        self.assertEqual(
            _found(Run006, _run("a && sudo b")),
            (True, [(2, 10, "this RUN uses sudo")]),
        )
        self.assertEqual(
            _found(Run007, _run("a && cd b")),
            (True, [(2, 10, "this RUN uses cd; use WORKDIR")]),
        )

    def test_a_program_that_only_starts_with_the_word_is_not_it(self):
        for rule in (Run005, Run006, Run007):
            self.assertEqual(
                _found(rule, _run("evaluate sudoku cdrom")), (True, [])
            )

    def test_a_path_or_an_assignment_in_front_does_not_hide_it(self):
        self.assertEqual(
            len(_found(Run006, _run("FOO=1 /usr/bin/sudo make"))[1]), 1
        )

    def test_run_008_names_the_fact_only_and_is_at_the_first_fetch(self):
        self.assertEqual(
            _found(Run008, _run("curl -o a https://x/a && wget https://x/b")),
            (True, [(2, 5, "this RUN fetches a file and does not verify it")]),
        )

    def test_run_008_is_not_applicable_when_nothing_is_fetched(self):
        self.assertEqual(
            _found(Run008, _run("apt-get install -y curl wget")), (False, [])
        )

    def test_the_url_and_its_credentials_are_never_quoted(self):
        self.assertNotIn(
            "hunter2", repr(_found(Run008, _run("curl https://u:hunter2@x/a")))
        )


class ThePipefailRule(unittest.TestCase):
    def test_the_finding_is_at_the_left_of_the_first_pipe(self):
        self.assertEqual(
            _found(Run009, _run("a | b | c")),
            (
                True,
                [
                    (
                        2,
                        5,
                        "this RUN has a pipe and no SHELL with -o pipefail "
                        "comes before it",
                    )
                ],
            ),
        )

    def test_a_run_without_a_pipe_is_not_applicable(self):
        self.assertEqual(_found(Run009, _run("a && b")), (False, []))

    def test_a_pipe_in_quotes_is_not_a_pipe(self):
        self.assertEqual(_found(Run009, _run('echo "a | b"')), (False, []))


class TheOtherShells(unittest.TestCase):
    """RUN rules judge only /bin/sh or bash (decision 005).

    The RUN rules judge a RUN only under /bin/sh or bash (decision 005).
    """

    def test_a_run_under_powershell_is_not_judged_by_any_run_rule(self):
        text = (
            'FROM a:1\nSHELL ["pwsh", "-Command"]\n'
            'RUN a | sh; sudo b; eval c; cd d; curl e\n'
        )
        for rule in (
            Run001,
            Run002,
            Run003,
            Run004,
            Run005,
            Run006,
            Run007,
            Run008,
            Run009,
        ):
            with self.subTest(rule=rule.__name__):
                self.assertEqual(_found(rule, text), (False, []))
