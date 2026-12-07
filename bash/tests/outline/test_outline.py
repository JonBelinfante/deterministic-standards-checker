# python-kind: test
"""Tests of what the tree says about the constructs.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v

Each scenario names the rule that depends on it.
"""

from pathlib import Path
import shutil
import sys
import unittest
from unittest import mock

from bashcheck.outline.dumping import dump
from bashcheck.outline.pieces import ParseError, Word
from tests.helpers import needs
from tests.outline.outline_support import (
    DATA,
    HERE,
    ROOT,
    fn,
    kinds,
    read,
    tree,
)
from tools import compare_shfmt


def read_path(path):
    """Read a file.

    Args:
        path: The path.

    Returns:
        The text.
    """
    return Path(path).read_text(encoding="utf-8")


def _pattern_texts(case):
    found = []
    for branch in case.branches:
        found += [part.text for part in branch.patterns]
    return found


class BlockStructure(unittest.TestCase):
    """The block tree itself (20 'Block tree' rules)."""

    def test_functions_are_found_in_all_three_spellings(self):  # STX, UNU-002
        parsed = tree("a() { :; }\nfunction b { :; }\nfunction c() { :; }\n")
        self.assertEqual(
            [
                (found.name, found.keyword_style)
                for found in kinds(parsed, "function")
            ],
            [("a", False), ("b", True), ("c", True)],
        )

    def test_elif_branches_belong_to_their_own_if(self):  # FLO-001, FLO-003
        parsed = tree(
            "if a; then b\nelif c; then d\nelse\n"
            "  if e; then f; elif g; then h; fi\nfi\n"
        )
        outer, inner = kinds(parsed, "if")
        self.assertEqual(
            [branch.kw for branch in outer.branches], ["if", "elif"]
        )
        self.assertIsNotNone(outer.else_body)
        self.assertEqual(
            [branch.kw for branch in inner.branches], ["if", "elif"]
        )
        self.assertIsNone(inner.else_body)  # the else belongs to the outer if

    def test_case_branches_and_patterns(self):  # FLO-004, CLI-003, CLI-008
        parsed = tree(
            'case "$1" in\n  -h | --help) a ;;\n  -*) b ;;\n  *) c ;;\nesac\n'
        )
        case = kinds(parsed, "case")[0]
        self.assertEqual(
            [
                [part.text for part in branch.patterns]
                for branch in case.branches
            ],
            [["-h", "--help"], ["-*"], ["*"]],
        )
        self.assertEqual(
            [branch.terminator for branch in case.branches], [";;", ";;", ";;"]
        )

    def test_nested_case_star_belongs_to_the_right_case(self):  # FLO-004
        parsed = tree(
            "case a in\n  x)\n    case b in\n      y) : ;;\n"
            "    esac\n    ;;\n  *) : ;;\nesac\n"
        )
        outer, inner = kinds(parsed, "case")
        self.assertEqual(_pattern_texts(outer), ["x", "*"])
        self.assertEqual(_pattern_texts(inner), ["y"])

    def test_empty_case_branch_is_visible(self):  # FLO-005
        parsed = tree("case a in\n  *) ;;\nesac\n")
        self.assertEqual(kinds(parsed, "case")[0].branches[0].body, [])

    def test_colon_only_branch_is_visible(self):  # FLO-005
        parsed = tree("if a; then\n  :\nfi\n")
        body = kinds(parsed, "if")[0].branches[0].body
        self.assertEqual([word.text for word in body[0].words_], [":"])

    def test_loop_body_excludes_inner_loop(self):  # FLO-008
        parsed = tree("while true; do\n  while a; do break; done\ndone\n")
        outer, inner = kinds(parsed, "while")
        direct = [
            child.words_[0].text
            for child in outer.body
            if child.kind == "simple"
        ]
        self.assertEqual(direct, [])  # the break is inside the inner loop only
        self.assertEqual(
            [child.words_[0].text for child in inner.body], ["break"]
        )

    def test_depth_counts_blocks_inside_a_function(self):  # LAY-007
        parsed = tree(
            "f() {\n  if a; then\n    for x in y; do\n"
            "      echo z\n    done\n  fi\n}\n"
        )
        echo = next(
            node
            for node in kinds(parsed, "simple")
            if node.words_[0].text == "echo"
        )
        self.assertEqual(echo.depth_in_function, 2)  # if -> for

    def test_function_body_does_not_count_as_a_level(self):  # LAY-007
        parsed = tree("f() {\n  echo z\n}\n")
        self.assertEqual(kinds(parsed, "simple")[0].depth_in_function, 0)

    def test_subshell_arithmetic_and_substitution_are_told_apart(
        self,
    ):  # SUB-001, SUB-002
        parsed = tree("( a )\n(( n = 1 ))\nx=$(b)\ny=$( (c) )\n( ( d ) )\n")
        self.assertEqual(
            len(kinds(parsed, "subshell")), 4
        )  # ( a ), ( c ), outer and inner of ( ( d ) )
        self.assertEqual(len(kinds(parsed, "arith")), 1)
        nested = [
            node
            for node in kinds(parsed, "subshell")
            if node.parent is not None and node.parent.kind == "subshell"
        ]
        self.assertEqual(len(nested), 1)

    def test_cd_inside_command_substitution_has_a_substitution_ancestor(
        self,
    ):  # SUB-001
        parsed = tree("x=$(cd /tmp && pwd)\ncd /\n")
        cds = [
            node
            for node in kinds(parsed, "simple")
            if node.words_ and node.words_[0].text == "cd"
        ]
        self.assertEqual(len(cds), 2)
        inside, outside = cds
        self.assertEqual(inside.parent.kind, "andor")
        self.assertEqual(outside.parent.kind, "script")

    def test_unconditional_return_ends_a_block(self):  # UNU-003
        parsed = tree("f() {\n  return 0\n  echo dead\n}\n")
        body = fn(parsed, "f").body_node.body
        self.assertEqual(
            [child.words_[0].text for child in body], ["return", "echo"]
        )

    def test_conditional_return_is_part_of_a_list(self):  # UNU-003
        parsed = tree("f() {\n  [[ -n x ]] && return 0\n  echo ok\n}\n")
        body = fn(parsed, "f").body_node.body
        self.assertEqual([child.kind for child in body], ["andor", "simple"])

    def test_top_level_statements_in_order(self):  # LAY-002, STX-001
        parsed = tree(
            'set -e\nreadonly A=1\nf() { :; }\ntrap f EXIT\nmain "$@"\n'
        )
        self.assertEqual(
            [node.kind for node in parsed.script.body],
            ["simple", "simple", "function", "simple", "simple"],
        )
        self.assertEqual(
            [node.line for node in parsed.script.body], [1, 2, 3, 4, 5]
        )

    def test_loop_as_pipeline_stage(self):  # PIP-006
        parsed = tree('cat f | while read -r l; do echo "$l"; done\n')
        pipe = kinds(parsed, "pipeline")[0]
        self.assertEqual(
            [stage.kind for stage in pipe.stages], ["simple", "while"]
        )


class WordsAndContext(unittest.TestCase):
    """Words broken into parts (QUO-001) and command words.

    The command words serve the 'complete command set' rules.
    """

    def parts(self, text, idx=0):
        parsed = tree(text)
        return [
            (part.kind, part.text)
            for part in kinds(parsed, "simple")[0].words_[idx].parts
        ]

    def test_quoted_and_unquoted_expansions_are_distinct(self):  # QUO-001
        self.assertEqual(self.parts('echo "${x}"', 1)[0][0], "dq")
        self.assertEqual(self.parts("echo ${x}", 1), [("param", "${x}")])

    def test_expansion_inside_double_quotes_is_inside_the_quote(
        self,
    ):  # QUO-001
        parsed = tree('echo "a ${x} b"')
        dq = kinds(parsed, "simple")[0].words_[1].parts[0]
        self.assertEqual(
            [part.kind for part in dq.inner], ["lit", "param", "lit"]
        )

    def test_single_quotes_hide_expansions(self):  # QUO-001, QUO-004
        self.assertEqual(self.parts("echo '${x}'", 1), [("sq", "'${x}'")])

    def test_command_substitution_has_its_own_commands(
        self,
    ):  # REQ-002, SUB-001
        parsed = tree('echo "$(date +%s)"')
        names = [node.words_[0].text for node in kinds(parsed, "simple")]
        self.assertEqual(names, ["echo", "date"])

    def test_substitution_inside_a_default_value(self):  # REQ-002
        parsed = tree('echo "${x:-$(hostname)}"')
        self.assertIn(
            "hostname",
            [node.words_[0].text for node in kinds(parsed, "simple")],
        )

    def test_assignment_prefix_is_not_the_command(self):  # REQ-002
        parsed = tree("A=1 B=2 make all")
        node = kinds(parsed, "simple")[0]
        self.assertEqual([word.text for word in node.assigns], ["A=1", "B=2"])
        self.assertEqual([word.text for word in node.words_], ["make", "all"])

    def test_assignment_only_has_no_command(self):  # REQ-002, UNU-001
        node = kinds(tree("x=1"), "simple")[0]
        self.assertEqual(node.words_, [])

    def test_declaration_arguments_are_words(self):  # QUO-001, NAM-003
        node = kinds(tree("local y=$x z"), "simple")[0]
        self.assertEqual(
            [word.text for word in node.words_], ["local", "y=$x", "z"]
        )

    def test_array_literal_elements(self):  # ARR-001
        node = kinds(tree('a=(x "$y" $(z))'), "simple")[0]
        arr = node.assigns[0].parts[-1]
        self.assertEqual(arr.kind, "array")
        self.assertEqual(len(arr.inner), 3)

    def test_redirect_targets_are_words(self):  # QUO-001
        node = kinds(tree("cat < $f > out 2>&1"), "simple")[0]
        self.assertEqual(
            [
                (redirect.op, redirect.fd, redirect.target.text)
                for redirect in node.redirs
            ],
            [("<", None, "$f"), (">", None, "out"), (">&", "2", "1")],
        )

    def test_regex_after_match_operator_may_hold_parentheses(self):  # QUO-005
        parsed = tree("[[ $a =~ ^(a|b)+$ && -n $b ]]")
        words = [
            word.text
            for word in kinds(parsed, "test")[0].items
            if isinstance(word, Word)
        ]
        self.assertIn("^(a|b)+$", words)

    def test_function_call_inside_condition(self):  # UNU-002, STX-005
        parsed = tree("if check_it; then :; fi\n")
        self.assertIn(
            "check_it",
            [node.words_[0].text for node in kinds(parsed, "simple")],
        )

    def test_arithmetic_is_not_a_command(self):  # QUO-001, UNU-001
        parsed = tree("(( n = ${#a[@]} + $# ))\nz=$(( n + 1 ))\n")
        self.assertEqual(len(kinds(parsed, "arith")), 1)
        self.assertEqual(
            [
                part.kind
                for part in kinds(parsed, "simple")[0].assigns[0].parts
            ],
            ["lit", "arith"],
        )


class HereDocsAndComments(unittest.TestCase):
    def test_quoted_delimiter_means_no_expansion(self):  # HDC-001
        redirect = kinds(tree("cat <<'EOF'\n$x\nEOF\n"), "simple")[0].redirs[0]
        self.assertTrue(redirect.heredoc["quoted"])
        self.assertIsNone(redirect.heredoc["parts"])

    def test_unquoted_delimiter_body_is_expanded(self):  # HDC-001, REQ-002
        parsed = tree("cat <<EOF\nnow $(date)\nEOF\n")
        redirect = kinds(parsed, "simple")[0].redirs[0]
        self.assertFalse(redirect.heredoc["quoted"])
        self.assertIn(
            "date", [node.words_[0].text for node in kinds(parsed, "simple")]
        )

    def test_body_lines_and_delimiter_line(self):  # HDC-002, HDC-004
        redirect = kinds(tree("cat <<EOF\none\ntwo\nEOF\n"), "simple")[
            0
        ].redirs[0]
        self.assertEqual(redirect.heredoc["body"], "one\ntwo\n")
        self.assertEqual(
            (redirect.heredoc["body_line"], redirect.heredoc["end_line"]),
            (2, 4),
        )

    def test_tab_stripping_form(self):  # HDC-002
        redirect = kinds(tree("cat <<-EOF\n\tone\n\tEOF\n"), "simple")[
            0
        ].redirs[0]
        self.assertTrue(redirect.heredoc["strip_tabs"])

    def test_text_in_body_is_not_code(self):  # BAN-001 and others
        parsed = tree("cat <<'EOF'\neval sudo `x`\nEOF\n")
        self.assertEqual(
            [node.words_[0].text for node in kinds(parsed, "simple")], ["cat"]
        )

    def test_two_heredocs_on_one_line(self):
        parsed = tree("cat <<A <<B\na\nA\nb\nB\n")
        bodies = [
            redirect.heredoc["body"]
            for redirect in kinds(parsed, "simple")[0].redirs
        ]
        self.assertEqual(bodies, ["a\n", "b\n"])

    def test_comments_have_position_and_kind(
        self,
    ):  # DOC-001, FMT-005, WSP-004
        parsed = tree("# top\nx=1 # trailing\n  # indented\n")
        self.assertEqual(
            [(item.line, item.col, item.own_line) for item in parsed.comments],
            [(1, 1, True), (2, 5, False), (3, 3, True)],
        )

    def test_hash_inside_word_or_string_is_not_a_comment(self):
        parsed = tree("echo a#b '#c' \"#d\" ${#x}\n")
        self.assertEqual(parsed.comments, [])

    def test_comment_text_with_quotes_does_not_break_parsing(self):
        tree("""# it's a "test" `x`\necho ok\n""")

    def test_columns_count_bytes(self):
        node = kinds(tree('echo "é" $x\n'), "simple")[0]
        self.assertEqual(node.words_[2].col, 11)


class Rejection(unittest.TestCase):
    """PRS-001: the file parses, or fails with a position."""

    def test_each_broken_file_is_rejected_with_a_position(self):
        for path in sorted(str(path) for path in DATA.glob("broken/*.sh")):
            with self.subTest(file=Path(path).name):
                with self.assertRaises(ParseError) as ctx:
                    tree(read_path(path))
                self.assertGreaterEqual(ctx.exception.line, 1)

    def test_valid_awkward_file_is_accepted(self):
        tree(read("valid", "tricky.sh"))

    def test_empty_file_and_comment_only_file(self):
        self.assertEqual(tree("").script.body, [])
        self.assertEqual(tree("# only a comment\n").script.body, [])

    def test_never_runs_anything(self):
        marker = HERE / "should-not-exist"
        tree(f"touch {marker}\n$(touch {marker})\n`touch {marker}`\n")
        self.assertFalse(marker.exists())

    def test_same_input_same_tree(self):
        text = read("valid", "tricky.sh")
        first = dump(tree(text).script)
        self.assertEqual(first, dump(tree(text).script))


@needs(
    shutil.which("shfmt"), "shfmt (the CI workflow installs version 3.14.1)"
)
class _ShfmtAgreement(unittest.TestCase):
    """Compare the outline with the parse of shfmt.

    It is an independent check: both report the same facts. Each check
    is its own test class, so the coverage run (covtrace) can give each
    to a different worker.
    """

    def _check(self, paths):
        self.assertTrue(paths)
        with mock.patch.object(sys, "argv", ["compare_shfmt", *paths]):
            self.assertEqual(compare_shfmt.main(), 0)


class AgreesWithShfmtOnAwkwardFiles(_ShfmtAgreement):
    """The two parsers agree on the awkward files."""

    def test_awkward_and_broken_files(self):
        self._check(sorted(str(path) for path in DATA.glob("*/*.sh")))


class AgreesWithShfmt(_ShfmtAgreement):
    """The two parsers agree on every script in the project."""

    def test_every_shell_file_in_the_project(self):
        paths = []
        for top in ("testdata", "standard"):
            paths += [str(path) for path in (ROOT / top).rglob("*.sh")]
        # `coproc cmd` is a keyword to shfmt; the outline sees an
        # ordinary command called coproc, which is all SUB-003 needs an
        # indented closing delimiter leaves the here-document open for
        # shfmt; the outline reads it as the closer (HDC-002)
        unlike = (
            str(Path("BSH-SUB-003", "fail", "coproc.sh")),
            str(Path("BSH-HDC-002", "fail", "indented-closer.sh")),
        )
        paths = [path for path in paths if not path.endswith(unlike)]
        self._check(sorted(paths))
