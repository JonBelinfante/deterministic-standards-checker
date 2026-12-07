# python-kind: test
"""Tests for SEC-001 to SEC-008 (bashcheck/rules/sec.py)."""
import unittest

from bashcheck.rules.sec import Sec001, Sec002
from bashcheck.rules.sec_commands import (
    Sec003,
    Sec004,
    Sec005,
    Sec006,
    Sec007,
    Sec008,
)
from tests.helpers import run_rule


def seen(rule, text):
    """Run one rule on a script text.

    Args:
        rule: The rule class to run.
        text: The script text.

    Returns:
        Whether the rule applied, and each finding as (line, column).
    """
    outcome = run_rule(rule, text)
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


class Sec001Rule(unittest.TestCase):
    def test_options_before_the_template(self):
        self.assertEqual(
            seen(
                Sec001,
                'mktemp -d -p "${base}" x.XXXXXX\nmktemp --tmpdir x.XXXXXX\n',
            ),
            (True, []),
        )

    def test_template_in_quotes(self):
        self.assertEqual(seen(Sec001, 'mktemp "${d}/f.XXXXXX"\n'), (True, []))

    def test_template_that_does_not_end_in_x(self):
        self.assertEqual(
            seen(Sec001, 'mktemp "${d}/f.XXXXXX.txt"\n'), (True, [(1, 1)])
        )

    def test_tmp_itself_is_not_a_file(self):
        self.assertEqual(
            seen(Sec001, 'cd /tmp\nx="${TMPDIR:-/tmp}"\n'), (False, [])
        )

    def test_random_and_date(self):
        self.assertEqual(
            seen(Sec001, 'a=/var/x.${RANDOM}\nb="/var/$(date +%s).log"\n'),
            (True, [(1, 1), (2, 1)]),
        )

    def test_a_timestamp_in_a_message_is_not_a_file_name(self):
        self.assertEqual(
            seen(Sec001, 'line="$(date -u) ${level} ${message}"\necho "$$"\n'),
            (False, []),
        )

    def test_text_in_a_here_document(self):
        self.assertEqual(seen(Sec001, "cat <<'X'\n/tmp/abc\nX\n"), (False, []))


class Sec002Rule(unittest.TestCase):
    def test_bundled_short_options(self):
        self.assertEqual(seen(Sec002, "curl -sSfL -m 3 x\n"), (True, []))

    def test_long_option_with_equals(self):
        self.assertEqual(
            seen(Sec002, "curl --fail --max-time=5 x\n"), (True, [])
        )

    def test_through_a_wrapper(self):
        self.assertEqual(
            seen(Sec002, "command curl x\n"), (True, [(1, 1), (1, 1)])
        )

    def test_other_commands(self):
        self.assertEqual(seen(Sec002, "echo curl\n"), (False, []))

    def test_wget_with_timeout(self):
        self.assertEqual(seen(Sec002, "wget -T 5 x\n"), (True, []))


class Sec003Rule(unittest.TestCase):
    def test_sticky_bit_with_world_write(self):
        self.assertEqual(seen(Sec003, "chmod 1777 d\n"), (True, [(1, 7)]))

    def test_write_for_the_group_only(self):
        self.assertEqual(
            seen(Sec003, "chmod 775 d\nchmod g+w d\nchmod u=rwx,go=rx d\n"),
            (True, []),
        )

    def test_equals_form(self):
        self.assertEqual(
            seen(Sec003, "chmod a=rwx f\nchmod o=w f\n"),
            (True, [(1, 7), (2, 7)]),
        )

    def test_option_before_mode(self):
        self.assertEqual(
            seen(Sec003, "chmod -v -- 666 f\n"), (True, [(1, 13)])
        )

    def test_mode_from_a_variable_cannot_be_judged(self):
        self.assertEqual(seen(Sec003, 'chmod "${m}" f\n'), (True, []))

    def test_no_chmod(self):
        self.assertEqual(seen(Sec003, "echo 777\n"), (False, []))


class Sec004Rule(unittest.TestCase):
    def test_text_is_not_a_command(self):
        self.assertEqual(seen(Sec004, "echo sudo\n"), (True, []))

    def test_inside_a_substitution(self):
        self.assertEqual(seen(Sec004, 'x="$(sudo id)"\n'), (True, [(1, 6)]))


class Sec005Rule(unittest.TestCase):
    def test_length_is_not_the_secret(self):
        self.assertEqual(
            seen(Sec005, 'curl --header "X: ${#api_token}" "${url}"\n'),
            (True, []),
        )
        self.assertEqual(
            seen(Sec005, 'curl --data "${api_token:-}" "${url}"\n'),
            (True, [(1, 14)]),
        )

    def test_command_substitution_is_not_followed(self):
        self.assertEqual(
            seen(
                Sec005, 'curl --data "$(printf %s "${api_token}")" "${url}"\n'
            ),
            (True, []),
        )

    def test_builtins_and_functions_are_not_external(self):
        self.assertEqual(
            seen(
                Sec005,
                'f() {\n  :\n}\nf "${token}"\necho '
                '"${token}"\nprintf %s "${token}"\n',
            ),
            (False, []),
        )

    def test_assignment_prefix_is_the_environment(self):
        self.assertEqual(seen(Sec005, 'TOKEN="${token}" curl x\n'), (True, []))

    def test_through_a_wrapper(self):
        self.assertEqual(
            seen(Sec005, 'env A=1 tool "${api_key}"\n'), (True, [(1, 15)])
        )

    def test_nothing_external(self):
        self.assertEqual(seen(Sec005, "echo hi\n"), (False, []))


class Sec006Rule(unittest.TestCase):
    def test_no_format_at_all(self):
        self.assertEqual(seen(Sec006, "printf\n"), (False, []))

    def test_single_quoted_with_percent_and_backslash(self):
        self.assertEqual(seen(Sec006, "printf '%s: %d\\n' a 1\n"), (True, []))

    def test_command_substitution_as_format(self):
        self.assertEqual(seen(Sec006, 'printf "$(cat f)"\n'), (True, [(1, 8)]))


class Sec007Rule(unittest.TestCase):
    def test_joined_option(self):
        self.assertEqual(
            seen(Sec007, "ssh -oStrictHostKeyChecking=no h\n"),
            (True, [(1, 5)]),
        )

    def test_accept_new_is_not_banned(self):
        self.assertEqual(
            seen(Sec007, "ssh -o StrictHostKeyChecking=accept-new h\n"),
            (True, []),
        )

    def test_quoted_option(self):
        self.assertEqual(
            seen(Sec007, 'scp -o "StrictHostKeyChecking=no" a b\n'),
            (True, [(1, 8)]),
        )

    def test_other_commands(self):
        self.assertEqual(
            seen(Sec007, "echo StrictHostKeyChecking=no\n"), (False, [])
        )


class Sec008Rule(unittest.TestCase):
    def test_no_redirect_to_a_file_is_not_applicable(self):
        self.assertEqual(seen(Sec008, 'echo "${db_password}"\n'), (False, []))

    def test_a_secret_before_umask_is_reported_for_append_and_clobber(self):
        """Check a secret before umask is reported for append and.

        Check that a secret before any umask is reported in both append
        and clobber forms.
        """
        self.assertEqual(
            seen(Sec008, 'echo "${db_password}" >> f\n'), (True, [(1, 7)])
        )
        self.assertEqual(
            seen(Sec008, 'echo "${db_password}" >| f\n'), (True, [(1, 7)])
        )

    def test_an_earlier_strict_umask_restricts_it(self):
        self.assertEqual(
            seen(Sec008, 'umask 077\necho "${db_password}" > f\n'), (True, [])
        )
        self.assertEqual(
            seen(Sec008, 'umask 0077\necho "${db_password}" > f\n'), (True, [])
        )

    def test_a_loose_or_later_umask_does_not(self):
        self.assertEqual(
            seen(Sec008, 'umask 027\necho "${db_password}" > f\n'),
            (True, [(2, 7)]),
        )
        self.assertEqual(
            seen(Sec008, 'echo "${db_password}" > f\numask 077\n'),
            (True, [(1, 7)]),
        )

    def test_error_redirects_lengths_and_locations_are_not_secret_writes(self):
        """Check error redirects lengths and locations are not secret.

        Check that error redirects and lengths and locations are not
        secrets to a file.
        """
        self.assertEqual(
            seen(Sec008, 'echo "${db_password}" 2> f\n'), (False, [])
        )
        self.assertEqual(
            seen(Sec008, 'echo "${#db_password}" > f\n'), (True, [])
        )
        self.assertEqual(
            seen(Sec008, 'echo "${password_file}" > f\n'), (True, [])
        )
