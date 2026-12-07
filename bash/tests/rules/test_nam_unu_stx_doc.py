# python-kind: test
"""Tests for the DOC, NAM, UNU and STX rules.

DOC-001 (doc.py), NAM-001..007 (nam.py), UNU-001..003 (unu.py) and STX
(stx.py).
"""
import unittest

from bashcheck.canonical import BLOCKS
from bashcheck.config import Thresholds
from bashcheck.rules.doc import Doc001
from bashcheck.rules.nam import (
    LOWER_SNAKE,
    Nam001,
    Nam002,
    Nam003,
    Nam004,
    Nam005,
    Nam006,
    Nam007,
)
from bashcheck.rules.stx import Stx001, Stx002, Stx003, Stx004, Stx005
from bashcheck.rules.stx_library import Stx101, Stx102, Stx103
from bashcheck.rules.unu import Unu001, Unu002, Unu003
from bashcheck.sources import SourceFile
from tests.lower_snake_support import short_names

GUARD = BLOCKS["version-guard"].strip() + "\n"


def seen(rule, text, path="test.sh", config=None):
    """Run one rule on a script text.

    Args:
        rule: The rule class to run.
        text: The script text.
        path: The file name to judge it under.
        config: The thresholds, or None for the defaults.

    Returns:
        Whether the rule applied, and each finding as (line, column).
    """
    outcome = rule().check(
        SourceFile(path, text.encode("utf-8")), config or Thresholds()
    )
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


class Doc001Rule(unittest.TestCase):
    def test_keyword_style_function(self):
        self.assertEqual(
            seen(Doc001, "function hello {\n  :\n}\n"), (True, [(1, 1)])
        )

    def test_comment_on_the_first_line_of_a_nested_function(self):
        self.assertEqual(
            seen(
                Doc001,
                "# outer\nouter() {\n  # inner\n  inner() {\n    :\n  }\n}\n",
            ),
            (True, []),
        )

    def test_no_function(self):
        self.assertEqual(seen(Doc001, "echo a\n"), (False, []))


class Nam001Rule(unittest.TestCase):
    def test_the_pattern_accepts_exactly_lower_snake_case(self):
        for name, expected in short_names():
            self.assertEqual(bool(LOWER_SNAKE.match(name)), expected, name)

    def test_digits_are_allowed_but_not_leading(self):
        self.assertEqual(
            seen(Nam001, "step2() {\n  :\n}\n2step() {\n  :\n}\n"),
            (True, [(4, 1)]),
        )

    def test_double_underscore(self):
        self.assertEqual(seen(Nam001, "a__b() {\n  :\n}\n"), (True, [(1, 1)]))


class Nam002Rule(unittest.TestCase):
    def test_assignments_inside_functions_are_not_top_level(self):
        self.assertEqual(seen(Nam002, "f() {\n  x=1\n}\n"), (False, []))

    def test_prefix_assignment_is_not_a_variable(self):
        self.assertEqual(seen(Nam002, "IFS=, cmd\n"), (False, []))

    def test_readonly_with_lower_case_name(self):
        self.assertEqual(
            seen(Nam002, "readonly -a names=(a)\n"), (True, [(1, 13)])
        )

    def test_assignment_inside_a_top_level_if(self):
        self.assertEqual(
            seen(Nam002, "if a; then\n  X=1\nfi\n"), (True, [(2, 3)])
        )


class Nam003Rule(unittest.TestCase):
    def test_prefix_assignment_is_not_a_function_variable(self):
        self.assertEqual(
            seen(Nam003, "f() {\n  IFS=, read -r -a parts <<< x\n}\n"),
            (True, [(2, 20)]),
        )

    def test_local_declared_in_an_earlier_statement_of_a_branch(self):
        self.assertEqual(
            seen(Nam003, "f() {\n  local x\n  if a; then\n    x=1\n  fi\n}\n"),
            (True, []),
        )

    def test_top_level_assignment_is_not_in_a_function(self):
        self.assertEqual(seen(Nam003, "x=1\n"), (False, []))

    def test_printf_v_target(self):
        self.assertEqual(
            seen(Nam003, "f() {\n  printf -v out '%s' a\n}\n"),
            (True, [(2, 13)]),
        )


class Nam004Rule(unittest.TestCase):
    def test_upper_case_single_letter(self):
        self.assertEqual(seen(Nam004, "readonly X=1\n"), (True, [(1, 10)]))

    def test_prefix_assignment(self):
        self.assertEqual(seen(Nam004, "X=1 cmd\n"), (True, []))


class Nam005Rule(unittest.TestCase):
    def test_paths_use_the_base_name(self):
        self.assertEqual(
            seen(Nam005, "echo a\n", path="bin/count-lines.sh"), (True, [])
        )

    def test_digits_and_hyphens(self):
        self.assertEqual(
            seen(Nam005, "echo a\n", path="disk-check2.sh"), (True, [])
        )

    def test_underscore_and_capital(self):
        self.assertEqual(
            seen(Nam005, "echo a\n", path="disk_check.sh"), (True, [(1, 1)])
        )
        self.assertEqual(
            seen(Nam005, "echo a\n", path="Disk.sh"), (True, [(1, 1)])
        )

    def test_executable_with_the_library_suffix(self):
        self.assertEqual(
            seen(Nam005, "echo a\n", path="x.lib.sh"), (True, [(1, 1)])
        )

    def test_empty_file(self):
        self.assertEqual(seen(Nam005, "", path="X.sh"), (False, []))


def named(name):
    """Return a script that defines one function with this name.

    Args:
        name: The function name.

    Returns:
        The script text.
    """
    return f"{name}() {{\n  :\n}}\n"


class Nam006Rule(unittest.TestCase):
    def test_the_names_from_the_request(self):
        self.assertEqual(seen(Nam006, named("x1")), (True, [(1, 1)]))
        self.assertEqual(seen(Nam006, named("hr")), (True, [(1, 1)]))
        self.assertEqual(seen(Nam006, named("_ts")), (True, [(1, 1)]))

    def test_a_single_letter_is_left_to_nam_004(self):
        self.assertEqual(seen(Nam006, named("q")), (True, []))
        self.assertEqual(seen(Nam004, named("q")), (True, [(1, 1)]))

    def test_the_boundary_is_three_letters(self):
        self.assertEqual(seen(Nam006, named("get_log")), (True, []))
        self.assertEqual(seen(Nam006, named("get_lo")), (True, [(1, 1)]))

    def test_every_short_word_on_the_list_is_accepted(self):
        for word in (
            "at",
            "as",
            "by",
            "db",
            "id",
            "in",
            "ip",
            "is",
            "no",
            "of",
            "ok",
            "on",
            "or",
            "to",
            "up",
        ):
            with self.subTest(word=word):
                self.assertEqual(
                    seen(Nam006, named(f"get_{word}_value")), (True, [])
                )

    def test_other_two_letter_words_are_reported(self):
        for word in ("do", "it", "my", "go", "xq", "ab"):
            with self.subTest(word=word):
                self.assertEqual(
                    seen(Nam006, named(f"get_{word}_value")), (True, [(1, 1)])
                )

    def test_digits_are_a_word_only_after_three_letters(self):
        self.assertEqual(seen(Nam006, named("hash_sha256")), (True, []))
        self.assertEqual(seen(Nam006, named("get_ab1")), (True, []))
        self.assertEqual(seen(Nam006, named("get_a1")), (True, [(1, 1)]))
        self.assertEqual(seen(Nam006, named("get_12")), (True, [(1, 1)]))

    def test_the_canonical_names_pass(self):
        for name in (
            "log",
            "die",
            "usage",
            "main",
            "on_error",
            "start_run_log",
            "cleanup",
            "require_commands",
        ):
            with self.subTest(name=name):
                self.assertEqual(seen(Nam006, named(name)), (True, []))

    def test_a_name_ending_in_an_underscore_is_reported(self):
        self.assertEqual(seen(Nam006, named("cleanup_")), (True, [(1, 1)]))

    def test_each_part_of_a_library_name_is_checked(self):
        self.assertEqual(seen(Nam006, named("strings::trim_text")), (True, []))
        self.assertEqual(seen(Nam006, named("strings::x1")), (True, [(1, 1)]))
        self.assertEqual(
            seen(Nam006, named("ab::trim_text")), (True, [(1, 1)])
        )

    def test_one_finding_for_each_function_however_many_bad_words(self):
        self.assertEqual(seen(Nam006, named("do_it_xq")), (True, [(1, 1)]))

    def test_keyword_style_definition_is_reported_where_it_starts(self):
        self.assertEqual(
            seen(Nam006, "function x1 {\n  :\n}\n"), (True, [(1, 1)])
        )

    def test_no_functions_means_not_applicable(self):
        self.assertEqual(seen(Nam006, "echo a\n"), (False, []))

    def test_the_message_names_the_word(self):
        outcome = Nam006().check(
            SourceFile("t.sh", named("get_xq_value").encode()), Thresholds()
        )
        self.assertIn("`xq`", outcome.findings[0].detail)


class Nam007Rule(unittest.TestCase):
    def test_each_vague_word_is_reported(self):
        words = (
            "stuff",
            "thing",
            "things",
            "foo",
            "bar",
            "baz",
            "qux",
            "misc",
            "util",
            "utils",
            "helper",
            "helpers",
            "func",
            "fn",
            "stub",
            "hack",
        )
        for word in words:
            with self.subTest(word=word):
                self.assertEqual(
                    seen(Nam007, named(f"get_{word}_value")), (True, [(1, 1)])
                )

    def test_only_whole_words_count(self):
        for name in (
            "list_utilities",
            "get_functions",
            "read_barcode",
            "show_stuffed_toys",
            "list_thingamajigs",
        ):
            with self.subTest(name=name):
                self.assertEqual(seen(Nam007, named(name)), (True, []))

    def test_tmp_and_temp_are_not_vague(self):
        self.assertEqual(seen(Nam007, named("make_tmp_dir")), (True, []))
        self.assertEqual(seen(Nam007, named("remove_temp_files")), (True, []))

    def test_the_word_may_be_first_or_last(self):
        self.assertEqual(seen(Nam007, named("stuff_count")), (True, [(1, 1)]))
        self.assertEqual(seen(Nam007, named("list_helpers")), (True, [(1, 1)]))

    def test_the_library_part_before_the_colons_counts(self):
        self.assertEqual(
            seen(Nam007, named("util::trim_text")), (True, [(1, 1)])
        )

    def test_the_canonical_names_pass(self):
        for name in (
            "log",
            "die",
            "usage",
            "main",
            "on_error",
            "start_run_log",
            "cleanup",
        ):
            with self.subTest(name=name):
                self.assertEqual(seen(Nam007, named(name)), (True, []))

    def test_no_functions_means_not_applicable(self):
        self.assertEqual(seen(Nam007, "echo a\n"), (False, []))


class Unu001Rule(unittest.TestCase):
    def test_read_in_arithmetic_and_in_a_subscript(self):
        self.assertEqual(
            seen(Unu001, 'n=1\ni=0\na=(x)\n(( n > 0 ))\necho "${a[i]}"\n'),
            (True, []),
        )

    def test_read_inside_a_here_document(self):
        self.assertEqual(
            seen(Unu001, "x=1\ncat <<EOF\n${x}\nEOF\n"), (True, [])
        )

    def test_read_only_in_a_test(self):
        self.assertEqual(seen(Unu001, "x=1\n[[ -v x ]]\n"), (True, []))

    def test_prefix_assignments_are_for_the_child(self):
        self.assertEqual(seen(Unu001, "LC_ALL=C sort f\n"), (False, []))

    def test_array_append_does_not_read(self):
        self.assertEqual(seen(Unu001, "a=()\na+=(x)\n"), (True, [(1, 1)]))

    def test_no_variables(self):
        self.assertEqual(seen(Unu001, "echo a\n"), (False, []))


class Unu002Rule(unittest.TestCase):
    def test_called_from_another_function(self):
        self.assertEqual(
            seen(Unu002, "f() {\n  :\n}\ng() {\n  f\n}\ng\n"), (True, [])
        )

    def test_named_in_a_trap_string(self):
        self.assertEqual(
            seen(Unu002, "h() {\n  :\n}\ntrap 'h \"${LINENO}\"' ERR\n"),
            (True, []),
        )

    def test_no_functions(self):
        self.assertEqual(seen(Unu002, "echo a\n"), (False, []))


class Unu003Rule(unittest.TestCase):
    def test_case_branch_after_terminator(self):
        self.assertEqual(
            seen(
                Unu003,
                "case x in\n  a)\n    return 1\n    echo a\n    ;;\nesac\n",
            ),
            (True, [(4, 5)]),
        )

    def test_terminator_with_a_condition_is_not_unconditional(self):
        self.assertEqual(
            seen(Unu003, "f() {\n  [[ -z x ]] && return 1\n  echo a\n}\n"),
            (False, []),
        )

    def test_nothing_to_check(self):
        self.assertEqual(seen(Unu003, "echo a\n"), (False, []))


class Stx001Rule(unittest.TestCase):
    def test_comments_do_not_matter(self):
        self.assertEqual(
            seen(
                Stx001,
                "set -Eeuo pipefail\n# note\n"
                + GUARD
                + "# note\nshopt -s inherit_errexit\n",
            ),
            (True, []),
        )

    def test_library_is_exempt(self):
        self.assertEqual(
            seen(
                Stx001, "# script-kind: library\nf() {\n  :\n}\nreadonly A=1\n"
            ),
            (False, []),
        )

    def test_statements_that_fit_nowhere_are_left_to_stx_002(self):
        self.assertEqual(
            seen(Stx001, "echo hi\nset -Eeuo pipefail\n"), (True, [])
        )


class Stx002Rule(unittest.TestCase):
    def test_export_other_than_the_pin(self):
        self.assertEqual(seen(Stx002, "export A=1\n"), (True, [(1, 1)]))

    def test_other_shopt_forms_are_left_to_opt_002(self):
        self.assertEqual(seen(Stx002, "shopt -s globstar\n"), (True, []))

    def test_library_is_exempt(self):
        self.assertEqual(
            seen(Stx002, "# script-kind: library\necho a\n"), (False, [])
        )


class Stx003Rule(unittest.TestCase):
    def test_comment_after_main_is_not_a_command(self):
        self.assertEqual(
            seen(Stx003, 'main() {\n  :\n}\nmain "$@"\n# end\n'), (True, [])
        )


class Stx004Rule(unittest.TestCase):
    def test_medium_needs_six_more(self):
        text = (
            "log() {\n  :\n}\ndie() {\n  :\n}\nusage() {\n  "
            ":\n}\nmain() {\n  trap x EXIT\n}\n"
        )
        self.assertEqual(seen(Stx004, text), (True, [(1, 1)] * 6))

    def test_library_has_no_tier(self):
        self.assertEqual(
            seen(Stx004, "# script-kind: library\necho a\n"), (False, [])
        )


class Stx005Rule(unittest.TestCase):
    def test_a_function_calling_itself_is_fine(self):
        self.assertEqual(
            seen(Stx005, "f() {\n  f\n}\ng() {\n  :\n}\n"), (True, [])
        )

    def test_one_function_only(self):
        self.assertEqual(seen(Stx005, "f() {\n  :\n}\n"), (False, []))


class Stx10xRules(unittest.TestCase):
    LIB = "# script-kind: library\n"

    def test_namespace_must_match_the_file(self):
        text = (
            self.LIB
            + "other::trim() {\n  :\n}\nstring_utils::pad() {\n  :\n}\n"
        )
        self.assertEqual(
            seen(Stx103, text, path="string-utils.sh"), (True, [(2, 1)])
        )

    def test_hyphenated_prefix_is_accepted(self):
        self.assertEqual(
            seen(
                Stx103,
                self.LIB + "string-utils::trim() {\n  :\n}\n",
                path="string-utils.sh",
            ),
            (True, []),
        )

    def test_the_namespace_drops_any_extension(self):
        text = self.LIB + "other::trim() {\n  :\n}\ntools::pad() {\n  :\n}\n"
        self.assertEqual(
            seen(Stx103, text, path="tools.bash"), (True, [(2, 1)])
        )

    def test_executables_are_exempt(self):
        for rule in (Stx101, Stx102, Stx103):
            self.assertEqual(seen(rule, "echo a\n"), (False, []))

    def test_set_inside_a_function_is_allowed(self):
        self.assertEqual(
            seen(Stx102, self.LIB + "f() {\n  set -- a\n}\n"), (True, [])
        )
