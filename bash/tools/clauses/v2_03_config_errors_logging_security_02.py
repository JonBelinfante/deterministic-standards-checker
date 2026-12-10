# python-kind: library
"""Clauses for CFG, ERR, OBS and SEC, part 2."""

__all__ = ["CLAUSES"]

CFG_007 = "CFG-007"
CHECKED_AND_CALLED = "checked-and-called"
NOT_CHECKED = "not-checked"
CFG_008 = "CFG-008"
CANONICAL_LINES = "canonical-lines"
SOURCE_WITHOUT_DECLARATION = "source-without-declaration"
ERR_001 = "ERR-001"
STRICT_MODE_FIRST = "strict-mode-first"
MISSING = "missing"
ERR_002 = "ERR-002"
NO_RELAXING = "no-relaxing"
SET_PLUS_E = "set-plus-e"
ERR_003 = "ERR-003"
DECLARE_THEN_ASSIGN = "declare-then-assign"
LOCAL_WITH_SUBSTITUTION = "local-with-substitution"
ERR_004 = "ERR-004"
ADDED_STRAIGHT_AWAY = "added-straight-away"
NEVER_ADDED = "never-added"
ERR_006 = "ERR-006"
EXPLICIT_IF = "explicit-if"

CLAUSES = [
    # CFG-007: required environment values are checked in
    # `check_environment`.
    (
        CFG_007, 0,
        "A required value that `check_environment` tests with `[[ -z ]]` and "
        "`die 2` is accepted.",
        CHECKED_AND_CALLED,
        NOT_CHECKED,
    ),
    (
        CFG_007, 0,
        "A required value that is not tested in `check_environment` is "
        "reported.",
        CHECKED_AND_CALLED,
        NOT_CHECKED,
    ),
    (
        CFG_007, 0,
        "The message must be exactly `NAME must be set`.",
        CHECKED_AND_CALLED,
        "wrong-message",
    ),
    (
        CFG_007, 0,
        "`main` must call `check_environment`.",
        CHECKED_AND_CALLED,
        "never-called",
    ),
    (
        CFG_007, 0,
        "The call must come after the argument loop.",
        "checked",
        "called-before-arguments",
    ),
    (
        CFG_007, 0,
        "A value with a default is not required.",
        "defaults-are-not-required-values",
        NOT_CHECKED,
    ),
    (
        CFG_007, 0,
        "`CONFIG_FILE` is optional and needs no check.",
        "config-file-is-optional",
        NOT_CHECKED,
    ),
    (
        CFG_007, 0,
        "A script with a check and no `main` is left to STX-003.",
        "no-main",
        "never-called",
    ),
    # CFG-008: reading a configuration file.
    (
        CFG_008, 0,
        "The two canonical lines, in the right place, are accepted.",
        CANONICAL_LINES,
        SOURCE_WITHOUT_DECLARATION,
    ),
    (
        CFG_008, 0,
        "A `source` of the configuration file without the `CONFIG_FILE` "
        "declaration is reported.",
        CANONICAL_LINES,
        SOURCE_WITHOUT_DECLARATION,
    ),
    (
        CFG_008, 0,
        "`CONFIG_FILE` declared after other imports is reported.",
        CANONICAL_LINES,
        "after-other-imports",
    ),
    (
        CFG_008, 0,
        "Any other `source` is reported.",
        CANONICAL_LINES,
        "other-source",
    ),
    (
        CFG_008, 0,
        "The `.` command is reported as well.",
        CANONICAL_LINES,
        "dot-command",
    ),
    (
        CFG_008, 0,
        "A `CONFIG_FILE` that is declared and never read is reported.",
        CANONICAL_LINES,
        "declared-but-never-read",
    ),
    (
        CFG_008, 0,
        "A load line that is not exactly the canonical one is reported.",
        CANONICAL_LINES,
        "other-text-in-the-load-line",
    ),
    (
        CFG_008, 0,
        "A library import is left to LIB-001.",
        "library-import-is-lib-001s",
        "other-source",
    ),
    (
        CFG_008, 0,
        "A script that reads no configuration file is not affected.",
        "no-configuration-file",
        SOURCE_WITHOUT_DECLARATION,
    ),
    (
        CFG_008, 0,
        "A script with nothing to source has nothing to check.",
        "nothing-to-check",
        SOURCE_WITHOUT_DECLARATION,
    ),
    # ERR-001: the first statement is `set -Eeuo pipefail`.
    (
        ERR_001, 0,
        "`set -Eeuo pipefail` as the first statement is accepted.",
        STRICT_MODE_FIRST,
        MISSING,
    ),
    (
        ERR_001, 0,
        "A first statement that is something else is reported.",
        STRICT_MODE_FIRST,
        "something-else-first",
    ),
    (
        ERR_001, 0,
        "Weaker options such as `set -eu` are reported.",
        STRICT_MODE_FIRST,
        "weaker-options",
    ),
    (
        ERR_001, 0,
        "The same options in another order are reported.",
        STRICT_MODE_FIRST,
        "other-order",
    ),
    (
        ERR_001, 0,
        "An extra word after the options is reported.",
        STRICT_MODE_FIRST,
        "set-with-extra-word",
    ),
    (
        ERR_001, 0,
        "A library, which sets nothing for its caller, is not checked.",
        "library-is-exempt",
        MISSING,
    ),
    (
        ERR_001, 0,
        "A library that has statements of its own is still not checked.",
        "library-with-statements",
        MISSING,
    ),
    (
        ERR_001, 0,
        "A file with only comments has no first statement.",
        "comments-only",
        MISSING,
    ),
    # ERR-002: strict mode is not relaxed.
    (
        ERR_002, 0,
        "`set +e` is reported.",
        NO_RELAXING,
        SET_PLUS_E,
    ),
    (
        ERR_002, 0,
        "`set +eu`, a bundle that includes `e` or `u`, is reported.",
        NO_RELAXING,
        "set-plus-eu",
    ),
    (
        ERR_002, 0,
        "`set +o pipefail` is reported.",
        NO_RELAXING,
        "set-plus-o-pipefail",
    ),
    (
        ERR_002, 0,
        "Several relaxations in one file are each reported.",
        NO_RELAXING,
        "options-off",
    ),
    (
        ERR_002, 0,
        "A relaxation behind a wrapper or inside a function is reported.",
        NO_RELAXING,
        "through-a-wrapper-and-in-function",
    ),
    (
        ERR_002, 0,
        "Other `+` options, and words after `--`, are not relaxations of "
        "strict mode.",
        "other-plus-options-are-fine",
        SET_PLUS_E,
    ),
    (
        ERR_002, 0,
        "The text `set +e` as an argument to another command is not a "
        "command.",
        "text-is-not-a-command",
        SET_PLUS_E,
    ),
    (
        ERR_002, 0,
        "`set +o errexit` and `set +o nounset` are reported.",
        NO_RELAXING,
        "relaxing-errexit-and-nounset-by-name",
    ),
    # ERR-003: declare and assign separately.
    (
        ERR_003, 0,
        "`local x; x=\"$(cmd)\"` is accepted.",
        DECLARE_THEN_ASSIGN,
        LOCAL_WITH_SUBSTITUTION,
    ),
    (
        ERR_003, 0,
        "`local x=\"$(cmd)\"` is reported, because `local` hides the status "
        "of `cmd`.",
        DECLARE_THEN_ASSIGN,
        LOCAL_WITH_SUBSTITUTION,
    ),
    (
        ERR_003, 0,
        "`readonly NAME=\"$(cmd)\"` is reported.",
        DECLARE_THEN_ASSIGN,
        "readonly-with-substitution",
    ),
    (
        ERR_003, 0,
        "`export` with a command substitution is reported.",
        DECLARE_THEN_ASSIGN,
        "export-with-backticks-in-text",
    ),
    (
        ERR_003, 0,
        "Every declaration command is covered, one finding for each "
        "assignment.",
        DECLARE_THEN_ASSIGN,
        "each-declaration-command",
    ),
    (
        ERR_003, 0,
        "A substitution inside a longer word is still a command substitution.",
        DECLARE_THEN_ASSIGN,
        "substitution-inside-a-longer-word",
    ),
    (
        ERR_003, 0,
        "Arithmetic `$(( ))` and plain literals are not command "
        "substitutions.",
        "literal-and-arithmetic",
        LOCAL_WITH_SUBSTITUTION,
    ),
    (
        ERR_003, 0,
        "A plain assignment, with no declaration command, is accepted.",
        "plain-assignment-is-fine",
        LOCAL_WITH_SUBSTITUTION,
    ),
    (
        ERR_003, 0,
        "A declaration with no value is accepted.",
        "declaration-without-value",
        LOCAL_WITH_SUBSTITUTION,
    ),
    (
        ERR_003, 0,
        "`typeset` with a command substitution is reported.",
        DECLARE_THEN_ASSIGN,
        "typeset-with-a-substitution",
    ),
    (
        ERR_003, 0,
        "An unquoted command substitution in a declaration is reported.",
        DECLARE_THEN_ASSIGN,
        "unquoted-substitution",
    ),
    (
        ERR_003, 0,
        "A flag before the name, as in `declare -r`, does not hide the "
        "substitution.",
        DECLARE_THEN_ASSIGN,
        "declare-with-a-flag",
    ),
    # ERR-004: every `mktemp` result is added to CLEANUP_PATHS straight
    # away.
    (
        ERR_004, 0,
        "A result added on the very next statement is accepted.",
        ADDED_STRAIGHT_AWAY,
        NEVER_ADDED,
    ),
    (
        ERR_004, 0,
        "A result that is never added is reported.",
        ADDED_STRAIGHT_AWAY,
        NEVER_ADDED,
    ),
    (
        ERR_004, 0,
        "A result added later, not on the next statement, is reported.",
        ADDED_STRAIGHT_AWAY,
        "added-late",
    ),
    (
        ERR_004, 0,
        "A different variable added on the next statement is reported.",
        ADDED_STRAIGHT_AWAY,
        "different-variable-added",
    ),
    (
        ERR_004, 0,
        "A `mktemp` whose result is not stored in a variable is reported.",
        ADDED_STRAIGHT_AWAY,
        "not-stored",
    ),
    (
        ERR_004, 0,
        "A `mktemp` that is the last statement of a block is reported.",
        ADDED_STRAIGHT_AWAY,
        "last-statement-in-block",
    ),
    (
        ERR_004, 0,
        "`mktemp` behind a wrapper is checked.",
        ADDED_STRAIGHT_AWAY,
        "through-a-wrapper",
    ),
    (
        ERR_004, 0,
        "The run log, which is kept, is exempt.",
        "run-log-exempt",
        NEVER_ADDED,
    ),
    (
        ERR_004, 0,
        "The run log made by `start_run_log` is exempt.",
        "run-log-is-kept",
        NEVER_ADDED,
    ),
    (
        ERR_004, 0,
        "The word `mktemp` written as text is not a command.",
        "mktemp-as-text",
        NEVER_ADDED,
    ),
    (
        ERR_004, 0,
        "`mktemp -d` followed by the append is accepted.",
        "mktemp-d",
        "assignment-instead-of-append",
    ),
    (
        ERR_004, 0,
        "The path must be appended quoted as `\"${tmp}\"`.",
        ADDED_STRAIGHT_AWAY,
        "unquoted-path-in-the-append",
    ),
    (
        ERR_004, 0,
        "`CLEANUP_PATHS=(...)` in place of `+=` is reported.",
        ADDED_STRAIGHT_AWAY,
        "assignment-instead-of-append",
    ),
    (
        ERR_004, 0,
        "A statement that follows the `mktemp` may be a compound command.",
        "followed-by-a-loop",
        "unmarked-before-a-loop",
    ),
    (
        ERR_004, 0,
        "`tmp=\"$(mktemp)\" || die ...` followed by the append is accepted.",
        "mktemp-or-die",
        "never-added",
    ),
    (
        ERR_004, 0,
        "An addition to CLEANUP_PATHS inside a subshell is reported.",
        ADDED_STRAIGHT_AWAY,
        "added-in-a-subshell",
    ),
    (
        ERR_004, 0,
        "A function that adds to CLEANUP_PATHS is called as a plain "
        "statement, not in a command substitution.",
        "function-called-as-a-statement",
        "function-called-in-a-substitution",
    ),
    (
        ERR_004, 0,
        "A function that adds to CLEANUP_PATHS is not called in a pipeline "
        "or a background job.",
        "function-called-as-a-statement",
        "function-called-in-a-pipeline",
    ),
    (
        ERR_004, 0,
        "`unset` of CLEANUP_PATHS is reported.",
        ADDED_STRAIGHT_AWAY,
        "unset-of-the-array",
    ),
    (
        ERR_004, 0,
        "Only the declaration `declare -a CLEANUP_PATHS=()` may assign to "
        "CLEANUP_PATHS; a later reset is reported.",
        "declared-at-the-top",
        "reset-of-the-array",
    ),
    # ERR-006 (a risky rule): no `|| true` and no `|| :`.
    (
        ERR_006, 0,
        "`|| true` is reported.",
        EXPLICIT_IF,
        "or-true",
    ),
    (
        ERR_006, 0,
        "`|| :` is reported.",
        EXPLICIT_IF,
        "or-colon",
    ),
    (
        ERR_006, 0,
        "`|| true` at the end of a longer chain is reported.",
        "or-with-a-real-handler",
        "in-a-chain",
    ),
    (
        ERR_006, 0,
        "`|| true` inside a function is reported.",
        EXPLICIT_IF,
        "inside-a-function",
    ),
    (
        ERR_006, 0,
        "Both `true` and `:` are caught in one file.",
        EXPLICIT_IF,
        "true-and-colon",
    ),
]
