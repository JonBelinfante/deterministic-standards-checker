# python-kind: library
"""Clauses of v2_05_options_naming_structure_platform_tiers, part 4."""

__all__ = ["CLAUSES"]

STX_005 = "STX-005"
CALLEE_FIRST_MAIN_LAST = "callee-first-main-last"
CALLER_FIRST = "caller-first"
DOC_001 = "DOC-001"
COMMENTED = "commented"
NO_COMMENT = "no-comment"
PLT_001 = "PLT-001"
PORTABLE_FORMS = "portable-forms"
SED_IN_PLACE = "sed-in-place"
PLT_003 = "PLT-003"
PLAIN_NAMES_AND_DEV = "plain-names-and-dev"
ABSOLUTE_COMMAND = "absolute-command"
TIR_001 = "TIR-001"
LONG_WITHOUT_IT = "long-without-it"
TIR_002 = "TIR-002"
MKTEMP_WITH_TEMPLATE = "mktemp-with-template"

CLAUSES = [
    # STX-005: functions are defined before the functions that call
    # them; `main` is last.
    (
        STX_005, 0,
        "Callees first and `main` last is accepted.",
        CALLEE_FIRST_MAIN_LAST,
        CALLER_FIRST,
    ),
    (
        STX_005, 0,
        "A function defined after one that calls it is reported.",
        CALLEE_FIRST_MAIN_LAST,
        CALLER_FIRST,
    ),
    (
        STX_005, 0,
        "A `main` that is not the last function is reported.",
        CALLEE_FIRST_MAIN_LAST,
        "main-not-last",
    ),
    (
        STX_005, 0,
        "A function that calls itself is fine.",
        "a-function-calling-itself-is-fine",
        CALLER_FIRST,
    ),
    (
        STX_005, 0,
        "A script with one function has nothing to order.",
        "one-function-only",
        CALLER_FIRST,
    ),
    # DOC-001: every function has a comment directly above it.
    (
        DOC_001, 0,
        "A function with a comment line directly above it is accepted.",
        COMMENTED,
        NO_COMMENT,
    ),
    (
        DOC_001, 0,
        "A function with no comment is reported.",
        COMMENTED,
        NO_COMMENT,
    ),
    (
        DOC_001, 0,
        "A blank line between the comment and the function is reported.",
        COMMENTED,
        "blank-line-between",
    ),
    (
        DOC_001, 0,
        "A comment at the end of a code line is not above the function.",
        COMMENTED,
        "trailing-comment-is-not-above",
    ),
    (
        DOC_001, 0,
        "A function defined with the `function` keyword is checked too.",
        COMMENTED,
        "keyword-style-function",
    ),
    (
        DOC_001, 0,
        "Several comment lines above are accepted.",
        "several-comment-lines",
        NO_COMMENT,
    ),
    (
        DOC_001, 0,
        "A function nested in another is checked on its own.",
        "comment-on-the-first-line-of-a-nested-function",
        NO_COMMENT,
    ),
    (
        DOC_001, 0,
        "A script with no functions has nothing to check.",
        "no-function",
        NO_COMMENT,
    ),
    # PLT-001: nothing in the portability table.
    (
        PLT_001, 0,
        "Portable forms are accepted.",
        PORTABLE_FORMS,
        SED_IN_PLACE,
    ),
    (
        PLT_001, 0,
        "`sed -i` is reported.",
        PORTABLE_FORMS,
        SED_IN_PLACE,
    ),
    (
        PLT_001, 0,
        "GNU-only flags (`date -d`, `grep -P`) are reported.",
        PORTABLE_FORMS,
        "gnu-flags",
    ),
    (
        PLT_001, 0,
        "`readlink -f` and `sort -V`, which work on every supported "
        "platform, are accepted.",
        "readlink-f-and-sort-v",
        "gnu-flags",
    ),
    (
        PLT_001, 0,
        "A bundle with `d` in it, as in `date -ud`, is reported.",
        PORTABLE_FORMS,
        "date-in-a-bundle",
    ),
    (
        PLT_001, 0,
        "Long options such as `--in-place` are reported.",
        PORTABLE_FORMS,
        "long-options",
    ),
    (
        PLT_001, 0,
        "`find -printf` and any `stat` are reported.",
        PORTABLE_FORMS,
        "find-printf-and-stat",
    ),
    (
        PLT_001, 0,
        "`base64 -w` and `-D` are reported.",
        PORTABLE_FORMS,
        "base64-wrap",
    ),
    (
        PLT_001, 0,
        "`timeout`, `tac`, `shuf`, `nproc` and `numfmt`, which macOS lacks, "
        "are reported.",
        PORTABLE_FORMS,
        "absent-on-macos",
    ),
    (
        PLT_001, 0,
        "A sed script is not an option.",
        "sed-script-is-not-an-option",
        SED_IN_PLACE,
    ),
    (
        PLT_001, 0,
        "`xargs` is PIP-004's, not this rule's.",
        "xargs-is-left-to-pip-004",
        SED_IN_PLACE,
    ),
    (
        PLT_001, 0,
        "The names written as text are not commands.",
        "names-as-text",
        SED_IN_PLACE,
    ),
    (
        PLT_001, 0,
        "`date -v` and `find -regextype` are reported.",
        PORTABLE_FORMS,
        "date-v-and-regextype",
    ),
    (
        PLT_001, 0,
        "`tac`, `shuf` and `numfmt` are reported.",
        PORTABLE_FORMS,
        "tac-shuf-numfmt",
    ),
    # PLT-003: no absolute path to a command; no /proc, /sys or
    # /etc/os-release.
    (
        PLT_003, 0,
        "Plain command names and the `/dev` paths are accepted.",
        PLAIN_NAMES_AND_DEV,
        ABSOLUTE_COMMAND,
    ),
    (
        PLT_003, 0,
        "An absolute path to a command is reported.",
        PLAIN_NAMES_AND_DEV,
        ABSOLUTE_COMMAND,
    ),
    (
        PLT_003, 0,
        "An absolute path behind a wrapper is reported.",
        PLAIN_NAMES_AND_DEV,
        "absolute-path-behind-a-wrapper",
    ),
    (
        PLT_003, 0,
        "A path under `/proc` or `/sys`, or `/etc/os-release`, is reported.",
        PLAIN_NAMES_AND_DEV,
        "proc-and-os-release",
    ),
    (
        PLT_003, 0,
        "The same as a redirect target is reported.",
        PLAIN_NAMES_AND_DEV,
        "sys-and-redirect",
    ),
    (
        PLT_003, 0,
        "An absolute path as an argument, not as a command, is accepted.",
        "a-path-that-is-an-argument-is-fine",
        ABSOLUTE_COMMAND,
    ),
    (
        PLT_003, 0,
        "`/processing` is not `/proc/`.",
        "proc-prefix-only-at-the-start",
        "proc-and-os-release",
    ),
    # TIR-001: the tier given by size.
    (
        TIR_001, 0,
        "A short script is small and needs only the small template.",
        "short-script",
        LONG_WITHOUT_IT,
    ),
    (
        TIR_001, 0,
        "A script of more than 20 lines of own code without the medium "
        "template is reported.",
        "long-with-the-medium-template",
        LONG_WITHOUT_IT,
    ),
    (
        TIR_001, 0,
        "A script of more than 20 lines with the medium template is accepted.",
        "long-with-the-medium-template",
        LONG_WITHOUT_IT,
    ),
    (
        TIR_001, 0,
        "Exactly 20 lines of own code is still small.",
        "exactly-20-lines",
        LONG_WITHOUT_IT,
    ),
    (
        TIR_001, 0,
        "Blank lines and comments are not counted as own code.",
        "blank-lines-and-comments-are-not-counted",
        LONG_WITHOUT_IT,
    ),
    (
        TIR_001, 0,
        "The `set`, `shopt` and `export` template lines are not counted as "
        "own code.",
        "template-lines-are-not-counted",
        LONG_WITHOUT_IT,
    ),
    (
        TIR_001, 0,
        "A script of more than 99 lines of own code without "
        "`require_commands` is reported.",
        "large-with-require-commands",
        "large-without-require-commands",
    ),
    (
        TIR_001, 0,
        "A library has no tier.",
        "library-has-no-tier",
        LONG_WITHOUT_IT,
    ),
    # TIR-002: the tier given by what the script does.
    (
        TIR_002, 0,
        "A `mktemp` in a script without the medium template is reported at "
        "the `mktemp`.",
        MKTEMP_WITH_TEMPLATE,
        "mktemp-in-a-small-script",
    ),
    (
        TIR_002, 0,
        "A `trap` in a script without the medium template is reported.",
        MKTEMP_WITH_TEMPLATE,
        "trap-in-a-small-script",
    ),
    (
        TIR_002, 0,
        "An option that takes a value in such a script is reported.",
        MKTEMP_WITH_TEMPLATE,
        "option-with-a-value",
    ),
    (
        TIR_002, 0,
        "An option that takes a value through `shift 2` is reported.",
        MKTEMP_WITH_TEMPLATE,
        "option-with-shift-2",
    ),
    (
        TIR_002, 0,
        "Only the first trigger is reported.",
        MKTEMP_WITH_TEMPLATE,
        "first-trigger-reported",
    ),
    (
        TIR_002, 0,
        "A script with none of these triggers has nothing to check.",
        "no-trigger",
        "mktemp-in-a-small-script",
    ),
    (
        TIR_002, 0,
        "An import of `runtime.sh` makes a script at least medium, and its "
        "functions count as defined (decision 023).",
        "runtime-import-supplies-the-medium-functions",
        "runtime-import-without-usage",
    ),
    (
        TIR_002, 0,
        "A script that declares `# Interactive: yes` is at least medium, "
        "and is reported at the line when it lacks the medium template "
        "(decision 030).",
        "interactive-with-the-runtime",
        "interactive-in-a-small-script",
    ),
]
