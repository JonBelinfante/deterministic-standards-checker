# python-kind: library
"""Clauses for PIP, FLO, ARR, FUN, HDC, HDR, REQ and CLI, part 2."""

__all__ = ["CLAUSES"]

FLO_007 = "FLO-007"
CANONICAL_LOOP = "canonical-loop"
NO_IFS = "no-ifs"
FLO_009 = "FLO-009"
BARE = "bare"
BREAK_2 = "break-2"
ARR_001 = "ARR-001"
LITERALS_AND_QUOTED = "literals-and-quoted"
UNQUOTED_VARIABLE = "unquoted-variable"
CAPTURE_THEN_MAPFILE = "capture-then-mapfile"
MAPFILE_WITHOUT_EMPTINESS_TEST = "mapfile-without-emptiness-test"
ARR_002 = "ARR-002"
QUOTED_AT = "quoted-at"
UNQUOTED_AT = "unquoted-at"
ARR_003 = "ARR-003"
DECLARED = "declared"
ASSIGNED_WITHOUT_DECLARATION = "assigned-without-declaration"
ARR_004 = "ARR-004"
LOCAL_AND_READONLY = "local-and-readonly"
TOP_LEVEL_PLAIN = "top-level-plain"
ARR_005 = "ARR-005"
ARRAY_COMMAND = "array-command"

CLAUSES = [
    (
        "FLO-005", 0,
        "`:` with a redirect, which truncates a file, is a real command.",
        "colon-with-redirect",
        "then-colon",
    ),
    (
        "FLO-005", 0,
        "`true` as a stand-in is not covered.",
        "true-is-not-covered",
        "then-colon",
    ),
    # FLO-007: a line-reading loop is `while IFS= read -r line`.
    (
        FLO_007, 0,
        "`while IFS= read -r line` is accepted.",
        CANONICAL_LOOP,
        NO_IFS,
    ),
    (
        FLO_007, 0,
        "A `read` without `IFS=` is reported.",
        CANONICAL_LOOP,
        NO_IFS,
    ),
    (
        FLO_007, 0,
        "A `read` without `-r` is reported.",
        CANONICAL_LOOP,
        "no-r",
    ),
    (
        FLO_007, 0,
        "A `read` into two variables is reported.",
        CANONICAL_LOOP,
        "two-variables",
    ),
    (
        FLO_007, 0,
        "Other `read` options, such as `-d`, make it a different loop and "
        "are reported.",
        CANONICAL_LOOP,
        "other-read-options-are-not-the-standard-form",
    ),
    (
        FLO_007, 0,
        "An empty `IFS` written with double quotes counts.",
        "double-quoted-empty-ifs",
        NO_IFS,
    ),
    (
        FLO_007, 0,
        "A `read` that is not a loop condition is not checked here.",
        "read-outside-a-loop-condition-is-not-checked",
        NO_IFS,
    ),
    (
        FLO_007, 0,
        "`IFS=,` and a `read` with no variable are reported.",
        CANONICAL_LOOP,
        "ifs-not-empty-and-no-variable",
    ),
    # FLO-009: `break` and `continue` take no numeric argument.
    (
        FLO_009, 0,
        "A bare `break` or `continue` is accepted.",
        BARE,
        BREAK_2,
    ),
    (
        FLO_009, 0,
        "`break 2` is reported at the number.",
        BARE,
        BREAK_2,
    ),
    (
        FLO_009, 0,
        "`continue 2` is reported.",
        BARE,
        "continue-2",
    ),
    (
        FLO_009, 0,
        "The words written as text are not commands.",
        "a-function-named-break-text",
        BREAK_2,
    ),
    # ARR-001: array elements are literals or double-quoted expansions;
    # `mapfile` reads a captured variable.
    (
        ARR_001, 0,
        "Literal and double-quoted elements are accepted.",
        LITERALS_AND_QUOTED,
        UNQUOTED_VARIABLE,
    ),
    (
        ARR_001, 0,
        "An unquoted variable as an element is reported.",
        LITERALS_AND_QUOTED,
        UNQUOTED_VARIABLE,
    ),
    (
        ARR_001, 0,
        "A command substitution as an element is reported.",
        LITERALS_AND_QUOTED,
        "command-substitution",
    ),
    (
        ARR_001, 0,
        "Arithmetic and backticks as elements are reported.",
        LITERALS_AND_QUOTED,
        "arithmetic-and-backticks-in-elements",
    ),
    (
        ARR_001, 0,
        "An unquoted pattern such as `*.log` is reported.",
        LITERALS_AND_QUOTED,
        "unquoted-glob",
    ),
    (
        ARR_001, 0,
        "Elements appended with `+=` are checked too.",
        LITERALS_AND_QUOTED,
        "append-form",
    ),
    (
        ARR_001, 0,
        "A quoted command substitution is one element and is accepted.",
        "quoted-command-substitution-is-one-element",
        "command-substitution",
    ),
    (
        ARR_001, 0,
        "Elements with an index, `[0]=x`, are read by their value.",
        "index-assignment-elements",
        UNQUOTED_VARIABLE,
    ),
    (
        ARR_001, 0,
        "Capturing the output first and then `mapfile -t` inside an `if` "
        "that tests it is accepted.",
        CAPTURE_THEN_MAPFILE,
        MAPFILE_WITHOUT_EMPTINESS_TEST,
    ),
    (
        ARR_001, 0,
        "`mapfile` without `-t` is reported.",
        CAPTURE_THEN_MAPFILE,
        "mapfile-without-t",
    ),
    (
        ARR_001, 0,
        "`readarray` without `-t` is reported.",
        CAPTURE_THEN_MAPFILE,
        "readarray",
    ),
    (
        ARR_001, 0,
        "`mapfile` reading straight from a command substitution is reported.",
        CAPTURE_THEN_MAPFILE,
        "mapfile-from-substitution",
    ),
    (
        ARR_001, 0,
        "`mapfile` that is not guarded by a test that the output is not "
        "empty is reported.",
        CAPTURE_THEN_MAPFILE,
        MAPFILE_WITHOUT_EMPTINESS_TEST,
    ),
    (
        ARR_001, 0,
        "`mapfile` reading from a file needs no emptiness test.",
        "mapfile-from-a-file-needs-no-emptiness-test",
        MAPFILE_WITHOUT_EMPTINESS_TEST,
    ),
    (
        ARR_001, 0,
        "`-t` may be one letter in a bundle of options.",
        "mapfile-t-in-a-bundle",
        "mapfile-without-t",
    ),
    (
        ARR_001, 0,
        "A script with no arrays has nothing to check.",
        "no-arrays",
        UNQUOTED_VARIABLE,
    ),
    (
        ARR_001, 0,
        "`\"$@\"` as an element is accepted and an unquoted `$*` is reported.",
        LITERALS_AND_QUOTED,
        "star-among-the-elements",
    ),
    # ARR-002: arrays are expanded only as "${name[@]}".
    (
        ARR_002, 0,
        "`\"${name[@]}\"` is accepted.",
        QUOTED_AT,
        UNQUOTED_AT,
    ),
    (
        ARR_002, 0,
        "An unquoted `${name[@]}` is reported.",
        QUOTED_AT,
        UNQUOTED_AT,
    ),
    (
        ARR_002, 0,
        "`${name[*]}` is reported.",
        QUOTED_AT,
        "star",
    ),
    (
        ARR_002, 0,
        "`$name`, which gives only the first element, is reported.",
        QUOTED_AT,
        "first-element-only",
    ),
    (
        ARR_002, 0,
        "`${name}` without a subscript is reported.",
        QUOTED_AT,
        "braces-without-subscript",
    ),
    (
        ARR_002, 0,
        "A slice must be quoted too.",
        QUOTED_AT,
        "slice-must-be-quoted",
    ),
    (
        ARR_002, 0,
        "An array filled by `mapfile` is recognised as an array.",
        QUOTED_AT,
        "name-taken-from-mapfile",
    ),
    (
        ARR_002, 0,
        "A single element, `${name[0]}`, is accepted.",
        "indexed-element",
        UNQUOTED_AT,
    ),
    (
        ARR_002, 0,
        "Counts and lists of indices may be unquoted.",
        "length-and-keys-unquoted",
        UNQUOTED_AT,
    ),
    (
        ARR_002, 0,
        "A variable that is not an array is not checked.",
        "not-an-array",
        UNQUOTED_AT,
    ),
    (
        ARR_002, 0,
        "An array in a `for` list must be `\"${a[@]}\"`.",
        QUOTED_AT,
        "unquoted-array-in-a-for-list",
    ),
    # ARR-003: arrays are declared explicitly.
    (
        ARR_003, 0,
        "`local -a` and `declare -A` before use are accepted.",
        DECLARED,
        ASSIGNED_WITHOUT_DECLARATION,
    ),
    (
        ARR_003, 0,
        "An array assigned without a declaration is reported.",
        DECLARED,
        ASSIGNED_WITHOUT_DECLARATION,
    ),
    (
        ARR_003, 0,
        "`local name=(...)` without `-a` is reported.",
        DECLARED,
        "local-without-a",
    ),
    (
        ARR_003, 0,
        "A `mapfile` target that is not declared is reported.",
        DECLARED,
        "mapfile-target",
    ),
    (
        ARR_003, 0,
        "A declaration that comes after the use is reported.",
        DECLARED,
        "declared-after-use",
    ),
    (
        ARR_003, 0,
        "A declaration in another function does not count.",
        DECLARED,
        "declared-in-another-function-does-not-count",
    ),
    (
        ARR_003, 0,
        "A top-level declaration serves the functions below it.",
        "declared-at-top-for-use-in-a-function",
        ASSIGNED_WITHOUT_DECLARATION,
    ),
    (
        ARR_003, 0,
        "`readonly -a` is a declaration.",
        "readonly-with-a",
        ASSIGNED_WITHOUT_DECLARATION,
    ),
    (
        ARR_003, 0,
        "A script with no arrays has nothing to check.",
        "no-arrays",
        ASSIGNED_WITHOUT_DECLARATION,
    ),
    (
        ARR_003, 0,
        "`declare -A m` and `local -A n=()` before use are accepted.",
        "associative-arrays-declared",
        ASSIGNED_WITHOUT_DECLARATION,
    ),
    (
        ARR_003, 0,
        "`CLEANUP_PATHS` is declared as an array in `runtime.sh`, so a "
        "script that imports it need not declare it.",
        "array-declared-in-runtime",
        ASSIGNED_WITHOUT_DECLARATION,
    ),
    # ARR-004: temporary arrays are local; top-level arrays are readonly
    # constants.
    (
        ARR_004, 0,
        "`local -a` inside a function and `readonly -a` at the top level are "
        "accepted.",
        LOCAL_AND_READONLY,
        TOP_LEVEL_PLAIN,
    ),
    (
        ARR_004, 0,
        "A plain top-level array is reported.",
        LOCAL_AND_READONLY,
        TOP_LEVEL_PLAIN,
    ),
    (
        ARR_004, 0,
        "A top-level `declare -a` array is reported.",
        LOCAL_AND_READONLY,
        "top-level-variable-array",
    ),
    (
        ARR_004, 0,
        "`declare -a` inside a function, instead of `local -a`, is reported.",
        LOCAL_AND_READONLY,
        "declare-in-function",
    ),
    (
        ARR_004, 0,
        "`readonly -a` inside a function is reported.",
        LOCAL_AND_READONLY,
        "readonly-inside-a-function",
    ),
    (
        ARR_004, 0,
        "Only `CLEANUP_PATHS` is exempt; another name is reported.",
        LOCAL_AND_READONLY,
        "cleanup-paths-exception-is-only-the-name",
    ),
    (
        ARR_004, 0,
        "A plain array assignment in a function is left to ARR-003.",
        "plain-array-in-a-function-is-arr-003s",
        "declare-in-function",
    ),
    (
        ARR_004, 0,
        "A `readonly -A` associative array is accepted.",
        "readonly-associative",
        TOP_LEVEL_PLAIN,
    ),
    # ARR-005: a command held in a variable is an array run as
    # "${cmd[@]}".
    (
        ARR_005, 0,
        "`\"${cmd[@]}\"` in command position is accepted.",
        ARRAY_COMMAND,
        "string-command",
    ),
    (
        ARR_005, 0,
        "An unquoted `$cmd` in command position is reported.",
        ARRAY_COMMAND,
        "string-command",
    ),
    (
        ARR_005, 0,
        "A quoted `\"${cmd}\"` in command position is reported.",
        ARRAY_COMMAND,
        "quoted-variable",
    ),
    (
        ARR_005, 0,
        "An unquoted array expansion is not the accepted form.",
        ARRAY_COMMAND,
        "unquoted-array-expansion-is-not-the-form",
    ),
]
