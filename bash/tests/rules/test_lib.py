# python-kind: test
"""Tests for LIB-001 to LIB-005 (lib.py).

Also the library parts of REQ-002, STX-001 and CFG-008 (decision 021).
"""
from pathlib import Path
import unittest

from bashcheck.config import Thresholds
from bashcheck.libraries import is_library_call
from bashcheck.rules.cfg_loading import Cfg008
from bashcheck.rules.cfg_paths import Cfg005
from bashcheck.rules.err_recovery import Err007
from bashcheck.rules.flo_loops import Flo006
from bashcheck.rules.lib import Lib001, Lib002, Lib003
from bashcheck.rules.lib_runtime import Lib004, Lib005
from bashcheck.rules.obs import Obs002
from bashcheck.rules.req import Req002
from bashcheck.rules.stx_library import Stx101, Stx103
from bashcheck.tier import missing_functions, tier_of
from tests.helpers import TESTDATA, run_rule, source

NAME = 'readonly SCRIPT_NAME="${0##*/}"\n'
DIR = 'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\n'
LIB_DIR = 'readonly LIB_DIR="${LIB_DIR:-}"\n'


def seen(rule, text, path=None):
    """Run one rule on a script text.

    Args:
        rule: The rule class to run.
        text: The script text.
        path: The file name to judge it under.

    Returns:
        Whether the rule applied, and each finding as (line, column).
    """
    outcome = (
        run_rule(rule, text)
        if path is None
        else rule().check(source(text, path), Thresholds())
    )
    return outcome.applicable, [
        (finding.line, finding.column) for finding in outcome.findings
    ]


class Lib001Rule(unittest.TestCase):
    def test_every_permitted_shape_of_a_path_relative_to_the_current_directory(
        self,
    ):
        for path in (
            "./a.sh",
            "../a.sh",
            "./x/a.sh",
            "../../x/y-z/lib_1/a-b.sh",
            "./././a.sh",
            "./x/../y/a.sh",
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    seen(Lib001, f"source '{path}'\n"), (True, [])
                )

    def test_each_permitted_shape_of_a_script_or_environment_path(self):
        """Check each permitted shape of a script or environment path.

        Check that every permitted shape of a path relative to the
        script or an environment directory.
        """
        for path in (
            "${SCRIPT_DIR}a.sh",
            "${SCRIPT_DIR}./a.sh",
            "${SCRIPT_DIR}../x/a.sh",
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    seen(Lib001, NAME + DIR + f'source "{path}"\n'), (True, [])
                )
        for path in (
            "${LIB_DIR}/a.sh",
            "${LIB_DIR}/../x/a.sh",
            "${LIB_DIR}/x/y/a-b.sh",
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    seen(Lib001, LIB_DIR + f'source "{path}"\n'), (True, [])
                )

    def test_shapes_that_are_not_permitted(self):
        for path in (
            "a.sh",
            "/abs/a.sh",
            "./a",
            "./a.sh.bak",
            "./A.sh",
            "./a b.sh",
            "./a_b.sh",
            "./.hidden/a.sh",
            "./.../a.sh",
            "./x//a.sh",
            "$HOME/a.sh",
            "./a.sh;x",
            "",
            "./a.lib.sh",
            "~/a.sh",
            "${SCRIPT_DIR}/a.sh",
            "${SCRIPT_DIR}",
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    seen(Lib001, NAME + DIR + f'source "{path}"\n'),
                    (True, [(3, 1)]),
                )

    def test_a_path_relative_to_the_current_directory_is_single_quoted(self):
        self.assertEqual(seen(Lib001, 'source "./a.sh"\n'), (True, [(1, 1)]))
        self.assertEqual(seen(Lib001, "source './a.sh'\n"), (True, []))

    def test_the_directory_variable_must_end_in_dir_and_be_imported(self):
        self.assertEqual(
            seen(Lib001, 'source "${LIB_DIR}/a.sh"\n'), (True, [(1, 1)])
        )  # not imported
        self.assertEqual(
            seen(
                Lib001,
                'readonly LIB_DIR="${LIB_DIR:-x}"\nsource "${LIB_DIR}/a.sh"\n',
            ),
            (True, []),
        )
        self.assertEqual(
            seen(
                Lib001, 'readonly LIBS="${LIBS:-x}"\nsource "${LIBS}/a.sh"\n'
            ),
            (True, [(2, 1)]),
        )  # no _DIR
        self.assertEqual(
            seen(Lib001, 'readonly LIB_DIR="x"\nsource "${LIB_DIR}/a.sh"\n'),
            (True, [(2, 1)]),
        )  # not an import form
        self.assertEqual(
            seen(
                Lib001,
                'readonly lib_dir="${lib_dir:-}"\nsource "${lib_dir}/a.sh"\n',
            ),
            (True, [(2, 1)]),
        )

    def test_single_quotes_and_the_dot_command_are_reported(self):
        self.assertEqual(
            seen(Lib001, "source '${SCRIPT_DIR}a.sh'\n"), (True, [(1, 1)])
        )
        self.assertEqual(seen(Lib001, ". './a.sh'\n"), (True, [(1, 1)]))

    def test_nested_imports(self):
        self.assertEqual(
            seen(Lib001, "if true; then\n  source './a.sh'\nfi\n"),
            (True, [(2, 3)]),
        )
        self.assertEqual(
            seen(Lib001, "a() {\n  . './a.sh'\n}\n"), (True, [(2, 3)])
        )

    def test_the_configuration_file_line_is_not_an_import(self):
        self.assertEqual(
            seen(
                Lib001,
                '[[ -z "${CONFIG_FILE}" ]] || source "${CONFIG_FILE}"\n',
            ),
            (False, []),
        )

    def test_a_library_and_a_script_with_no_import_are_not_applicable(self):
        self.assertEqual(
            seen(Lib001, '# script-kind: library\nsource "./a.sh"\n'),
            (False, []),
        )
        self.assertEqual(seen(Lib001, "echo a\n"), (False, []))


class Lib002Rule(unittest.TestCase):
    def test_the_standard_declaration_is_accepted(self):
        self.assertEqual(
            seen(Lib002, NAME + DIR + 'source "${SCRIPT_DIR}a.sh"\n'),
            (True, []),
        )

    def test_other_forms(self):
        for form in (
            'readonly SCRIPT_DIR="${0%/*}"',
            'SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"',
            'readonly SCRIPT_DIR="$(dirname "$0")"',
            'readonly -r SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"',
        ):
            with self.subTest(form=form):
                found = seen(
                    Lib002, NAME + form + '\nsource "${SCRIPT_DIR}a.sh"\n'
                )
                self.assertTrue(found[0])

    def test_a_declaration_with_a_trailing_command_is_not_the_standard_one(
        self,
    ):
        self.assertEqual(
            seen(Lib002, NAME + DIR.strip() + " extra\n"), (True, [(2, 1)])
        )

    def test_without_a_script_name_there_is_no_ordering_to_check(self):
        self.assertEqual(
            seen(Lib002, DIR + 'source "${SCRIPT_DIR}a.sh"\n'), (True, [])
        )

    def test_a_script_that_imports_in_other_ways_needs_no_script_dir(self):
        self.assertEqual(seen(Lib002, "source './a.sh'\n"), (False, []))
        self.assertEqual(
            seen(Lib002, LIB_DIR + 'source "${LIB_DIR}/a.sh"\n'), (False, [])
        )


class LibraryPartsOfOlderRules(unittest.TestCase):
    def test_cfg_008_passes_a_correct_import_but_reports_another_source(self):
        """Check cfg 008 passes a correct import but reports another.

        Check that cfg 008 leaves a correct import alone but still
        reports another source.
        """
        self.assertEqual(
            seen(
                Cfg008,
                NAME + DIR + "source \"${SCRIPT_DIR}a.sh\"\nsource './b.sh'\n",
            ),
            (False, []),
        )
        self.assertEqual(
            set(
                seen(
                    Cfg008,
                    NAME
                    + DIR
                    + 'source "${SCRIPT_DIR}a.sh"\nsource other.sh\n',
                )[1]
            ),
            {(4, 1)},
        )

    def test_req_002_counts_a_call_into_an_imported_library_as_internal(self):
        listed = "# Requires: awk\n"
        imported = "source './text-tools.sh'\nawk 1 f\n"
        self.assertEqual(
            seen(Req002, listed + imported + "text_tools::trim x\n"),
            (True, []),
        )
        self.assertEqual(
            seen(Req002, listed + imported + "other_lib::trim x\n")[1],
            [(4, 1)],
        )  # not imported: external
        self.assertEqual(
            seen(Req002, listed + imported + "text_tools:: x\n")[1], [(4, 1)]
        )  # no function name

    def test_req_002_finds_the_prefix_for_each_form_of_import(self):
        for line in (
            "source './common/text-tools.sh'",
            'source "${SCRIPT_DIR}../c/text-tools.sh"',
        ):
            with self.subTest(line=line):
                self.assertEqual(
                    seen(
                        Req002,
                        "# Requires: awk\n"
                        + line
                        + "\nawk 1 f\ntext_tools::trim x\n",
                    ),
                    (True, []),
                )
        text = (
            "# Requires: awk\n"
            + LIB_DIR
            + 'source "${LIB_DIR}/text-tools.sh"\nawk 1 '
            "f\ntext_tools::trim x\n"
        )
        self.assertEqual(seen(Req002, text), (True, []))

    def test_the_prefix_is_the_file_name_with_hyphens_written_as_underscores(
        self,
    ):
        self.assertTrue(is_library_call("text_tools::trim", {"text_tools"}))
        self.assertFalse(is_library_call("text-tools::trim", {"text_tools"}))
        self.assertFalse(is_library_call("trim", {"text_tools"}))


LIBRARY = "# script-kind: library\n# Purpose: x\n# Requires: none\n"


def library(depends, body):
    """Return a library script with this dependency line and body.

    Args:
        depends: The Depends value, or None for no line.
        body: The text after the header.

    Returns:
        The script text.
    """
    return (
        LIBRARY
        + ("# Depends: " + depends + "\n" if depends is not None else "")
        + "\n"
        + body
    )


CALL = "# Say it.\ntext_tools::say() {\n  other_lib::upper x\n}\n"


class Lib003Rule(unittest.TestCase):
    def test_a_declared_and_called_stem(self):
        self.assertEqual(
            seen(Lib003, library("other_lib", CALL), "text-tools.sh"),
            (True, []),
        )

    def test_a_call_that_is_not_declared_is_reported_at_the_call(self):
        self.assertEqual(
            seen(Lib003, library(None, CALL), "text-tools.sh"),
            (True, [(7, 3)]),
        )

    def test_a_stem_declared_but_not_called(self):
        self.assertEqual(
            seen(
                Lib003,
                library(
                    "other_lib", "# Say it.\ntext_tools::say() {\n  :\n}\n"
                ),
                "text-tools.sh",
            ),
            (True, [(4, 1)]),
        )

    def test_the_library_own_calls_are_not_dependences(self):
        text = library(
            None, "# Say it.\ntext_tools::say() {\n  text_tools::other\n}\n"
        )
        self.assertEqual(seen(Lib003, text, "text-tools.sh"), (False, []))
        self.assertEqual(seen(Lib003, text, "text_tools.sh"), (False, []))

    def test_the_own_stem_may_not_be_listed(self):
        text = library(
            "text_tools",
            "# Say it.\ntext_tools::say() {\n  text_tools::other\n}\n",
        )
        self.assertEqual(
            seen(Lib003, text, "text-tools.sh"), (True, [(4, 1), (4, 1)])
        )

    def test_order_repeats_and_form(self):
        body = "# Say it.\ntext_tools::say() {\n  a_lib::f\n  b_lib::f\n}\n"
        self.assertEqual(
            seen(Lib003, library("a_lib b_lib", body), "text-tools.sh"),
            (True, []),
        )
        self.assertEqual(
            seen(Lib003, library("b_lib a_lib", body), "text-tools.sh"),
            (True, [(4, 1)]),
        )
        self.assertEqual(
            seen(Lib003, library("a_lib a_lib b_lib", body), "text-tools.sh"),
            (True, [(4, 1)]),
        )
        self.assertEqual(
            seen(Lib003, library("A-lib b_lib", body), "text-tools.sh")[1][0],
            (4, 1),
        )

    def test_an_empty_line_is_reported(self):
        self.assertEqual(
            seen(
                Lib003,
                library("", "# Say it.\ntext_tools::say() {\n  :\n}\n"),
                "text-tools.sh",
            ),
            (True, [(4, 1)]),
        )

    def test_an_executable_has_no_depends_line(self):
        text = (
            "#!/usr/bin/env bash\n# script-kind: executable\n# "
            "Purpose: x\n# Requires: none\n# Depends: a_lib\n"
        )
        self.assertEqual(seen(Lib003, text), (True, [(5, 1)]))
        self.assertEqual(
            seen(Lib003, text.replace("# Depends: a_lib\n", "")), (False, [])
        )

    def test_the_call_is_not_an_external_command_in_a_library(self):
        self.assertEqual(
            seen(Req002, library("other_lib", CALL), "text-tools.sh"),
            (True, []),
        )
        self.assertEqual(
            seen(Req002, library(None, CALL), "text-tools.sh"), (True, [])
        )

    def test_a_library_may_call_log_and_die(self):
        text = library(
            None,
            "# Say it.\ntext_tools::say() {\n  log INFO x\n  die 1 'no'\n}\n",
        )
        self.assertEqual(seen(Req002, text, "text-tools.sh"), (True, []))

    def test_the_same_call_in_an_executable_is_external(self):
        text = (
            "#!/usr/bin/env bash\n# script-kind: executable\n# "
            "Requires: none\nother_lib::upper x\n"
        )
        self.assertEqual(seen(Req002, text), (True, [(4, 1)]))


def runtime_text():
    """Return the text of the reference runtime.sh.

    Returns:
        The script text.
    """
    return Path(TESTDATA, "comfort", "runtime.sh").read_text(encoding="utf-8")


class Lib004Rule(unittest.TestCase):
    def test_the_standard_text_is_accepted_in_any_folder(self):
        for path in ("runtime.sh", "lib/runtime.sh", "a/b/runtime.sh"):
            with self.subTest(path=path):
                self.assertEqual(
                    seen(Lib004, runtime_text(), path), (True, [])
                )

    def test_comments_and_blank_lines_are_not_compared(self):
        text = runtime_text().replace(
            "declare RUN_LOG=''", "# a note\n\n\ndeclare RUN_LOG=''"
        )
        self.assertEqual(seen(Lib004, text, "runtime.sh"), (True, []))

    def test_other_names_are_not_judged(self):
        self.assertEqual(
            seen(Lib004, runtime_text() + "evil\n", "my-runtime.sh"),
            (False, []),
        )
        self.assertEqual(
            seen(Lib004, "echo hi\n", "runtime.sh.txt"), (False, [])
        )

    def test_a_changed_line_is_reported_where_it_is(self):
        lines = runtime_text().split("\n")
        at = next(
            index
            for index, line in enumerate(lines)
            if line.strip() == 'exit "${status}"'
        )
        lines[at] = "  exit 1"
        self.assertEqual(
            seen(Lib004, "\n".join(lines), "runtime.sh"), (True, [(at + 1, 1)])
        )

    def test_a_missing_function_and_an_extra_line(self):
        text = runtime_text()
        cut = text[: text.index("# Record how the run ended")]
        self.assertEqual(seen(Lib004, cut, "runtime.sh")[0], True)
        self.assertEqual(len(seen(Lib004, cut, "runtime.sh")[1]), 1)
        extra = runtime_text() + "echo extra\n"
        self.assertEqual(
            seen(Lib004, extra, "runtime.sh")[1], [(extra.count("\n"), 1)]
        )

    def test_it_must_be_declared_a_library(self):
        text = runtime_text().replace(
            "script-kind: library", "script-kind: executable"
        )
        self.assertEqual(seen(Lib004, text, "runtime.sh"), (True, [(1, 1)]))

    def test_the_other_rules_leave_it_alone(self):

        for rule in (Cfg005, Flo006, Stx101, Stx103):
            with self.subTest(rule=rule.__name__):
                self.assertEqual(
                    seen(rule, runtime_text(), "runtime.sh")[1], []
                )
        # under another name the same text is judged as any library
        self.assertNotEqual(seen(Stx103, runtime_text(), "other.sh")[1], [])


HEAD = (
    'readonly SCRIPT_NAME="${0##*/}"\nreadonly '
    'SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\n\n'
)


class Lib005Rule(unittest.TestCase):
    def test_the_fixed_form_first_and_once(self):
        text = (
            HEAD + 'source "${SCRIPT_DIR}runtime.sh"\nsource '
            '"${SCRIPT_DIR}../common/text-tools.sh"\n'
        )
        self.assertEqual(seen(Lib005, text), (True, []))

    def test_every_other_form_is_reported(self):
        for line in (
            "source './runtime.sh'",
            'source "${SCRIPT_DIR}lib/runtime.sh"',
            'source "${LIB_DIR}/runtime.sh"',
            '. "${SCRIPT_DIR}runtime.sh"',
            'source "${SCRIPT_DIR}runtime.sh" 2> /dev/null',
        ):
            with self.subTest(line=line):
                self.assertEqual(
                    seen(Lib005, HEAD + line + "\n"), (True, [(4, 1)])
                )

    def test_it_is_the_first_import_and_there_is_one(self):
        other = 'source "${SCRIPT_DIR}other.sh"\n'
        runtime = 'source "${SCRIPT_DIR}runtime.sh"\n'
        self.assertEqual(
            seen(Lib005, HEAD + other + runtime), (True, [(4, 1)])
        )
        self.assertEqual(
            seen(Lib005, HEAD + runtime + runtime), (True, [(5, 1)])
        )

    def test_what_the_import_supplies_is_not_defined_again(self):
        imported = HEAD + 'source "${SCRIPT_DIR}runtime.sh"\n'
        self.assertEqual(
            seen(Lib005, imported + "\n# Log.\nlog() {\n  :\n}\n"),
            (True, [(7, 1)]),
        )
        self.assertEqual(
            seen(Lib005, imported + "\n# Clean up.\ncleanup() {\n  :\n}\n"),
            (True, [(7, 1)]),
        )
        self.assertEqual(
            seen(
                Lib005,
                imported + 'readonly RUN_LOG_DIR="${RUN_LOG_DIR:-/tmp}"\n',
            ),
            (True, [(5, 1)]),
        )
        self.assertEqual(
            seen(Lib005, imported + "readonly INTEGER_PATTERN='^[0-9]+$'\n"),
            (True, [(5, 1)]),
        )
        self.assertEqual(
            seen(Lib005, imported + "\n# Mine.\ncheck_things() {\n  :\n}\n"),
            (True, []),
        )

    def test_without_the_import_a_script_may_carry_the_blocks(self):
        self.assertEqual(
            seen(Lib005, HEAD + "# Log.\nlog() {\n  :\n}\n"), (False, [])
        )

    def test_no_import_and_libraries_are_not_applicable(self):
        self.assertEqual(
            seen(Lib005, HEAD + 'source "${SCRIPT_DIR}other.sh"\n'),
            (False, []),
        )
        self.assertEqual(
            seen(
                Lib005,
                "# script-kind: library\n# Purpose: x\n# Requires: none\n",
            ),
            (False, []),
        )


class RuntimeImportInOtherRules(unittest.TestCase):
    """A script that imports runtime.sh.

    A script that imports runtime.sh is not asked for what the import
    supplies, and may not redefine it.
    """

    IMPORT = HEAD + 'source "${SCRIPT_DIR}runtime.sh"\n'

    def test_log_and_die_are_not_external_commands(self):
        text = (
            "# Requires: none\n"
            + self.IMPORT
            + "f() {\n  log INFO x\n  die 1 y\n}\n"
        )
        self.assertEqual(seen(Req002, text), (True, []))
        self.assertEqual(
            seen(Req002, "# Requires: none\nf() {\n  log INFO x\n}\n")[1],
            [(3, 3)],
        )

    def test_the_state_it_declares_is_not_declared_again(self):
        self.assertEqual(
            seen(Obs002, self.IMPORT + "f() {\n  log INFO x\n}\n"), (True, [])
        )
        self.assertEqual(
            seen(Obs002, self.IMPORT + "declare RUN_LOG=''\n")[1], [(5, 9)]
        )
        self.assertEqual(
            seen(Err007, self.IMPORT + "f() {\n  :\n}\n"), (True, [])
        )
        self.assertEqual(
            seen(Err007, self.IMPORT + "declare -a CLEANUP_PATHS=()\n")[1],
            [(5, 1)],
        )

    def test_the_import_makes_a_script_medium_and_supplies_its_functions(self):
        text = (
            self.IMPORT
            + "\n# Usage.\nusage() {\n  :\n}\n\n# Entry.\nmain() {\n  :\n}\n"
        )
        file = source(text)
        self.assertEqual(tier_of(file, 20, 99), "medium")
        self.assertEqual(missing_functions(file, "medium"), [])
        self.assertEqual(
            missing_functions(source("main() {\n  :\n}\n"), "medium"),
            [
                "log",
                "die",
                "usage",
                "on_error",
                "start_run_log",
                "end_run_log",
                "cleanup",
                "on_signal",
                "trap_signals",
            ],
        )
