# python-kind: library
"""Clauses for VER, OPT, LOC, SUB, NAM, UNU, STX, DOC, PLT and TIR.

Version 2 clauses for VER, OPT, LOC, SUB, NAM, UNU, STX, DOC, PLT and
TIR (apart from those in v2_01). Row: rule, 0, what that part of the
rule text requires, a passing sample, a failing sample.
"""

__all__ = ["CLAUSES"]

VER_001 = "VER-001"
BASH_50_FEATURES = "bash-50-features"
SRANDOM_VARIABLE = "srandom-variable"
WAIT_P_AND_TRAP_P = "wait-p-and-trap-p"
VER_002 = "VER-002"
GUARD_AFTER_SET = "guard-after-set"
SOMETHING_ELSE_AFTER_SET = "something-else-after-set"
A_LIBRARY_IS_NOT_CHECKED = "A library is not checked."
OPT_001 = "OPT-001"
ONCE = "once"
XTRACE = "xtrace"
OPT_002 = "OPT-002"
THE_TWO = "the-two"
OPT_003 = "OPT-003"
AFTER_GUARD = "after-guard"
MISSING = "missing"
OPT_004 = "OPT-004"
FUNCTION = "function"
LOC_001 = "LOC-001"
PINNED = "pinned"
NOT_PINNED = "not-pinned"

CLAUSES = [
    # VER-001: nothing introduced after Bash 5.0.
    (
        VER_001, 0,
        "Bash 5.0 features are accepted.",
        BASH_50_FEATURES,
        SRANDOM_VARIABLE,
    ),
    (
        VER_001, 0,
        "`$EPOCHSECONDS`, `$EPOCHREALTIME` and `BASH_ARGV0`, new in Bash "
        "5.0, are accepted.",
        "epoch-variables-are-5-0",
        SRANDOM_VARIABLE,
    ),
    (
        VER_001, 0,
        "`$SRANDOM` is reported.",
        BASH_50_FEATURES,
        SRANDOM_VARIABLE,
    ),
    (
        VER_001, 0,
        "`wait -f`, new in Bash 5.0, is accepted.",
        "wait-f-is-5-0",
        WAIT_P_AND_TRAP_P,
    ),
    (
        VER_001, 0,
        "A new special variable that is assigned is reported.",
        BASH_50_FEATURES,
        "assigning-a-new-variable",
    ),
    (
        VER_001, 0,
        "A new variable inside a string or arithmetic is reported.",
        BASH_50_FEATURES,
        "in-arithmetic-and-in-a-string",
    ),
    (
        VER_001, 0,
        "The case transforms `${var@U}` and `${var@L}` are reported.",
        BASH_50_FEATURES,
        "case-transform",
    ),
    (
        VER_001, 0,
        "A transform on an array element is reported.",
        BASH_50_FEATURES,
        "array-subscript-transform",
    ),
    (
        VER_001, 0,
        "The transforms Bash 5.0 already has (`@Q`, `@E`, `@P`, `@A`, `@a`) "
        "are accepted.",
        "old-transforms",
        "case-transform",
    ),
    (
        VER_001, 0,
        "A `shopt` option added after Bash 5.0 is reported.",
        BASH_50_FEATURES,
        "new-shopt",
    ),
    (
        VER_001, 0,
        "A new `shopt` name in a list of names is reported.",
        BASH_50_FEATURES,
        "a-shopt-after-5-0-in-the-name-list",
    ),
    (
        VER_001, 0,
        "The `shopt` names of Bash 5.0 (`localvar_inherit`, "
        "`localvar_unset`, `progcomp_alias`, `assoc_expand_once`) are "
        "accepted.",
        "shopts-from-5-0",
        "every-shopt-after-5-0",
    ),
    (
        VER_001, 0,
        "`local -I` is reported.",
        BASH_50_FEATURES,
        "local-dash-i",
    ),
    (
        VER_001, 0,
        "A longer name that merely starts with a new one is a different "
        "variable.",
        "a-longer-name-is-a-different-variable",
        SRANDOM_VARIABLE,
    ),
    (
        VER_001, 0,
        "A comment that mentions a new feature is not code.",
        "comments-are-not-checked",
        SRANDOM_VARIABLE,
    ),
    (
        VER_001, 0,
        "`wait -p` and `trap -P` are reported.",
        BASH_50_FEATURES,
        WAIT_P_AND_TRAP_P,
    ),
    (
        VER_001, 0,
        "The transforms `${var@u}`, `@K` and `@k` are reported.",
        BASH_50_FEATURES,
        "more-case-transforms",
    ),
    (
        VER_001, 0,
        "`BASH_MONOSECONDS` and `BASH_TRAPSIG` are reported.",
        BASH_50_FEATURES,
        "more-new-variables",
    ),
    (
        VER_001, 0,
        "`wait -n`, which is older than Bash 5.0, is accepted.",
        "wait-n-is-older",
        WAIT_P_AND_TRAP_P,
    ),
    (
        VER_001, 0,
        "Every `shopt` name added in Bash 5.1 to 5.3 is reported.",
        BASH_50_FEATURES,
        "every-shopt-after-5-0",
    ),
    (
        VER_001, 0,
        "`GLOBSORT` is reported.",
        BASH_50_FEATURES,
        "globsort-variable",
    ),
    (
        VER_001, 0,
        "`declare -I`, `ulimit -R`, `source -p`, `. -p` and `read -E` are "
        "reported.",
        BASH_50_FEATURES,
        "newer-builtin-options",
    ),
    (
        VER_001, 0,
        "`compat50` to `compat53` are not `shopt` names, so this rule does "
        "not report them (OPT-002 does).",
        "compat-levels-are-not-shopt-names",
        "newer-builtin-options",
    ),
    # VER-002: the version guard follows `set -Eeuo pipefail`.
    (
        VER_002, 0,
        "The canonical guard straight after `set -Eeuo pipefail` is accepted.",
        GUARD_AFTER_SET,
        SOMETHING_ELSE_AFTER_SET,
    ),
    (
        VER_002, 0,
        "Something else after the `set` line is reported.",
        GUARD_AFTER_SET,
        SOMETHING_ELSE_AFTER_SET,
    ),
    (
        VER_002, 0,
        "A guard that is not the canonical text is reported.",
        GUARD_AFTER_SET,
        "changed-guard",
    ),
    (
        VER_002, 0,
        "A `set` line with nothing after it is reported.",
        GUARD_AFTER_SET,
        "nothing-after-set",
    ),
    (
        VER_002, 0,
        "Comments between the `set` line and the guard are ignored.",
        "comments-between-set-and-guard-are-ignored",
        SOMETHING_ELSE_AFTER_SET,
    ),
    (
        VER_002, 0,
        "A file with no `set -Eeuo pipefail` is left to ERR-001.",
        "no-strict-mode-line",
        SOMETHING_ELSE_AFTER_SET,
    ),
    (
        VER_002, 0,
        A_LIBRARY_IS_NOT_CHECKED,
        "library",
        SOMETHING_ELSE_AFTER_SET,
    ),
    # OPT-001: `set` appears once, as `set -Eeuo pipefail`.
    (
        OPT_001, 0,
        "A single `set -Eeuo pipefail` is accepted.",
        ONCE,
        "twice",
    ),
    (
        OPT_001, 0,
        "A second `set -Eeuo pipefail` is reported.",
        ONCE,
        "twice",
    ),
    (
        OPT_001, 0,
        "`set -x` is reported.",
        ONCE,
        XTRACE,
    ),
    (
        OPT_001, 0,
        "`set --` is reported.",
        ONCE,
        "set-dash-dash",
    ),
    (
        OPT_001, 0,
        "`set +o ...` is reported.",
        ONCE,
        "plus-o",
    ),
    (
        OPT_001, 0,
        "The word `set` written as text is not a command.",
        "text-is-not-a-command",
        XTRACE,
    ),
    (
        OPT_001, 0,
        "A script with no `set` is left to ERR-001.",
        "no-set-at-all",
        XTRACE,
    ),
    (
        OPT_001, 0,
        "`set -f`, `-v`, `-n`, `-a` and `-C` are reported.",
        ONCE,
        "other-set-options",
    ),
    # OPT-002: `shopt` only for inherit_errexit and nullglob.
    (
        OPT_002, 0,
        "`shopt -s inherit_errexit` and `shopt -s nullglob` are accepted.",
        THE_TWO,
        "globstar",
    ),
    (
        OPT_002, 0,
        "Any other option, such as `globstar`, is reported.",
        THE_TWO,
        "globstar",
    ),
    (
        OPT_002, 0,
        "`shopt -u` is reported.",
        THE_TWO,
        "unset-form",
    ),
    (
        OPT_002, 0,
        "`shopt -q` is reported.",
        THE_TWO,
        "query-form",
    ),
    (
        OPT_002, 0,
        "A bare `shopt` is reported.",
        THE_TWO,
        "bare-shopt",
    ),
    (
        OPT_002, 0,
        "An allowed option mixed with a banned one is reported.",
        THE_TWO,
        "mixed",
    ),
    (
        OPT_002, 0,
        "Both allowed names in one command are accepted.",
        "both-names-in-one-command",
        "mixed",
    ),
    (
        OPT_002, 0,
        "`extglob`, `dotglob`, `nocasematch`, `lastpipe`, `expand_aliases` "
        "and `failglob` are reported.",
        THE_TWO,
        "the-other-options-named-in-the-text",
    ),
    # OPT-003: `shopt -s inherit_errexit` straight after the version
    # guard.
    (
        OPT_003, 0,
        "The line straight after the version guard is accepted.",
        AFTER_GUARD,
        MISSING,
    ),
    (
        OPT_003, 0,
        "A different statement after the guard is reported.",
        AFTER_GUARD,
        MISSING,
    ),
    (
        OPT_003, 0,
        "A guard with nothing after it is reported.",
        AFTER_GUARD,
        "nothing-after-guard",
    ),
    (
        OPT_003, 0,
        "`shopt -s nullglob` in place of `inherit_errexit` is reported.",
        AFTER_GUARD,
        "nullglob-line-instead",
    ),
    (
        OPT_003, 0,
        "With no guard, the line anywhere in the file satisfies the rule.",
        "no-guard-but-shopt-present",
        "no-guard-and-no-shopt",
    ),
    (
        OPT_003, 0,
        "With no guard and no line, the rule is broken.",
        "no-guard-but-shopt-present",
        "no-guard-and-no-shopt",
    ),
    (
        OPT_003, 0,
        A_LIBRARY_IS_NOT_CHECKED,
        "library-is-exempt",
        MISSING,
    ),
    # OPT-004: no `alias`.
    (
        OPT_004, 0,
        "A function in place of an alias is accepted.",
        FUNCTION,
        "alias",
    ),
    (
        OPT_004, 0,
        "`alias` is reported.",
        FUNCTION,
        "alias",
    ),
    (
        OPT_004, 0,
        "`alias` behind a wrapper is reported; the word as text is not.",
        FUNCTION,
        "through-a-wrapper-and-as-text",
    ),
    # LOC-001: sort-sensitive commands need `export LC_COLLATE=C` after
    # the `shopt` line.
    (
        LOC_001, 0,
        "`export LC_COLLATE=C` straight after the `shopt` line is accepted.",
        PINNED,
        NOT_PINNED,
    ),
    (
        LOC_001, 0,
        "A sort-sensitive command with no pin is reported.",
        PINNED,
        NOT_PINNED,
    ),
    (
        LOC_001, 0,
        "A pin that is not straight after the `shopt` line is reported.",
        PINNED,
        "pinned-late",
    ),
    (
        LOC_001, 0,
        "A script with no `shopt` line is reported.",
        PINNED,
        "no-shopt-line",
    ),
    (
        LOC_001, 0,
        "The pin goes after the last of two `shopt` lines.",
        "pin-after-the-last-of-two-shopt-lines",
        "pin-between-the-shopt-lines-is-not-straight-after",
    ),
    (
        LOC_001, 0,
        "A script with no sort-sensitive command needs no pin.",
        "no-sort-sensitive-command",
        NOT_PINNED,
    ),
    (
        LOC_001, 0,
        "A command named only as an argument, as in `find -exec grep`, is "
        "not run.",
        "command-used-only-as-an-argument",
        NOT_PINNED,
    ),
    (
        LOC_001, 0,
        A_LIBRARY_IS_NOT_CHECKED,
        "library",
        NOT_PINNED,
    ),
]
