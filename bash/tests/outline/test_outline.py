# python-kind: test
"""Tests of what the tree says about the constructs.

Run from the repository root:

    python3 -B -m unittest discover -s tests -t . -v

Each scenario names the rule that depends on it.
"""
import itertools
from pathlib import Path
import shutil
import sys
import unittest
from unittest import mock

from bashcheck import outline
from tests.helpers import needs
from tools import compare_shfmt

HERE = Path(__file__).absolute().parent
ROOT = HERE.parents[1]
DATA = ROOT / "tests" / "data"


def read(*parts):
    """Read a file of the test data.

    Args:
        *parts: The path below the data folder.

    Returns:
        The text.
    """
    return DATA.joinpath(*parts).read_text(encoding="utf-8")


def read_path(path):
    """Read a file.

    Args:
        path: The path.

    Returns:
        The text.
    """
    return Path(path).read_text(encoding="utf-8")


def tree(text):
    """Parse a text.

    Args:
        text: The text.

    Returns:
        The outline.
    """
    return outline.parse(text)


def kinds(parsed, kind):
    """Find the nodes of one kind.

    Args:
        parsed: The outline.
        kind: The kind.

    Returns:
        The nodes.
    """
    return [node for node in parsed.walk() if node.kind == kind]


def fn(parsed, name):
    """Find a function by its name.

    Args:
        parsed: The outline.
        name: The name.

    Returns:
        The function node.
    """
    return next(
        node for node in kinds(parsed, "function") if node.name == name
    )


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
            if isinstance(word, outline.Word)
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


class RecordedFacts(unittest.TestCase):
    """Facts the whitespace and layout rules read.

    They are where keywords, semicolons and tokens are.
    """

    def test_where_then_and_else_and_fi_are(self):  # WSP-002, LAY-003, LAY-004
        parsed = tree("if a\nthen\n  b\nelif c; then\n  d\nelse\n  e\nfi\n")
        node = kinds(parsed, "if")[0]
        self.assertEqual(
            [branch.then_pos for branch in node.branches], [(2, 1), (4, 9)]
        )
        self.assertEqual((node.else_pos, node.close), ((6, 1), (8, 1)))

    def test_where_do_and_done_are(self):  # WSP-002, LAY-003
        parsed = tree("while a\ndo\n  b\ndone\nfor i in 1; do\n  c\ndone\n")
        loops = [
            node for node in parsed.walk() if node.kind in ("while", "for")
        ]
        self.assertEqual(
            [(node.do_pos, node.close) for node in loops],
            [((2, 1), (4, 1)), ((5, 13), (7, 1))],
        )

    def test_the_semicolon_that_ends_a_statement(self):  # LAY-004
        parsed = tree("a; b\nc &\nd\n")
        first, second, third, fourth = (
            parsed.script.body[0],
            parsed.script.body[1],
            parsed.script.body[2],
            parsed.script.body[3],
        )
        self.assertEqual(
            (
                first.semicolon,
                second.semicolon,
                third.semicolon,
                fourth.semicolon,
            ),
            ((1, 2), None, None, None),
        )
        self.assertTrue(third.background)

    def test_semicolons_are_listed_but_not_double_semicolons(self):  # FMT-008
        self.assertEqual(
            tree("a; b\ncase x in a) : ;; esac\n").semicolons, [(1, 2)]
        )

    def test_the_position_of_the_closing_double_bracket(self):  # WSP-005
        node = kinds(tree("[[ -n x ]]\n"), "test")[0]
        self.assertEqual((node.line, node.col, node.close), (1, 1, (1, 9)))

    def test_tokens_have_file_offsets_and_nested_ones_are_in_their_own_row(
        self,
    ):  # WSP-003, WSP-006
        parsed = tree("echo a  b | cat $(date +%s)\n")
        top = [entry[3] for entry in parsed.token_rows()[0]]
        self.assertEqual(top, ["echo", "a", "b", "|", "cat", "$(date +%s)"])
        nested = itertools.chain.from_iterable(parsed.token_rows()[1:])
        inner = [entry[3] for entry in nested]
        self.assertEqual(
            inner, ["date", "+%s", ")"]
        )  # the substitution's own closing parenthesis ends its row

    def test_every_token_text_is_found_at_its_offset(self):
        text = read(DATA, "valid", "tricky.sh")
        parsed = tree(text)
        for _, start, end, token_text in parsed.tokens:
            self.assertEqual(text[start:end], token_text)

    def test_the_inside_of_arithmetic_is_parsed_for_expansions(
        self,
    ):  # QUO-002, QUO-003, BAN-002
        parsed = tree(
            "(( n = $a + ${b} ))\nx=$(( $(date) + 1 ))\n"
            "for ((i = 0; i < $n; i++)); do :; done\n"
        )
        names = sorted(
            part.text for part, _ in parsed.parts() if part.kind == "param"
        )
        self.assertEqual(names, ["$a", "$n", "${b}"])
        self.assertIn(
            "date",
            [
                node.words_[0].text
                for node in kinds(parsed, "simple")
                if node.words_
            ],
        )

    def test_every_part_of_the_file_is_found_with_whether_it_is_quoted(
        self,
    ):  # QUO-002
        parsed = tree('echo "$a" $b "$(echo $c)"\n')
        quoted = {
            part.text: is_quoted
            for part, is_quoted in parsed.parts()
            if part.kind == "param"
        }
        self.assertEqual(
            quoted, {"$a": True, "$b": False, "$c": False}
        )  # a substitution starts a new context

    def test_the_old_arithmetic_form_is_one_part(self):  # BAN-006
        parts = [
            part
            for part, _ in tree("x=$[ 1 + 2 ]\n").parts()
            if part.kind == "arith"
        ]
        self.assertEqual([part.text for part in parts], ["$[ 1 + 2 ]"])

    def test_data_includes_the_tabs_before_a_dash_here_document_closer(
        self,
    ):  # LAY-001
        parsed = tree("cat <<-EOF\n\tx\n\tEOF\n")
        self.assertTrue(
            parsed.in_data(parsed.source.text.index("\tEOF"))
        )  # the tab before EOF
        self.assertFalse(
            parsed.in_data(parsed.source.text.index("EOF\n"))
        )  # the delimiter itself

    def test_pipeline_stages_and_list_operators(
        self,
    ):  # PIP-001, PIP-002, LAY-008, LAY-009
        parsed = tree("a | b | c\nx && y || z\n")
        pipe = kinds(parsed, "pipeline")[0]
        self.assertEqual(len(pipe.stages), 3)
        lst = kinds(parsed, "andor")[0]
        self.assertEqual(lst.ops, ["&&", "||"])

    def test_background_job_flag(self):  # SUB-003
        parsed = tree("f() {\n  work &\n  pid=$!\n}\n")
        body = fn(parsed, "f").body_node.body
        self.assertTrue(body[0].background)
        self.assertFalse(body[1].background)

    def test_time_wraps_the_command_after_it(
        self,
    ):  # REQ-002 will rely on this
        node = kinds(tree("time sleep 1\n"), "time")[0]
        self.assertEqual(node.body_node.words_[0].text, "sleep")

    def test_a_declaration_with_a_negated_command(self):
        node = tree("! cmd a\n").script.body[0]
        self.assertEqual((node.kind, node.negated), ("pipeline", True))


class Rejection(unittest.TestCase):
    """PRS-001: the file parses, or fails with a position."""

    def test_each_broken_file_is_rejected_with_a_position(self):
        for path in sorted(str(path) for path in DATA.glob("broken/*.sh")):
            with self.subTest(file=Path(path).name):
                with self.assertRaises(outline.ParseError) as ctx:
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
        first = outline.dump(tree(text).script)
        self.assertEqual(first, outline.dump(tree(text).script))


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
