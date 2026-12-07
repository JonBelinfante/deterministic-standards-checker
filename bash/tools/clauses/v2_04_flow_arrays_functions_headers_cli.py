# python-kind: library
"""Clauses for PIP, FLO, ARR, FUN, HDC, HDR, REQ and CLI.

Version 2 clauses for PIP, FLO, ARR, FUN, HDC, HDR, REQ and CLI (apart
from those in v2_01). Row: rule, 0, what that part of the rule text
requires, a passing sample, a failing sample.
"""

__all__ = ["CLAUSES"]

PIP_001 = "PIP-001"
ONE_STAGE_PER_LINE = "one-stage-per-line"
ONE_LINE = "one-line"
PIP_002 = "PIP-002"
IF_ELSE = "if-else"
AND_OR = "and-or"
PIP_004 = "PIP-004"
PIP_005 = "PIP-005"
REDIRECT = "redirect"
CAT_FILE = "cat-file"
PIP_006 = "PIP-006"
LOOP_FED_FROM_FILE = "loop-fed-from-file"
LOOP_IN_PIPELINE = "loop-in-pipeline"
FLO_001 = "FLO-001"
THREE_ELIFS = "three-elifs"
FLO_002 = "FLO-002"
DIFFERENT_VARIABLES = "different-variables"
SAME_VARIABLE = "same-variable"
FLO_003 = "FLO-003"
HAS_ELSE = "has-else"
ELIF_WITHOUT_ELSE = "elif-without-else"
FLO_004 = "FLO-004"
HAS_DEFAULT = "has-default"
NO_DEFAULT = "no-default"
FLO_005 = "FLO-005"
REAL_WORK = "real-work"

CLAUSES = [
    # PIP-001: a pipeline of more than two stages has one stage per
    # line.
    (
        PIP_001, 0,
        "A three-stage pipeline with one stage per line and `|` last on each "
        "line is accepted.",
        ONE_STAGE_PER_LINE,
        ONE_LINE,
    ),
    (
        PIP_001, 0,
        "A pipeline of more than two stages written on one line is reported.",
        ONE_STAGE_PER_LINE,
        ONE_LINE,
    ),
    (
        PIP_001, 0,
        "A later stage must be indented two spaces from the first stage's "
        "line.",
        "indented-block",
        "wrong-indent",
    ),
    (
        PIP_001, 0,
        "The indent is measured from the first stage, wherever the pipeline "
        "sits.",
        "indented-block",
        "first-stage-indent-is-the-base",
    ),
    (
        PIP_001, 0,
        "A `|` that is not last on its line is reported.",
        ONE_STAGE_PER_LINE,
        "second-pipe-mid-line",
    ),
    (
        PIP_001, 0,
        "Only the first fault of a pipeline is reported.",
        ONE_STAGE_PER_LINE,
        "one-fault-per-pipeline",
    ),
    (
        PIP_001, 0,
        "A comment after the `|` is allowed.",
        "comment-after-the-pipe-is-fine",
        ONE_LINE,
    ),
    (
        PIP_001, 0,
        "A pipeline of two stages may be laid out either way.",
        "two-stages-any-layout",
        ONE_LINE,
    ),
    (
        PIP_001, 0,
        "Two stages are never reported, whatever the layout.",
        "two-stages-never-fail",
        ONE_LINE,
    ),
    # PIP-002: `A && B || C` is not allowed.
    (
        PIP_002, 0,
        "`A && B || C` is reported at the `||`.",
        IF_ELSE,
        AND_OR,
    ),
    (
        PIP_002, 0,
        "A longer chain that has `&&` before a `||` is reported.",
        IF_ELSE,
        "longer-chain",
    ),
    (
        PIP_002, 0,
        "The same inside a function is reported.",
        IF_ELSE,
        "inside-a-function",
    ),
    (
        PIP_002, 0,
        "`||` followed by `&&` is accepted.",
        "or-then-and-is-fine",
        AND_OR,
    ),
    (
        PIP_002, 0,
        "A script with no `&&` or `||` list has nothing to check.",
        "no-chain",
        AND_OR,
    ),
    (
        PIP_002, 0,
        "The chain is reported in `$(...)`, in an `if` condition, with `[[ "
        "]]` and with a group.",
        IF_ELSE,
        "the-chain-in-other-places",
    ),
    (
        PIP_002, 0,
        "`a || b && c`, `a || b || c` and `a && b && c` are accepted.",
        "other-orders",
        "the-chain-in-other-places",
    ),
    # PIP-004: no `xargs`.
    (
        PIP_004, 0,
        "`xargs` is reported; `find -exec` is accepted.",
        "find-exec",
        "xargs",
    ),
    (
        PIP_004, 0,
        "`xargs` behind a wrapper such as `sudo` is reported.",
        "find-exec",
        "through-a-wrapper",
    ),
    (
        PIP_004, 0,
        "The word `xargs` written as text is not a command.",
        "name-as-text",
        "xargs",
    ),
    # PIP-005: no `cat file | cmd`.
    (
        PIP_005, 0,
        "`cat file | cmd` is reported; `cmd < file` is accepted.",
        REDIRECT,
        CAT_FILE,
    ),
    (
        PIP_005, 0,
        "A quoted variable as the file is reported too.",
        REDIRECT,
        "cat-quoted-variable",
    ),
    (
        PIP_005, 0,
        "`cat` with an option is not a plain read of one file.",
        "cat-with-an-option-is-not-a-plain-read",
        CAT_FILE,
    ),
    (
        PIP_005, 0,
        "`cat` that is not the first stage is not reported.",
        "cat-not-first",
        CAT_FILE,
    ),
    (
        PIP_005, 0,
        "`cat a b`, a bare `cat`, `cat < f` and `cat -n f` as the first "
        "stage are accepted.",
        "cat-that-is-not-a-plain-read",
        "cat-first-in-a-longer-pipeline",
    ),
    (
        PIP_005, 0,
        "`cat f` first in a longer pipeline, and `cat $f`, are reported.",
        REDIRECT,
        "cat-first-in-a-longer-pipeline",
    ),
    # PIP-006: a loop is never a pipeline stage; no process
    # substitution.
    (
        PIP_006, 0,
        "A loop that reads a file is accepted.",
        LOOP_FED_FROM_FILE,
        LOOP_IN_PIPELINE,
    ),
    (
        PIP_006, 0,
        "A loop that is a pipeline stage is reported.",
        LOOP_FED_FROM_FILE,
        LOOP_IN_PIPELINE,
    ),
    (
        PIP_006, 0,
        "Both `for` and `while` stages are reported.",
        LOOP_FED_FROM_FILE,
        "for-and-while-stages",
    ),
    (
        PIP_006, 0,
        "Input process substitution, `<(...)`, is reported.",
        LOOP_FED_FROM_FILE,
        "process-substitution",
    ),
    (
        PIP_006, 0,
        "Output process substitution, `>(...)`, is reported.",
        LOOP_FED_FROM_FILE,
        "output-process-substitution",
    ),
    (
        PIP_006, 0,
        "A script with no pipelines has nothing to check.",
        "no-pipelines",
        LOOP_IN_PIPELINE,
    ),
    (
        PIP_006, 0,
        "`until` and `select` loops, and a loop inside `$(...)`, as stages "
        "are reported.",
        LOOP_FED_FROM_FILE,
        "until-select-and-substitution",
    ),
    (
        PIP_006, 0,
        "A group `{ ...; }` or `( ... )` as a stage is not a loop.",
        "groups-are-not-loops",
        "until-select-and-substitution",
    ),
    # FLO-001: an `if` has at most `max_elif_branches` `elif` branches.
    (
        FLO_001, 0,
        "Two `elif` branches are accepted.",
        "two-elifs",
        THREE_ELIFS,
    ),
    (
        FLO_001, 0,
        "A third `elif` is reported at that `elif`.",
        "two-elifs",
        THREE_ELIFS,
    ),
    (
        FLO_001, 0,
        "A script with no `if` has nothing to check.",
        "no-if",
        THREE_ELIFS,
    ),
    # FLO-002: a chain on one variable against literals is a `case`.
    (
        FLO_002, 0,
        "A chain that tests one variable against literals in every branch is "
        "reported.",
        DIFFERENT_VARIABLES,
        SAME_VARIABLE,
    ),
    (
        FLO_002, 0,
        "The arithmetic form `(( n == 1 ))` counts.",
        DIFFERENT_VARIABLES,
        "arithmetic",
    ),
    (
        FLO_002, 0,
        "Conditions joined by `||` on the same variable count.",
        DIFFERENT_VARIABLES,
        "or-joined",
    ),
    (
        FLO_002, 0,
        "An unquoted variable and a single `=` count.",
        DIFFERENT_VARIABLES,
        "unquoted-variable-and-single-bracket-equals",
    ),
    (
        FLO_002, 0,
        "A chain on different variables is accepted.",
        DIFFERENT_VARIABLES,
        SAME_VARIABLE,
    ),
    (
        FLO_002, 0,
        "An `if` with no `elif` is accepted.",
        "no-elif",
        SAME_VARIABLE,
    ),
    (
        FLO_002, 0,
        "A branch that tests something else, such as `-f`, is accepted.",
        "other-test-in-a-branch",
        SAME_VARIABLE,
    ),
    (
        FLO_002, 0,
        "A comparison with a pattern such as `x*` is not a literal.",
        "pattern-comparison-is-not-a-literal",
        SAME_VARIABLE,
    ),
    (
        FLO_002, 0,
        "A `=~` match is not a comparison with a literal.",
        "regex-branch",
        SAME_VARIABLE,
    ),
    (
        FLO_002, 0,
        "A condition made of several commands is not a single test.",
        "branch-with-two-statements-in-the-condition",
        SAME_VARIABLE,
    ),
    (
        FLO_002, 0,
        "A nested chain is judged on its own.",
        DIFFERENT_VARIABLES,
        "nested-if-is-judged-on-its-own",
    ),
    (
        FLO_002, 0,
        "A final `else` does not stop the rule applying.",
        DIFFERENT_VARIABLES,
        "final-else-does-not-stop-the-rule",
    ),
    (
        FLO_002, 0,
        "A `!=` test is not a comparison for equality with a literal.",
        "not-equal-is-not-a-literal-match",
        SAME_VARIABLE,
    ),
    # FLO-003: an `if` with any `elif` ends with an `else`.
    (
        FLO_003, 0,
        "An `if` with `elif` and a final `else` is accepted.",
        HAS_ELSE,
        ELIF_WITHOUT_ELSE,
    ),
    (
        FLO_003, 0,
        "An `if` with `elif` and no `else` is reported.",
        HAS_ELSE,
        ELIF_WITHOUT_ELSE,
    ),
    (
        FLO_003, 0,
        "A nested `if` is judged on its own.",
        HAS_ELSE,
        "nested",
    ),
    (
        FLO_003, 0,
        "An `if` with no `elif` needs no `else`.",
        "no-elif-no-else",
        ELIF_WITHOUT_ELSE,
    ),
    # FLO-004: every `case` has a `*)` branch.
    (
        FLO_004, 0,
        "A `case` with a `*)` branch is accepted.",
        HAS_DEFAULT,
        NO_DEFAULT,
    ),
    (
        FLO_004, 0,
        "A `case` with no `*)` branch is reported.",
        HAS_DEFAULT,
        NO_DEFAULT,
    ),
    (
        FLO_004, 0,
        "`*` listed with other patterns still counts as the default.",
        "star-among-other-patterns-counts-only-alone",
        NO_DEFAULT,
    ),
    (
        FLO_004, 0,
        "A pattern such as `a*` is not the default.",
        HAS_DEFAULT,
        "star-prefix-is-not-the-default",
    ),
    # FLO-005: no empty branch, and none holding only `:`.
    (
        FLO_005, 0,
        "A `then` branch holding only `:` is reported.",
        REAL_WORK,
        "then-colon",
    ),
    (
        FLO_005, 0,
        "An `else` branch holding only `:` is reported.",
        REAL_WORK,
        "else-colon",
    ),
    (
        FLO_005, 0,
        "A loop body holding only `:` is reported.",
        REAL_WORK,
        "loop-body-colon",
    ),
    (
        FLO_005, 0,
        "A `case` branch with no command is reported.",
        REAL_WORK,
        "case-branch-does-nothing",
    ),
    (
        FLO_005, 0,
        "A function body or a `{ }` group holding only `:` is reported.",
        REAL_WORK,
        "function-body-group-and-while",
    ),
    (
        FLO_005, 0,
        "`:` among other commands is accepted.",
        "colon-among-other-commands-is-fine",
        "then-colon",
    ),
]
