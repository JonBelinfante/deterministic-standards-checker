#!/usr/bin/env python3
# python-kind: script
"""Compare what the outline accepts with what shfmt accepts.

Usage:
    python3 -B -m tools.parse_cases
    python3 -B -m tools.parse_cases --freeze

This is a development aid for PRS-001 (design G3). It holds valid and
invalid Bash, to compare what the outline accepts and where it reports
an error with shfmt. The first form shows every case where the outline
and shfmt differ. The second rewrites tests/data/parse_cases.txt from
shfmt. The unit tests read that file, so shfmt is not needed to run
them.

Exit codes:
    0  the outline and shfmt agree on every case.
    1  they differ on a case.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

from bashcheck.outline.parser import parse
from bashcheck.outline.pieces import ParseError

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "tests" / "data" / "parse_cases.txt"
ENCODING = "utf-8"
NEWLINE = "\n"
VALID = "valid"
SHFMT_SECONDS = 60
EXIT_OK = 0
EXIT_DIFFER = 1
NAME_WIDTH = 24
RESULT_WIDTH = 16

# The name and the source text of each case. A case is valid or not as
# shfmt says. The point is that the outline agrees.
CASES = [
    # unclosed constructs: the error is at the opener
    ("if-unclosed", "x=1\nif a; then\n  :\n"),
    ("while-unclosed", "x=1\nwhile a; do\n  :\n"),
    ("until-unclosed", "until a; do\n  :\n"),
    ("for-unclosed", "for i in a; do\n  :\n"),
    ("select-unclosed", "select s in a; do\n  :\n"),
    ("case-unclosed", "case x in\n  a) :;;\n"),
    ("group-unclosed", "x=1\n{\n  :\n"),
    ("subshell-unclosed", "x=1\n(\n  :\n"),
    ("function-unclosed", "f() {\n  :\n"),
    ("nested-if-unclosed", "if a; then\n  if b; then\n    :\n  fi\n"),
    ("cmdsub-unclosed", "x=$(date\n:\n"),
    ("procsub-unclosed", "diff <(sort a\n"),
    ("array-unclosed", "a=(1 2\n"),
    ("test-unclosed", "[[ -n x\n"),
    ("arith-unclosed", "echo $((1 + 2\n"),
    ("dquote-unclosed", 'echo "abc\n'),
    ("squote-unclosed", "echo 'abc\n"),
    ("backtick-unclosed", "x=`date\n"),
    ("heredoc-unclosed", "x=1\ncat <<EOF\nbody\n"),
    ("heredoc-dash-unclosed", "cat  <<-EOT\n\tbody\n"),
    # stray closers
    ("stray-fi", "echo a\nfi\n"),
    ("stray-done", "echo a\ndone\n"),
    ("stray-esac", "esac\n"),
    ("stray-brace", "echo a\n}\n"),
    ("stray-paren", "echo a )\n"),
    ("stray-then", "then\n"),
    ("stray-else", "else\n"),
    ("stray-elif", "elif\n"),
    ("stray-do", "do\n"),
    ("stray-terminator", "echo a ;;\n"),
    # missing parts
    ("then-missing", "if true\n  echo a\nfi\n"),
    ("do-missing", "while true\n  echo a\ndone\n"),
    ("pipe-at-end", "echo a |\n"),
    ("and-at-end", "echo a &&\n"),
    ("or-at-end", "echo a ||\n"),
    ("pipe-at-start", "| echo a\n"),
    ("and-at-start", "&& echo a\n"),
    ("semicolon-at-start", "; echo a\n"),
    ("redirect-no-target", "echo a >\n"),
    ("heredoc-no-delimiter", "cat <<\n"),
    ("function-no-body", "f()\n"),
    ("function-no-name", "function\n"),
    ("function-command-body", "f() echo a\n"),
    ("case-no-in", "case x\n  a) :;;\nesac\n"),
    ("for-bad-name", "for 1x in a; do :; done\n"),
    # empty bodies
    ("then-empty", "if a; then\nfi\n"),
    ("else-empty", "if a; then\n  :\nelse\nfi\n"),
    ("elif-empty", "if a; then\n  :\nelif b; then\nfi\n"),
    ("do-empty", "while a; do\ndone\n"),
    ("for-do-empty", "for i in a; do\ndone\n"),
    ("group-empty", "{\n}\n"),
    ("subshell-empty", "(\n)\n"),
    ("function-empty", "f() {\n}\n"),
    ("if-no-condition", "if; then :; fi\n"),
    ("test-empty", "[[ ]]\n"),
    ("arith-empty", "(( ))\n"),
    # valid, and easy to get wrong
    ("case-empty", "case x in\nesac\n"),
    ("case-branch-empty", "case x in\n  a) ;;\nesac\n"),
    ("case-no-terminator", "case x in\n  a) :\nesac\n"),
    ("case-fallthrough", "case x in\n  a) :;&\n  b) :;;&\n  c) :\nesac\n"),
    ("case-leading-paren", "case x in\n  (a) :;;\nesac\n"),
    ("empty-file", ""),
    ("only-comment", "# c\n"),
    ("no-final-newline", "echo a"),
    ("continuation-at-end", "echo a \\\n"),
    ("semicolon-end", "echo a;\n"),
    ("background", "sleep 1 &\n"),
    ("negation", "! false\n"),
    ("time", "time echo a\n"),
    ("function-forms", "a() { :; }\nfunction b { :; }\nfunction c() { :; }\n"),
    ("for-no-in", "for i; do :; done\n"),
    ("for-arith", "for ((i = 0; i < 3; i++)); do :; done\n"),
    ("heredoc-ok", "cat <<EOF\n$x\nEOF\n"),
    ("heredoc-dash-ok", "cat <<-EOF\n\tx\n\tEOF\n"),
    ("subshell-in-subshell", "( ( : ) )\n"),
    ("arith-in-subshell", "( (( 1 )) )\n"),
    ("array-ok", "a=(1 2 [3]=x)\n"),
    ("array-prefix", "a=(1) b\n"),
    ("assign-only", "a=1 b=2\n"),
    ("process-sub", "diff <(a) >(b)\n"),
    ("param-forms", "echo ${x:-y} ${#x} ${x//a/b} ${!x} ${x[@]}\n"),
    ("param-unclosed", "echo ${x\n"),
    ("extglob", "echo @(a|b) +(c)\n"),
    ("regex-test", "[[ $a =~ ^(a|b)+$ ]]\n"),
    ("test-parens", "[[ ( -n a ) && -n b ]]\n"),
    ("coproc", "coproc cat\n"),
    ("braces-words", "echo {a,b} {1..3}\n"),
    ("ansi-c", "echo $'a\\tb'\n"),
    ("fd-redirect-no-target", "a 2> &1\n"),
    ("fd-redirect-ok", "a 2>&1\n"),
    ("regex-closed-by-semicolon", "if [[ $v =~ ${P}]]; then :; fi\n"),
    ("regex-with-group-ok", "[[ $v =~ ^(a|b)$ ]]\n"),
    ("heredoc-fd-unclosed", "cat 3<<EOF\nx\n"),
    ("arith-in-arith", "echo $(( $(echo 1) + 2 ))\n"),
    ("old-arithmetic", "x=$[ 1 + 2 ]\n"),
    ("old-arithmetic-unclosed", "x=$[ 1 + 2\n"),
    ("negated-pipeline", "! a | b\n"),
    ("for-arith-with-expansion", "for ((i = 0; i < $n; i++)); do :; done\n"),
    ("case-in-cmdsub", "x=$(case a in a) echo 1 ;; esac)\n"),
    ("nested-heredoc-in-cmdsub", "x=$(cat <<EOF\nbody\nEOF\n)\n"),
    ("comment-quote", "# it's\necho a\n"),
    ("eval-text", "echo 'eval' \"sudo\"\n"),
]


def shfmt_result(text: str) -> tuple[int, int] | None:
    """Ask shfmt about a text.

    Args:
        text: The Bash source.

    Returns:
        None if shfmt accepts the text, else the line and column of its
        error.
    """
    run = subprocess.run(
        ["shfmt", "-ln", "bash"],
        input=text,
        capture_output=True,
        text=True,
        check=False,
        timeout=SHFMT_SECONDS,
    )
    if run.returncode == 0:
        return None
    first = run.stderr.strip().splitlines()[:1]
    parts = (first[0] if first else "").split(":")
    try:
        return int(parts[1]), int(parts[2])
    except (IndexError, ValueError):
        return (0, 0)


def outline_result(text: str) -> tuple[int, int] | None:
    """Ask the outline about a text.

    Args:
        text: The Bash source.

    Returns:
        None if the outline accepts the text, else the line and column
        of its error.
    """
    try:
        parse(text)
    except ParseError as error:
        return error.line, error.col
    return None


def show(result: tuple[int, int] | None) -> str:
    """Write a result as words.

    Args:
        result: The result of shfmt or of the outline.

    Returns:
        `valid`, or the place of the error.
    """
    if result is None:
        return VALID
    return f"error at {result[0]}:{result[1]}"


def freeze(rows: list[tuple[str, tuple[int, int] | None, str]]) -> None:
    """Write what shfmt said, for the unit tests to read.

    Args:
        rows: The name, the result of shfmt and the text of each case.
    """
    with TABLE.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        for name, want, text in rows:
            expected = VALID if want is None else f"{want[0]}:{want[1]}"
            escaped = text.encode("unicode_escape").decode("ascii")
            handle.write(f"{name}\t{expected}\t{escaped}{NEWLINE}")
    print("wrote", TABLE)


def main() -> int:
    """Show the cases where the outline and shfmt differ.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="parse_cases")
    parser.add_argument("--freeze", action="store_true")
    arguments = parser.parse_args()
    rows = []
    differ = 0
    for name, text in CASES:
        want, got = shfmt_result(text), outline_result(text)
        rows.append((name, want, text))
        if want != got:
            differ += 1
            print(
                f"{name:{NAME_WIDTH}} shfmt: "
                f"{show(want):{RESULT_WIDTH}} outline: {show(got)}"
            )
    print(f"{len(CASES)} cases, {differ} differ")
    if arguments.freeze:
        freeze(rows)
    return EXIT_DIFFER if differ else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
