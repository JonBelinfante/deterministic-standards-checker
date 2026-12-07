# python-kind: library
"""Clauses for LIB-003, the libraries that a library calls.

Version 6 clauses for LIB-003 (decision 023): a library declares the
libraries it calls.
"""

__all__ = ["CLAUSES"]

LIB_003 = "LIB-003"
DECLARED_AND_CALLED = "declared-and-called"
CALL_NOT_DECLARED = "call-not-declared"
LIB_005 = "LIB-005"
RUNTIME_FIRST = "runtime-first"
OBS_008 = "OBS-008"
CALL_AFTER_THE_TRAPS_AND_BEFORE_MA = "call-after-the-traps-and-before-main"

CLAUSES = [
    (
        LIB_003, 0,
        "A library that calls another library's function and lists its stem "
        "in `# Depends:` is accepted.",
        DECLARED_AND_CALLED,
        CALL_NOT_DECLARED,
    ),
    (
        LIB_003, 0,
        "A foreign stem that is called but not listed is reported at the "
        "call.",
        DECLARED_AND_CALLED,
        CALL_NOT_DECLARED,
    ),
    (
        LIB_003, 0,
        "A stem that is listed but never called is reported.",
        DECLARED_AND_CALLED,
        "declared-not-called",
    ),
    (
        LIB_003, 0,
        "Several stems in alphabetical order are accepted; stems out of "
        "order are reported.",
        "two-libraries-in-order",
        "wrong-order",
    ),
    (
        LIB_003, 0,
        "A stem listed twice is reported.",
        DECLARED_AND_CALLED,
        "listed-twice",
    ),
    (
        LIB_003, 0,
        "A stem that is not lower-case letters, digits and `_` is reported.",
        DECLARED_AND_CALLED,
        "not-a-stem",
    ),
    (
        LIB_003, 0,
        "The library's own stem is not a dependence, and is reported if "
        "listed.",
        "own-calls-are-not-dependences",
        "own-stem-listed",
    ),
    (
        LIB_003, 0,
        "An empty `# Depends:` line is reported.",
        DECLARED_AND_CALLED,
        "empty-line",
    ),
    (
        LIB_003, 0,
        "A library that calls no other library, and has no `# Depends:` "
        "line, is not affected.",
        "no-dependence",
        CALL_NOT_DECLARED,
    ),
    (
        LIB_003, 0,
        "An executable has no `# Depends:` line; it imports with `source`.",
        "executable-without-depends",
        "in-an-executable",
    ),
    (
        "LIB-004", 0,
        "The file `runtime.sh` holding the standard's text is accepted "
        "whatever its comments and blank lines; one line of code that "
        "differs is reported at that line.",
        "runtime",
        "runtime",
    ),
    (
        LIB_005, 0,
        "`source \"${SCRIPT_DIR}runtime.sh\"` as the first import is "
        "accepted.",
        RUNTIME_FIRST,
        "not-the-first-import",
    ),
    (
        LIB_005, 0,
        "A script that does not import `runtime.sh` is not affected.",
        "no-runtime-import",
        "current-directory-form",
    ),
    (
        LIB_005, 0,
        "The current-directory form, `source './runtime.sh'`, is reported.",
        RUNTIME_FIRST,
        "current-directory-form",
    ),
    (
        LIB_005, 0,
        "A folder in the path, `${SCRIPT_DIR}lib/runtime.sh`, is reported.",
        RUNTIME_FIRST,
        "folder-in-the-path",
    ),
    (
        LIB_005, 0,
        "An environment directory, `${LIB_DIR}/runtime.sh`, is reported.",
        RUNTIME_FIRST,
        "environment-directory-form",
    ),
    (
        LIB_005, 0,
        "`runtime.sh` imported after another library is reported at the "
        "first import.",
        RUNTIME_FIRST,
        "not-the-first-import",
    ),
    (
        LIB_005, 0,
        "`runtime.sh` imported twice is reported at the second.",
        RUNTIME_FIRST,
        "imported-twice",
    ),
    (
        LIB_005, 0,
        "The `.` command is reported: the word is `source`.",
        RUNTIME_FIRST,
        "dot-command",
    ),
    (
        LIB_005, 0,
        "A script that imports `runtime.sh` and defines one of its functions "
        "again (`log`, `die` and the rest) is reported at the definition.",
        RUNTIME_FIRST,
        "defines-a-runtime-function",
    ),
    (
        LIB_005, 0,
        "`RUN_LOG_DIR` and `INTEGER_PATTERN` declared again in a script that "
        "imports `runtime.sh` are reported: the library makes them read-only.",
        RUNTIME_FIRST,
        "declares-runtime-state",
    ),
    (
        OBS_008, 0,
        "A `trap_signals` call after the two traps and before `main \"$@\"` "
        "is accepted.",
        CALL_AFTER_THE_TRAPS_AND_BEFORE_MA,
        "no-call",
    ),
    (
        OBS_008, 0,
        "A script with no `trap_signals` call is reported, at `main \"$@\"`.",
        CALL_AFTER_THE_TRAPS_AND_BEFORE_MA,
        "no-call",
    ),
    (
        OBS_008, 0,
        "A call after `main \"$@\"` is reported.",
        CALL_AFTER_THE_TRAPS_AND_BEFORE_MA,
        "call-after-main",
    ),
    (
        OBS_008, 0,
        "A call before the traps is reported.",
        CALL_AFTER_THE_TRAPS_AND_BEFORE_MA,
        "call-before-the-traps",
    ),
    (
        OBS_008, 0,
        "A call with an argument is not the call, so the script is reported "
        "as having none.",
        CALL_AFTER_THE_TRAPS_AND_BEFORE_MA,
        "call-with-an-argument",
    ),
    (
        OBS_008, 0,
        "`on_signal` and `trap_signals` defined in the script are the "
        "canonical text, and a changed `on_signal` is reported.",
        "the-functions-are-canonical",
        "changed-on-signal",
    ),
    (
        OBS_008, 0,
        "A changed `trap_signals` is reported.",
        "the-functions-are-canonical",
        "changed-trap-signals",
    ),
]
