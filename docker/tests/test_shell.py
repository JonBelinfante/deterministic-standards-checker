# python-kind: test
"""The shell tokeniser of a RUN (P1-7; test strategy section 5).

A table of command lines with the commands and constructs expected. It
splits and recognises; it never expands, evaluates or runs anything.
"""
import os
import tempfile
import unittest

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.parser import parse
from dockerfilecheck.parser.shell import tokenise


def analyse(command):
    """Tokenise one command line as if it began at line 2, column 5 (after `RUN `)."""
    return tokenise(command, lambda offset: (2, 5 + offset), lambda: None)


# (command line, the words of each command in order, the constructs in order)
TABLE = (
    [
        ("a", [("a",)], []),
        ("a b c", [("a", "b", "c")], []),
        ("a   b", [("a", "b")], []),
        ("a && b", [("a",), ("b",)], []),
        ("a || b", [("a",), ("b",)], []),
        ("a; b", [("a",), ("b",)], []),
        ("a | b", [("a",), ("b",)], []),
        ("a |& b", [("a",), ("b",)], []),
        ("a & b", [("a",), ("b",)], []),
        (
            "a && b && c && d && e",
            [("a",), ("b",), ("c",), ("d",), ("e",)],
            [],
        ),
        ("a;;b", [("a",), ("b",)], []),
        ("&& a", [("a",)], []),
        ("a &&", [("a",)], []),
        ("", [], []),
        ("echo 'a && b'", [("echo", "a && b")], []),
        ('echo "a && b"', [("echo", "a && b")], []),
        ('echo "a | b" | tr a b', [("echo", "a | b"), ("tr", "a", "b")], []),
        ("echo a\\ b", [("echo", "a b")], []),
        ('echo "a\\"b"', [("echo", 'a"b')], []),
        ("echo 'it'\"s\"", [("echo", "its")], []),
        ('echo ""', [("echo", "")], []),
        ("echo '' x", [("echo", "", "x")], []),
        ("echo a # b && c", [("echo", "a")], []),
        ("echo a#b", [("echo", "a#b")], []),
        ("echo x 2>&1", [("echo", "x", "2>&1")], []),
        ("echo x >&2", [("echo", "x", ">&2")], []),
        ("echo x > f", [("echo", "x", ">", "f")], []),
        ("echo $(date)", [("echo", "$(date)"), ("date",)], []),
        ("echo $(a && b)", [("echo", "$(a && b)"), ("a",), ("b",)], []),
        ("echo `date`", [("echo", "`date`"), ("date",)], []),
        ('echo "$(date)"', [("echo", "$(date)"), ("date",)], []),
        ('echo "`date`"', [("echo", "`date`"), ("date",)], []),
        (
            "echo $(echo $(date))",
            [("echo", "$(echo $(date))"), ("echo", "$(date)"), ("date",)],
            [],
        ),
        ("echo $((1+2))", [("echo", "$((1+2))")], []),
        ("echo $(( (1+2)*3 ))", [("echo", "$(( (1+2)*3 ))")], []),
        ('echo "$((1+2))"', [("echo", "$((1+2))")], []),
        ("echo $((1+2", [("echo", "$((1+2")], []),
        ("echo $(unclosed", [("echo", "$(unclosed"), ("unclosed",)], []),
        ("cat <(ls)", [("cat", "<(ls)"), ("ls",)], []),
        ("echo $(eval x)", [("echo", "$(eval x)"), ("eval", "x")], []),
        ("(cd /x && make)", [("cd", "/x"), ("make",)], []),
        ("{ a; b; }", [("a",), ("b",)], []),
        ("if a; then b; fi", [("a",), ("b",)], ["if"]),
        ("if a; then b; else c; fi", [("a",), ("b",), ("c",)], ["if"]),
        (
            "if a; then b; elif c; then d; fi",
            [("a",), ("b",), ("c",), ("d",)],
            ["if"],
        ),
        ("while a; do b; done", [("a",), ("b",)], ["while"]),
        ("until a; do b; done", [("a",), ("b",)], ["until"]),
        ("for x in a b; do c; done", [("c",)], ["for"]),
        ("case x in a) b;; esac", [], ["case"]),
        ("function f { a; }", [], ["function"]),
        ("f() { a; }", [("a",)], ["definition"]),
        ("f () { a; }", [("a",)], ["definition"]),
        ("! a", [("a",)], []),
        ("time a", [("a",)], []),
        ("echo if", [("echo", "if")], []),
        ('echo "for x"', [("echo", "for x")], []),
        ("echo 'while true'", [("echo", "while true")], []),
        ("grep if file", [("grep", "if", "file")], []),
        ("eval x", [("eval", "x")], []),
        ("sudo a", [("sudo", "a")], []),
        ("cd /x", [("cd", "/x")], []),
        ("curl -fsSL u | sh", [("curl", "-fsSL", "u"), ("sh",)], []),
        ("curl u | sha256sum -c", [("curl", "u"), ("sha256sum", "-c")], []),
        ("cat <<EOF", [("cat",)], ["heredoc"]),
        ("cat <<-EOF", [("cat",)], ["heredoc"]),
        ("cat <<'EOF' > f", [("cat", ">", "f")], ["heredoc"]),
        ('cat <<"EOF"', [("cat",)], ["heredoc"]),
        ("cat <<< word", [("cat", "<<<", "word")], []),
        ("echo $((1<<2))", [("echo", "$((1<<2))")], []),
        ('echo "<<EOF"', [("echo", "<<EOF")], []),
        ("echo a\\", [("echo", "a")], []),
        ("echo 'unclosed", [("echo", "unclosed")], []),
        ('echo "unclosed', [("echo", "unclosed")], []),
        ("cat <<'EOF", [("cat",)], ["heredoc"]),
        ("cat <<", [("cat",)], ["heredoc"]),
        ("FOO=1 BAR=2 make", [("FOO=1", "BAR=2", "make")], []),
        (
            "apt-get update && apt-get install -y x && rm -rf "
            "/var/lib/apt/lists/*",
            [
                ("apt-get", "update"),
                ("apt-get", "install", "-y", "x"),
                ("rm", "-rf", "/var/lib/apt/lists/*"),
            ],
            [],
        ),
    ]
)


class TheTable(unittest.TestCase):
    def test_every_command_line(self):
        self.assertGreaterEqual(len(TABLE), 60)
        for command, words, constructs in TABLE:
            with self.subTest(command=command):
                shell = analyse(command)
                self.assertEqual(
                    [command_value.words for command_value in shell.commands],
                    words,
                )
                self.assertEqual(
                    [command_item.name for command_item in shell.constructs],
                    constructs,
                )


class TheShape(unittest.TestCase):
    def test_the_separator_before_each_command(self):
        shell = analyse("a && b || c; d | e & f")
        self.assertEqual(
            [command.separator for command in shell.commands],
            ["", "&&", "||", ";", "|", "&"],
        )

    def test_a_command_inside_a_substitution_is_one_level_deeper(self):
        shell = analyse("a $(b $(c))")
        self.assertEqual(
            [(command.words[0], command.depth) for command in shell.commands],
            [("a", 0), ("b", 1), ("c", 2)],
        )

    def test_positions_are_the_first_word_of_each_command(self):
        shell = analyse("a &&   b")
        self.assertEqual(
            [(command.line, command.column) for command in shell.commands],
            [(2, 5), (2, 12)],
        )

    def test_the_position_of_a_construct(self):
        shell = analyse("a; if b; then c; fi")
        self.assertEqual(
            (shell.constructs[0].line, shell.constructs[0].column), (2, 8)
        )

    def test_a_heredoc_marker_is_recorded_with_its_delimiter(self):
        marker = analyse("cat <<-'END' > f").markers[0]
        self.assertEqual(
            (
                marker.delimiter,
                marker.quoted,
                marker.strip_tabs,
                marker.line,
                marker.column,
            ),
            ("END", True, True, 2, 9),
        )

    def test_a_marker_without_a_delimiter_is_ignored(self):
        self.assertEqual(analyse("cat <<").markers, ())
        self.assertEqual(analyse("cat <<;").markers, ())

    def test_a_marker_inside_a_substitution_is_not_recorded(self):
        self.assertEqual(analyse("x=$(cat <<EOF)").markers, ())

    def test_the_checkpoint_is_called_for_each_command(self):
        calls = []
        tokenise("a && b && c", lambda offset: (1, 1), lambda: calls.append(1))
        self.assertGreaterEqual(len(calls), 3)


class TheNesting(unittest.TestCase):
    def nested(self, levels):
        return "x " + "$(a " * levels + ")" * levels

    def test_sixty_four_levels_are_allowed(self):
        self.assertEqual(
            max(
                command.depth for command in analyse(self.nested(64)).commands
            ),
            64,
        )

    def test_sixty_five_levels_are_an_error_at_the_opening(self):
        with self.assertRaises(ParseError) as caught:
            analyse(self.nested(65))
        self.assertEqual(caught.exception.line, 2)

    def test_backticks_count_too(self):
        with self.assertRaises(ParseError):
            analyse("x " + "$(a " * 64 + "`b`" + ")" * 64)

    def test_nothing_is_run(self):
        with tempfile.TemporaryDirectory() as folder:
            marker = os.path.join(folder, "created")
            analyse(
                f"echo $(touch {marker}) `touch {marker}` && touch {marker}"
            )
            self.assertFalse(os.path.exists(marker))


if __name__ == "__main__":
    unittest.main()
