"""Valid and invalid Bash, to compare what the outline accepts and where it reports an error with shfmt.

Development aid for PRS-001 (design G3). The expectations frozen from shfmt are in
tests/data/parse_cases.txt, which the unit tests read, so shfmt is not needed to run them.

    python3 -B -m tools.parse_cases            # show every case where the outline and shfmt differ
    python3 -B -m tools.parse_cases --freeze   # rewrite tests/data/parse_cases.txt from shfmt
"""
from __future__ import annotations

import os
import subprocess
import sys
from typing import Optional

from bashcheck import outline

# name, source text. A case is valid or not as shfmt says; the point is that the outline agrees.
CASES = [
    # unclosed constructs: the error is at the opener
    ("if-unclosed", "x=1\nif a; then\n  :\n"), ("while-unclosed", "x=1\nwhile a; do\n  :\n"),
    ("until-unclosed", "until a; do\n  :\n"), ("for-unclosed", "for i in a; do\n  :\n"),
    ("select-unclosed", "select s in a; do\n  :\n"), ("case-unclosed", "case x in\n  a) :;;\n"),
    ("group-unclosed", "x=1\n{\n  :\n"), ("subshell-unclosed", "x=1\n(\n  :\n"),
    ("function-unclosed", "f() {\n  :\n"), ("nested-if-unclosed", "if a; then\n  if b; then\n    :\n  fi\n"),
    ("cmdsub-unclosed", "x=$(date\n:\n"), ("procsub-unclosed", "diff <(sort a\n"),
    ("array-unclosed", "a=(1 2\n"), ("test-unclosed", "[[ -n x\n"), ("arith-unclosed", "echo $((1 + 2\n"),
    ("dquote-unclosed", 'echo "abc\n'), ("squote-unclosed", "echo 'abc\n"), ("backtick-unclosed", "x=`date\n"),
    ("heredoc-unclosed", "x=1\ncat <<EOF\nbody\n"), ("heredoc-dash-unclosed", "cat  <<-EOT\n\tbody\n"),
    # stray closers
    ("stray-fi", "echo a\nfi\n"), ("stray-done", "echo a\ndone\n"), ("stray-esac", "esac\n"),
    ("stray-brace", "echo a\n}\n"), ("stray-paren", "echo a )\n"), ("stray-then", "then\n"),
    ("stray-else", "else\n"), ("stray-elif", "elif\n"), ("stray-do", "do\n"), ("stray-terminator", "echo a ;;\n"),
    # missing parts
    ("then-missing", "if true\n  echo a\nfi\n"), ("do-missing", "while true\n  echo a\ndone\n"),
    ("pipe-at-end", "echo a |\n"), ("and-at-end", "echo a &&\n"), ("or-at-end", "echo a ||\n"),
    ("pipe-at-start", "| echo a\n"), ("and-at-start", "&& echo a\n"), ("semicolon-at-start", "; echo a\n"),
    ("redirect-no-target", "echo a >\n"), ("heredoc-no-delimiter", "cat <<\n"),
    ("function-no-body", "f()\n"), ("function-no-name", "function\n"), ("function-command-body", "f() echo a\n"),
    ("case-no-in", "case x\n  a) :;;\nesac\n"), ("for-bad-name", "for 1x in a; do :; done\n"),
    # empty bodies
    ("then-empty", "if a; then\nfi\n"), ("else-empty", "if a; then\n  :\nelse\nfi\n"),
    ("elif-empty", "if a; then\n  :\nelif b; then\nfi\n"), ("do-empty", "while a; do\ndone\n"),
    ("for-do-empty", "for i in a; do\ndone\n"), ("group-empty", "{\n}\n"), ("subshell-empty", "(\n)\n"),
    ("function-empty", "f() {\n}\n"), ("if-no-condition", "if; then :; fi\n"),
    ("test-empty", "[[ ]]\n"), ("arith-empty", "(( ))\n"),
    # valid, and easy to get wrong
    ("case-empty", "case x in\nesac\n"), ("case-branch-empty", "case x in\n  a) ;;\nesac\n"),
    ("case-no-terminator", "case x in\n  a) :\nesac\n"), ("case-fallthrough", "case x in\n  a) :;&\n  b) :;;&\n  c) :\nesac\n"),
    ("case-leading-paren", "case x in\n  (a) :;;\nesac\n"), ("empty-file", ""), ("only-comment", "# c\n"),
    ("no-final-newline", "echo a"), ("continuation-at-end", "echo a \\\n"), ("semicolon-end", "echo a;\n"),
    ("background", "sleep 1 &\n"), ("negation", "! false\n"), ("time", "time echo a\n"),
    ("function-forms", "a() { :; }\nfunction b { :; }\nfunction c() { :; }\n"),
    ("for-no-in", "for i; do :; done\n"), ("for-arith", "for ((i = 0; i < 3; i++)); do :; done\n"),
    ("heredoc-ok", "cat <<EOF\n$x\nEOF\n"), ("heredoc-dash-ok", "cat <<-EOF\n\tx\n\tEOF\n"),
    ("subshell-in-subshell", "( ( : ) )\n"), ("arith-in-subshell", "( (( 1 )) )\n"),
    ("array-ok", "a=(1 2 [3]=x)\n"), ("array-prefix", "a=(1) b\n"), ("assign-only", "a=1 b=2\n"),
    ("process-sub", "diff <(a) >(b)\n"), ("param-forms", "echo ${x:-y} ${#x} ${x//a/b} ${!x} ${x[@]}\n"),
    ("param-unclosed", "echo ${x\n"), ("extglob", "echo @(a|b) +(c)\n"),
    ("regex-test", "[[ $a =~ ^(a|b)+$ ]]\n"), ("test-parens", "[[ ( -n a ) && -n b ]]\n"),
    ("coproc", "coproc cat\n"), ("braces-words", "echo {a,b} {1..3}\n"), ("ansi-c", "echo $'a\\tb'\n"),
    ("fd-redirect-no-target", "a 2> &1\n"), ("fd-redirect-ok", "a 2>&1\n"), ("regex-closed-by-semicolon", "if [[ $v =~ ${P}]]; then :; fi\n"),
    ("regex-with-group-ok", "[[ $v =~ ^(a|b)$ ]]\n"), ("heredoc-fd-unclosed", "cat 3<<EOF\nx\n"), ("arith-in-arith", "echo $(( $(echo 1) + 2 ))\n"),
    ("old-arithmetic", "x=$[ 1 + 2 ]\n"), ("old-arithmetic-unclosed", "x=$[ 1 + 2\n"), ("negated-pipeline", "! a | b\n"), ("for-arith-with-expansion", "for ((i = 0; i < $n; i++)); do :; done\n"),
    ("case-in-cmdsub", "x=$(case a in a) echo 1 ;; esac)\n"), ("nested-heredoc-in-cmdsub", "x=$(cat <<EOF\nbody\nEOF\n)\n"),
    ("comment-quote", "# it's\necho a\n"), ("eval-text", "echo 'eval' \"sudo\"\n"),
]


def shfmt_result(text: str) -> Optional[tuple[int, int]]:
    """None if shfmt accepts the text, else the (line, column) of its error."""
    run = subprocess.run(["shfmt", "-ln", "bash"], input=text, capture_output=True, text=True)
    if run.returncode == 0:
        return None
    message = run.stderr.strip().splitlines()[0] if run.stderr.strip() else ""
    parts = message.split(":")
    try:
        return int(parts[1]), int(parts[2])
    except (IndexError, ValueError):
        return (0, 0)


def outline_result(text: str) -> Optional[tuple[int, int]]:
    try:
        outline.parse(text)
    except outline.ParseError as error:
        return error.line, error.col
    return None


def show(result) -> str:
    return "valid" if result is None else f"error at {result[0]}:{result[1]}"


def main(argv: list[str]) -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    table = os.path.join(root, "tests", "data", "parse_cases.txt")
    rows, differ = [], 0
    for name, text in CASES:
        want, got = shfmt_result(text), outline_result(text)
        rows.append((name, want, text))
        if want != got:
            differ += 1
            print(f"{name:24} shfmt: {show(want):16} outline: {show(got)}")
    print(f"{len(CASES)} cases, {differ} differ")
    if "--freeze" in argv:
        with open(table, "w", encoding="utf-8") as f:
            for name, want, text in rows:
                expected = "valid" if want is None else f"{want[0]}:{want[1]}"
                f.write(f"{name}\t{expected}\t{text.encode('unicode_escape').decode('ascii')}\n")
        print("wrote", table)
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
