# python-kind: test
"""Tests for LIB-001 and LIB-002 (bashcheck/rules/lib.py).

Also the library parts of REQ-002, STX-001 and CFG-008 (decision 021).
"""

import unittest

from bashcheck.libraries import is_library_call
from bashcheck.rules.cfg_loading import Cfg008
from bashcheck.rules.lib import Lib001, Lib002
from bashcheck.rules.req import Req002
from tests.rules.lib_support import seen


NAME = 'readonly SCRIPT_NAME="${0##*/}"\n'

DIR = 'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\n'

LIB_DIR = 'readonly LIB_DIR="${LIB_DIR:-}"\n'


class Lib001Rule(unittest.TestCase):
    def test_every_part_of_the_path_must_be_permitted(self):
        for path, found in (
            ("./a/../b-1_c/d.sh", []),
            ("./a//d.sh", [(1, 1)]),
            ("./A/d.sh", [(1, 1)]),
            ("./a/d_e.sh", [(1, 1)]),
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    seen(Lib001, f"source '{path}'\n"), (True, found)
                )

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
