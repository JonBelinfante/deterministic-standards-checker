# python-kind: test
"""Tests for ARR-001 to ARR-006 (bashcheck/rules/arr.py)."""
import unittest

from bashcheck.rules.arr import Arr001, Arr002
from bashcheck.rules.arr_declared import Arr003, Arr004, Arr005, Arr006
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


class Arr001Rule(unittest.TestCase):
    def test_arithmetic_and_backticks_in_elements(self):
        self.assertEqual(
            seen(Arr001, "a=($((1+2)) `x`)\n"), (True, [(1, 4), (1, 13)])
        )

    def test_quoted_command_substitution_is_one_element(self):
        self.assertEqual(seen(Arr001, 'a=("$(ls)")\n'), (True, []))

    def test_append_form(self):
        self.assertEqual(seen(Arr001, "a+=($x)\n"), (True, [(1, 5)]))

    def test_mapfile_t_in_a_bundle(self):
        self.assertEqual(
            seen(
                Arr001,
                'if [[ -n "${o}" ]]; then\n  mapfile -t -d "" a '
                '<<< "${o}"\nfi\n',
            ),
            (True, []),
        )

    def test_mapfile_from_a_file_needs_no_emptiness_test(self):
        self.assertEqual(seen(Arr001, "mapfile -t a < file\n"), (True, []))

    def test_readarray(self):
        self.assertEqual(seen(Arr001, "readarray a < f\n"), (True, [(1, 1)]))

    def test_index_assignment_elements(self):
        self.assertEqual(seen(Arr001, 'a=([0]=x [1]="y")\n'), (True, []))

    def test_no_arrays(self):
        self.assertEqual(seen(Arr001, "echo $x\n"), (False, []))


class Arr002Rule(unittest.TestCase):
    def test_not_an_array(self):
        self.assertEqual(seen(Arr002, "x=1\necho ${x[*]} $x\n"), (False, []))

    def test_length_and_keys_unquoted(self):
        self.assertEqual(
            seen(
                Arr002,
                "a=(x)\n(( ${#a[@]} > 0 ))\nfor k in ${!a[@]}; "
                "do\n  :\ndone\n",
            ),
            (True, []),
        )

    def test_indexed_element(self):
        self.assertEqual(
            seen(Arr002, 'a=(x)\necho "${a[1]}" "${a[$i]}"\n'), (True, [])
        )

    def test_slice_must_be_quoted(self):
        self.assertEqual(
            seen(Arr002, 'a=(x)\necho "${a[@]:1}" ${a[@]:1}\n'),
            (True, [(2, 18)]),
        )

    def test_braces_without_subscript(self):
        self.assertEqual(
            seen(Arr002, 'a=(x)\necho "${a}"\n'), (True, [(2, 7)])
        )

    def test_name_taken_from_mapfile(self):
        self.assertEqual(
            seen(Arr002, 'mapfile -t l < f\necho "${l[*]}"\n'),
            (True, [(2, 7)]),
        )


class Arr003Rule(unittest.TestCase):
    def test_declared_at_top_for_use_in_a_function(self):
        self.assertEqual(
            seen(Arr003, "declare -a A=()\nf() {\n  A+=(x)\n}\n"), (True, [])
        )

    def test_declared_in_another_function_does_not_count(self):
        self.assertEqual(
            seen(Arr003, "g() {\n  local -a a=()\n}\nf() {\n  a=(x)\n}\n"),
            (True, [(5, 3)]),
        )

    def test_declared_after_use(self):
        self.assertEqual(
            seen(Arr003, "a=(x)\ndeclare -a a=()\n"), (True, [(1, 1)])
        )

    def test_readonly_with_a(self):
        self.assertEqual(seen(Arr003, "readonly -a A=(x)\n"), (True, []))

    def test_no_arrays(self):
        self.assertEqual(seen(Arr003, "x=1\n"), (False, []))


class Arr004Rule(unittest.TestCase):
    def test_readonly_associative(self):
        self.assertEqual(seen(Arr004, "readonly -A M=([a]=1)\n"), (True, []))

    def test_readonly_inside_a_function(self):
        self.assertEqual(
            seen(Arr004, "f() {\n  readonly -a x=(a)\n}\n"), (True, [(2, 3)])
        )

    def test_plain_array_in_a_function_is_arr_003s(self):
        self.assertEqual(seen(Arr004, "f() {\n  x=(a)\n}\n"), (True, []))

    def test_cleanup_paths_exception_is_only_the_name(self):
        self.assertEqual(
            seen(Arr004, "declare -a OTHER=()\n"), (True, [(1, 1)])
        )


class Arr005Rule(unittest.TestCase):
    def test_variable_that_is_not_a_command(self):
        self.assertEqual(seen(Arr005, 'echo "${x}" $y\n'), (True, []))

    def test_unquoted_array_expansion_is_not_the_form(self):
        self.assertEqual(seen(Arr005, "${cmd[@]}\n"), (True, [(1, 1)]))

    def test_assignment_only(self):
        self.assertEqual(seen(Arr005, "x=1\n"), (False, []))

    def test_prefix_assignment_then_variable(self):
        self.assertEqual(seen(Arr005, "A=1 $cmd\n"), (True, [(1, 5)]))

    def test_command_substitution_in_command_position_is_not_a_parameter(self):
        self.assertEqual(seen(Arr005, "$(which x) --help\n"), (True, []))


class Arr006Rule(unittest.TestCase):
    def test_prefix_to_read_with_other_assignments(self):
        self.assertEqual(
            seen(Arr006, 'A=1 IFS=, read -r x <<< "${y}"\n'), (True, [])
        )

    def test_declare_ifs(self):
        self.assertEqual(seen(Arr006, "declare IFS=,\n"), (True, [(1, 9)]))

    def test_other_names(self):
        self.assertEqual(seen(Arr006, "IFSX=1\n"), (False, []))
