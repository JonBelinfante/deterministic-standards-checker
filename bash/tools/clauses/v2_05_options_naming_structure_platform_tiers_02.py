# python-kind: library
"""Clauses of v2_05_options_naming_structure_platform_tiers, part 2."""

__all__ = ["CLAUSES"]

LOC_001 = "LOC-001"
PINNED = "pinned"
SUB_001 = "SUB-001"
IN_A_SUBSHELL_OR_SUBSTITUTION = "in-a-subshell-or-substitution"
BARE_CD = "bare-cd"
SUB_002 = "SUB-002"
SINGLE_AND_SUBSTITUTION = "single-and-substitution"
NESTED = "nested"
SUB_004 = "SUB-004"
AFTER_FUNCTIONS_BEFORE_MAIN = "after-functions-before-main"
BEFORE_THE_FUNCTIONS = "before-the-functions"
NAM_001 = "NAM-001"
SNAKE_CASE = "snake-case"
CAMEL_CASE = "camel-case"
NAM_002 = "NAM-002"
CONSTANTS_AND_STATE = "constants-and-state"
LOWER_CASE = "lower-case"
NAM_003 = "NAM-003"
ALL_LOCAL = "all-local"
GLOBAL_ASSIGNMENT = "global-assignment"
NAM_004 = "NAM-004"
LOOP_COUNTERS_AND_NAMES = "loop-counters-and-names"
SINGLE_LETTER_VARIABLE = "single-letter-variable"

CLAUSES = [
    (
        LOC_001, 0,
        "`comm` is a sort-sensitive command and needs the pin.",
        PINNED,
        "comm-needs-the-pin",
    ),
    (
        LOC_001, 0,
        "`join` is a sort-sensitive command and needs the pin.",
        PINNED,
        "join-needs-the-pin",
    ),
    (
        LOC_001, 0,
        "`sed` is a sort-sensitive command and needs the pin.",
        PINNED,
        "sed-needs-the-pin",
    ),
    (
        LOC_001, 0,
        "`export LC_ALL=C` does not stand in for `export LC_COLLATE=C`.",
        PINNED,
        "lc-all-is-not-the-pin",
    ),
    (
        LOC_001, 0,
        "`LC_COLLATE=C.UTF-8` is not the pin: the value is exactly `C`.",
        PINNED,
        "lc-collate-with-a-locale-name",
    ),
    (
        LOC_001, 0,
        "`LC_COLLATE=C` without `export` is not the pin.",
        PINNED,
        "pin-without-export",
    ),
    (
        LOC_001, 0,
        "A sort-sensitive command inside `$(...)` is found.",
        PINNED,
        "sort-in-a-command-substitution",
    ),
    (
        LOC_001, 0,
        "A sort-sensitive command behind a wrapper such as `nice` is found.",
        PINNED,
        "sort-behind-a-wrapper",
    ),
    # SUB-001: `cd` only inside a subshell or a command substitution; no
    # `pushd` or `popd`.
    (
        SUB_001, 0,
        "`( cd dir && ... )` is accepted.",
        IN_A_SUBSHELL_OR_SUBSTITUTION,
        BARE_CD,
    ),
    (
        SUB_001, 0,
        "A bare `cd` is reported.",
        IN_A_SUBSHELL_OR_SUBSTITUTION,
        BARE_CD,
    ),
    (
        SUB_001, 0,
        "`cd` in a `{ }` group is not enough.",
        IN_A_SUBSHELL_OR_SUBSTITUTION,
        "cd-in-a-group",
    ),
    (
        SUB_001, 0,
        "`command cd` is reported.",
        IN_A_SUBSHELL_OR_SUBSTITUTION,
        "cd-through-command",
    ),
    (
        SUB_001, 0,
        "`pushd` and `popd` are reported.",
        IN_A_SUBSHELL_OR_SUBSTITUTION,
        "pushd-and-popd",
    ),
    (
        SUB_001, 0,
        "`cd` inside backticks is a command substitution.",
        "cd-in-backticks-is-a-substitution",
        BARE_CD,
    ),
    (
        SUB_001, 0,
        "A `{ }` group inside a subshell is inside a subshell.",
        "cd-in-a-group-inside-a-subshell",
        "cd-in-a-group",
    ),
    (
        SUB_001, 0,
        "The word `cd` written as text is not a command.",
        "cd-as-text",
        BARE_CD,
    ),
    # SUB-002: subshells do not nest.
    (
        SUB_002, 0,
        "One subshell, or a subshell and a substitution, is accepted.",
        SINGLE_AND_SUBSTITUTION,
        NESTED,
    ),
    (
        SUB_002, 0,
        "A subshell inside a subshell is reported.",
        SINGLE_AND_SUBSTITUTION,
        NESTED,
    ),
    (
        SUB_002, 0,
        "A subshell after a command inside a subshell is reported.",
        SINGLE_AND_SUBSTITUTION,
        "after-a-command",
    ),
    (
        SUB_002, 0,
        "Each inner group of a deep nest is reported.",
        SINGLE_AND_SUBSTITUTION,
        "deep-nesting-reports-each-inner-group",
    ),
    (
        SUB_002, 0,
        "A command substitution between two groups starts a new context.",
        "substitution-between-groups-resets-the-context",
        NESTED,
    ),
    (
        SUB_002, 0,
        "`(( ))` is arithmetic, not a group.",
        "arithmetic-is-not-a-group",
        NESTED,
    ),
    (
        SUB_002, 0,
        "A script with no subshell has nothing to check.",
        "none",
        NESTED,
    ),
    # SUB-004: the only traps are the two canonical lines, in place.
    (
        SUB_004, 0,
        "The two canonical traps after the functions and before `main "
        "\"$@\"` are accepted.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        BEFORE_THE_FUNCTIONS,
    ),
    (
        SUB_004, 0,
        "A trap before the functions is reported.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        BEFORE_THE_FUNCTIONS,
    ),
    (
        SUB_004, 0,
        "A trap after `main \"$@\"` is reported.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        "traps-after-main",
    ),
    (
        SUB_004, 0,
        "A third trap is reported.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        "extra-trap",
    ),
    (
        SUB_004, 0,
        "A trap inside a function is reported.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        "inside-a-function",
    ),
    (
        SUB_004, 0,
        "A trap with another handler is reported.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        "trap-with-a-different-handler",
    ),
    (
        SUB_004, 0,
        "A missing `trap cleanup EXIT` is reported.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        "no-exit-trap",
    ),
    (
        SUB_004, 0,
        "A script with no traps at all is reported.",
        AFTER_FUNCTIONS_BEFORE_MAIN,
        "no-traps-at-all",
    ),
    (
        SUB_004, 0,
        "The `trap` command inside `trap_signals` is not one of the script's "
        "traps; the call `trap_signals` follows the two canonical traps "
        "(decision 024).",
        "the-trap-inside-trap-signals-is-not-counted",
        BEFORE_THE_FUNCTIONS,
    ),
    # NAM-001: function names.
    (
        NAM_001, 0,
        "`lower_snake_case` names are accepted.",
        SNAKE_CASE,
        CAMEL_CASE,
    ),
    (
        NAM_001, 0,
        "A camel-case name is reported.",
        SNAKE_CASE,
        CAMEL_CASE,
    ),
    (
        NAM_001, 0,
        "An upper-case name is reported.",
        SNAKE_CASE,
        "upper-case",
    ),
    (
        NAM_001, 0,
        "A hyphen in the name is reported.",
        SNAKE_CASE,
        "hyphen",
    ),
    (
        NAM_001, 0,
        "A double underscore is reported.",
        SNAKE_CASE,
        "double-underscore",
    ),
    (
        NAM_001, 0,
        "A digit may be in the name but not first.",
        SNAKE_CASE,
        "digits-are-allowed-but-not-leading",
    ),
    (
        NAM_001, 0,
        "A library function may be `lib_name::func`.",
        "library-namespace",
        CAMEL_CASE,
    ),
    # NAM-002: top-level constants.
    (
        NAM_002, 0,
        "`readonly` constants in upper snake case, `RUN_LOG`, "
        "`CLEANUP_PATHS` and the locale pin are accepted.",
        CONSTANTS_AND_STATE,
        "not-readonly",
    ),
    (
        NAM_002, 0,
        "A top-level constant that is not `readonly` is reported.",
        CONSTANTS_AND_STATE,
        "not-readonly",
    ),
    (
        NAM_002, 0,
        "A top-level name in lower case is reported.",
        CONSTANTS_AND_STATE,
        LOWER_CASE,
    ),
    (
        NAM_002, 0,
        "`readonly` with a lower-case name is reported.",
        CONSTANTS_AND_STATE,
        "readonly-with-lower-case-name",
    ),
    (
        NAM_002, 0,
        "Another mutable top-level variable is reported.",
        CONSTANTS_AND_STATE,
        "mutable-extra",
    ),
    (
        NAM_002, 0,
        "An assignment inside a top-level `if` is still top level.",
        CONSTANTS_AND_STATE,
        "assignment-inside-a-top-level-if",
    ),
    (
        NAM_002, 0,
        "An assignment inside a function nested in a top-level `if` is not "
        "top level.",
        "nested-function-is-not-top-level",
        "assignment-inside-a-top-level-if",
    ),
    (
        NAM_002, 0,
        "Assignments inside functions are not top level.",
        "assignments-inside-functions-are-not-top-level",
        LOWER_CASE,
    ),
    (
        NAM_002, 0,
        "A value given to one command (`IFS=, cmd`) is not a variable.",
        "prefix-assignment-is-not-a-variable",
        LOWER_CASE,
    ),
    # NAM-003: variables in functions are local and lower snake case.
    (
        NAM_003, 0,
        "Variables declared `local` earlier in the function are accepted.",
        ALL_LOCAL,
        GLOBAL_ASSIGNMENT,
    ),
    (
        NAM_003, 0,
        "An assignment to a variable not declared `local` is reported.",
        ALL_LOCAL,
        GLOBAL_ASSIGNMENT,
    ),
    (
        NAM_003, 0,
        "A loop variable that is not `local` is reported.",
        ALL_LOCAL,
        "loop-variable-not-local",
    ),
    (
        NAM_003, 0,
        "A `local` declared after the first assignment is reported.",
        ALL_LOCAL,
        "declared-after-use",
    ),
    (
        NAM_003, 0,
        "A `local` name in camel case is reported.",
        ALL_LOCAL,
        "local-in-camel-case",
    ),
    (
        NAM_003, 0,
        "The target of `printf -v` is an assignment.",
        ALL_LOCAL,
        "printf-v-target",
    ),
    (
        NAM_003, 0,
        "A `read -a` target that is not `local` is reported; the `IFS` "
        "prefix is not an assignment.",
        ALL_LOCAL,
        "prefix-assignment-is-not-a-function-variable",
    ),
    (
        NAM_003, 0,
        "`RUN_LOG` in `start_run_log` and `CLEANUP_PATHS` appends are "
        "exceptions.",
        "the-allowed-exceptions",
        GLOBAL_ASSIGNMENT,
    ),
    (
        NAM_003, 0,
        "A `local` declared in an earlier statement of a branch counts.",
        "local-declared-in-an-earlier-statement-of-a-branch",
        "declared-after-use",
    ),
    (
        NAM_003, 0,
        "A top-level assignment is not in a function.",
        "top-level-assignment-is-not-in-a-function",
        GLOBAL_ASSIGNMENT,
    ),
    # NAM-004: no single-letter names except i, j and k.
    (
        NAM_004, 0,
        "`i`, `j` and `k` and longer names are accepted.",
        LOOP_COUNTERS_AND_NAMES,
        SINGLE_LETTER_VARIABLE,
    ),
    (
        NAM_004, 0,
        "Another single-letter variable is reported.",
        LOOP_COUNTERS_AND_NAMES,
        SINGLE_LETTER_VARIABLE,
    ),
    (
        NAM_004, 0,
        "A single upper-case letter is reported.",
        LOOP_COUNTERS_AND_NAMES,
        "upper-case-single-letter",
    ),
    (
        NAM_004, 0,
        "A single-letter `read` target is reported.",
        LOOP_COUNTERS_AND_NAMES,
        "read-target",
    ),
    (
        NAM_004, 0,
        "A single-letter function name is reported.",
        LOOP_COUNTERS_AND_NAMES,
        "single-letter-function",
    ),
    (
        NAM_004, 0,
        "A value given to one command by a prefix assignment is not a "
        "variable.",
        "prefix-assignment",
        SINGLE_LETTER_VARIABLE,
    ),
]
