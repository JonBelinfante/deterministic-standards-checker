# python-kind: test
"""Tests for the parts of LIB-006 and INT-003 the golden samples miss.

Decision 030. The golden samples show each clause; these cases show the
two branches that need a file of a particular shape.
"""

from pathlib import Path
import unittest

from bashcheck.rules.int_prompts import Int003
from bashcheck.rules.lib_interactive import Lib006
from tests.helpers import TESTDATA
from tests.rules.lib_support import seen


HEAD = (
    "# script-kind: executable\n# Interactive: yes\n# Purpose: Ask.\n\n"
    'readonly SCRIPT_NAME="${0##*/}"\n'
    'readonly SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"\n\n'
    'source "${SCRIPT_DIR}runtime.sh"\n'
    'source "${SCRIPT_DIR}interactive.sh"\n\n'
)


def library_text() -> str:
    """Return the text of the reference interactive.sh.

    Returns:
        The script text.
    """
    path = Path(TESTDATA, "comfort", "interactive.sh")
    return path.read_text(encoding="utf-8")


class Lib006Rule(unittest.TestCase):
    def test_the_file_must_say_it_is_a_library(self):
        text = library_text().replace(
            "# script-kind: library", "# script-kind: executable"
        )
        self.assertEqual(
            seen(Lib006, text, "interactive.sh"), (True, [(1, 1)])
        )


class Int003Rule(unittest.TestCase):
    def test_a_case_with_other_options_is_not_a_yes_option(self):
        text = (
            HEAD
            + 'case "${1:-}" in\n  --help)\n    :\n    ;;\n'
            + "  *)\n    :\n    ;;\nesac\n"
            + "confirm \"${assume_yes}\" 'Go?'\n"
        )
        applicable, found = seen(Int003, text)
        self.assertEqual((applicable, len(found)), (True, 1))
