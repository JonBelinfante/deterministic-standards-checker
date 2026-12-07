# python-kind: library
"""Clauses for PRS, FMT, LAY, WSP, QUO and BAN, part 3."""

__all__ = ["CLAUSES"]

WSP_006 = "WSP-006"
OPERATOR_SPACING = "operator-spacing"
QUO_001 = "QUO-001"
QUOTED_EXPANSIONS = "quoted-expansions"
UNQUOTED_VARIABLE = "unquoted-variable"
QUO_002 = "QUO-002"
QUOTED_AT = "quoted-at"
UNQUOTED_AT = "unquoted-at"
QUO_003 = "QUO-003"
BRACES_AND_SPECIAL_PARAMETERS = "braces-and-special-parameters"
NO_BRACES = "no-braces"
QUO_004 = "QUO-004"
SINGLE_QUOTES_FOR_TEXT = "single-quotes-for-text"
DOUBLE_QUOTES_WITHOUT_EXPANSION = "double-quotes-without-expansion"
QUO_005 = "QUO-005"
READONLY_PATTERN = "readonly-pattern"
BAN_001 = "BAN-001"
NO_EVAL = "no-eval"
BAN_002 = "BAN-002"
BAN_003 = "BAN-003"
DOUBLE_BRACKETS = "double-brackets"
BAN_004 = "BAN-004"
NAME_AND_PARENTHESES = "name-and-parentheses"
BAN_005 = "BAN-005"
SOURCE_DOUBLE_QUOTED_PATH = "source-double-quoted-path"
BAN_006 = "BAN-006"
ARITHMETIC_COMMANDS = "arithmetic-commands"

CLAUSES = [
    (
        WSP_006, 0,
        "A redirect with no spaces is reported.",
        OPERATOR_SPACING,
        "redirect-without-spaces",
    ),
    (
        WSP_006, 0,
        "A space between `<<` and a here-document delimiter is reported.",
        "heredoc-delimiter",
        "heredoc-delimiter-spaced",
    ),
    (
        WSP_006, 0,
        "A comparison in a C-style `for` header needs a space either side.",
        "c-style-for-spaced-operators",
        "c-style-for-comparison-without-spaces",
    ),
    (
        WSP_006, 0,
        "A space is needed after an assignment operator in the header.",
        "c-style-for-spaced-operators",
        "c-style-for-assignment-missing-the-space-after",
    ),
    (
        WSP_006, 0,
        "`>>`, `<<<`, `&&` and `||` without spaces are reported.",
        OPERATOR_SPACING,
        "no-space-around-redirects-and-lists",
    ),
    (
        WSP_006, 0,
        "`x<y`, `x&&y` and `$(( a<<2 ))` without spaces are reported.",
        OPERATOR_SPACING,
        "no-space-in-arithmetic",
    ),
    (
        WSP_006, 0,
        "`2>&1` and `>&2` need no spaces.",
        "descriptor-forms",
        "no-space-around-redirects-and-lists",
    ),
    # QUO-001: expansions in command words are double-quoted.
    (
        QUO_001, 0,
        "Quoted expansions are accepted.",
        QUOTED_EXPANSIONS,
        UNQUOTED_VARIABLE,
    ),
    (
        QUO_001, 0,
        "An unquoted variable in a command word is reported.",
        QUOTED_EXPANSIONS,
        UNQUOTED_VARIABLE,
    ),
    (
        QUO_001, 0,
        "An unquoted command substitution is reported.",
        QUOTED_EXPANSIONS,
        "unquoted-substitution",
    ),
    (
        QUO_001, 0,
        "An unquoted list item in a `for` loop is reported.",
        QUOTED_EXPANSIONS,
        "unquoted-loop-list",
    ),
    (
        QUO_001, 0,
        "An unquoted array element is reported.",
        QUOTED_EXPANSIONS,
        "unquoted-array-element",
    ),
    (
        QUO_001, 0,
        "An unquoted redirect target is reported.",
        QUOTED_EXPANSIONS,
        "unquoted-redirect-target",
    ),
    (
        QUO_001, 0,
        "Inside `[[ ]]`, in assignments, `case` subjects and arithmetic, no "
        "quotes are needed.",
        "exceptions",
        UNQUOTED_VARIABLE,
    ),
    (
        QUO_001, 0,
        "`${#name}`, `$#`, `$?`, `$$`, `$!`, `local y=$x` and an array "
        "subscript need no quotes.",
        "unquoted-exceptions",
        UNQUOTED_VARIABLE,
    ),
    (
        QUO_001, 0,
        "An unquoted `${x:-d}` or `${arr[@]}` is reported.",
        QUOTED_EXPANSIONS,
        "unquoted-default-and-array",
    ),
    (
        QUO_001, 0,
        "An unquoted here-string word is reported.",
        QUOTED_EXPANSIONS,
        "unquoted-here-string",
    ),
    (
        QUO_001, 0,
        "Unquoted positional parameters and `$-` are reported.",
        QUOTED_EXPANSIONS,
        "unquoted-positional-and-dash",
    ),
    # QUO-002: use "$@".
    (
        QUO_002, 0,
        "`\"$@\"` is accepted.",
        QUOTED_AT,
        UNQUOTED_AT,
    ),
    (
        QUO_002, 0,
        "An unquoted `$@` is reported.",
        QUOTED_AT,
        UNQUOTED_AT,
    ),
    (
        QUO_002, 0,
        "`$*` is reported.",
        QUOTED_AT,
        "star",
    ),
    (
        QUO_002, 0,
        "`\"$*\"` is reported.",
        QUOTED_AT,
        "quoted-star",
    ),
    (
        QUO_002, 0,
        "`${@}`, `\"${*}\"`, `a=$*` and `for x in $@` are reported.",
        QUOTED_AT,
        "braced-and-assigned-forms",
    ),
    (
        QUO_002, 0,
        "`\"${@}\"`, `a=\"$@\"` and `for x in \"$@\"` are accepted.",
        "braced-quoted-at",
        UNQUOTED_AT,
    ),
    # QUO-003: braces.
    (
        QUO_003, 0,
        "`${name}` and the special parameters `$1`, `$@`, `$?` and `$#` are "
        "accepted.",
        BRACES_AND_SPECIAL_PARAMETERS,
        NO_BRACES,
    ),
    (
        QUO_003, 0,
        "A variable written `$name` without braces is reported.",
        BRACES_AND_SPECIAL_PARAMETERS,
        NO_BRACES,
    ),
    (
        QUO_003, 0,
        "`\"$HOME\"` and `\"$RANDOM\"` are reported: only positional and "
        "special parameters go without braces.",
        BRACES_AND_SPECIAL_PARAMETERS,
        "named-variables-without-braces",
    ),
    (
        QUO_003, 0,
        "`$0`, `$-` and `$_` need no braces.",
        "zero-dash-and-underscore",
        NO_BRACES,
    ),
    # QUO-004: single quotes for text, double quotes only when
    # expanding.
    (
        QUO_004, 0,
        "Single quotes around text with no expansion are accepted.",
        SINGLE_QUOTES_FOR_TEXT,
        DOUBLE_QUOTES_WITHOUT_EXPANSION,
    ),
    (
        QUO_004, 0,
        "Double quotes with nothing to expand are reported.",
        SINGLE_QUOTES_FOR_TEXT,
        DOUBLE_QUOTES_WITHOUT_EXPANSION,
    ),
    (
        QUO_004, 0,
        "Empty double quotes are reported.",
        SINGLE_QUOTES_FOR_TEXT,
        "empty-double-quotes",
    ),
    (
        QUO_004, 0,
        "Double quotes that expand, or that are needed, are accepted.",
        "double-quotes-that-expand-or-need-them",
        DOUBLE_QUOTES_WITHOUT_EXPANSION,
    ),
    (
        QUO_004, 0,
        "Double quotes around an apostrophe or an escaped `$` are needed and "
        "accepted.",
        "double-quotes-that-are-needed",
        DOUBLE_QUOTES_WITHOUT_EXPANSION,
    ),
    (
        QUO_004, 0,
        "`\"~\"` and `\"a b\"` are reported.",
        SINGLE_QUOTES_FOR_TEXT,
        "quotes-with-nothing-to-expand",
    ),
    # QUO-005: the right side of `=~` is an unquoted readonly pattern
    # constant.
    (
        QUO_005, 0,
        "An unquoted expansion of a `readonly` pattern constant is accepted.",
        READONLY_PATTERN,
        "inline-pattern",
    ),
    (
        QUO_005, 0,
        "A pattern written inline is reported.",
        READONLY_PATTERN,
        "inline-pattern",
    ),
    (
        QUO_005, 0,
        "A pattern held in an ordinary variable is reported.",
        READONLY_PATTERN,
        "pattern-in-a-variable",
    ),
    (
        QUO_005, 0,
        "A quoted constant, which matches as text, is reported.",
        READONLY_PATTERN,
        "quoted-constant",
    ),
    (
        QUO_005, 0,
        "An unquoted inline pattern, `=~ ^a`, is reported.",
        READONLY_PATTERN,
        "unquoted-inline-pattern",
    ),
    # BAN-001 to BAN-011.
    (
        BAN_001, 0,
        "`eval` is reported.",
        NO_EVAL,
        "eval-a-command",
    ),
    (
        BAN_001, 0,
        "`eval` behind a wrapper such as `sudo` or `env` is reported.",
        NO_EVAL,
        "eval-through-command",
    ),
    (
        BAN_001, 0,
        "`eval` behind `command` or `builtin` is reported.",
        NO_EVAL,
        "eval-behind-command-and-builtin",
    ),
    (
        BAN_001, 0,
        "The word `eval` as an argument is not a command.",
        "eval-as-text",
        "eval-behind-command-and-builtin",
    ),
    (
        BAN_002, 0,
        "Backtick command substitution is reported.",
        "dollar-parenthesis",
        "backticks",
    ),
    (
        BAN_002, 0,
        "Backticks inside double quotes or a here-document body are reported.",
        "dollar-parenthesis",
        "backticks-in-quotes-and-here-documents",
    ),
    (
        BAN_002, 0,
        "Backticks inside single quotes are text and are accepted.",
        "backticks-in-single-quotes",
        "backticks-in-quotes-and-here-documents",
    ),
    (
        BAN_003, 0,
        "`[[ ]]` is accepted.",
        DOUBLE_BRACKETS,
        "single-brackets",
    ),
    (
        BAN_003, 0,
        "`[ ]` is reported.",
        DOUBLE_BRACKETS,
        "single-brackets",
    ),
    (
        BAN_003, 0,
        "`test` is reported.",
        DOUBLE_BRACKETS,
        "test-command",
    ),
    (
        BAN_003, 0,
        "`[` behind `command`, and `[` in an `if` condition, are reported.",
        DOUBLE_BRACKETS,
        "bracket-behind-command-and-in-if",
    ),
    (
        BAN_003, 0,
        "`[` or `test` as an argument is not the command.",
        "bracket-as-an-argument",
        "bracket-behind-command-and-in-if",
    ),
    (
        BAN_004, 0,
        "`name() {` is accepted.",
        NAME_AND_PARENTHESES,
        "function-keyword",
    ),
    (
        BAN_004, 0,
        "The `function` keyword without parentheses is reported.",
        NAME_AND_PARENTHESES,
        "function-keyword",
    ),
    (
        BAN_004, 0,
        "The `function` keyword with parentheses is reported.",
        NAME_AND_PARENTHESES,
        "function-keyword-and-parentheses",
    ),
    (
        BAN_005, 0,
        "`source` with a double-quoted path (one that expands) is accepted.",
        SOURCE_DOUBLE_QUOTED_PATH,
        "dot-command",
    ),
    (
        BAN_005, 0,
        "The `.` command is reported.",
        SOURCE_DOUBLE_QUOTED_PATH,
        "dot-command",
    ),
    (
        BAN_005, 0,
        "A single-quoted path, which has no expansion (QUO-004), is accepted.",
        "source-single-quoted-path",
        "unquoted-path",
    ),
    (
        BAN_005, 0,
        "An unquoted path is reported.",
        SOURCE_DOUBLE_QUOTED_PATH,
        "unquoted-path",
    ),
    (
        BAN_006, 0,
        "`$(( ))` and `(( ))` are accepted.",
        ARITHMETIC_COMMANDS,
        "expr-command",
    ),
    (
        BAN_006, 0,
        "`expr` is reported.",
        ARITHMETIC_COMMANDS,
        "expr-command",
    ),
    (
        BAN_006, 0,
        "`let` is reported.",
        ARITHMETIC_COMMANDS,
        "let-command",
    ),
    (
        BAN_006, 0,
        "The old `$[ ]` arithmetic is reported.",
        ARITHMETIC_COMMANDS,
        "old-bracket-arithmetic",
    ),
    (
        "BAN-007", 0,
        "A loop over an array is accepted.",
        "loop-over-an-array",
        "loop-over-command-output",
    ),
    (
        "BAN-007", 0,
        "A loop over unquoted command output is reported.",
        "loop-over-an-array",
        "loop-over-command-output",
    ),
]
