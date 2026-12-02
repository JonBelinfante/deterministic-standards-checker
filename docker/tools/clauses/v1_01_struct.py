# python-kind: library
"""Clauses for the STRUCT rules.

STRUCT clauses (standard section 2): (rule, 0, what the clause says,
pass case, fail case).
"""

__all__ = ["CLAUSES"]

STRUCT_001 = "STRUCT-001"
STRUCT_002 = "STRUCT-002"
STRUCT_003 = "STRUCT-003"
STRUCT_004 = "STRUCT-004"
STRUCT_005 = "STRUCT-005"
STRUCT_007 = "STRUCT-007"

CLAUSES = [
    (
        STRUCT_001, 0,
        "Every line is a known instruction",
        "known-instructions",
        "unknown-instruction",
    ),
    (
        STRUCT_001, 0,
        "A continuation has a line to continue onto",
        "continuation-complete",
        "continuation-at-end",
    ),
    (
        STRUCT_001, 0,
        "The escape directive is a backslash or a backtick",
        "escape-directive-backslash",
        "escape-directive-invalid",
    ),
    (
        STRUCT_001, 0,
        "Command substitution nests at most 64 levels",
        "nested-at-the-limit",
        "nested-over-the-limit",
    ),
    (
        STRUCT_001, 0,
        "A here-document is closed by its delimiter",
        "here-document-closed",
        "here-document-unclosed",
    ),
    (
        STRUCT_001, 0,
        "An instruction has its argument",
        "run-with-argument",
        "run-without-argument",
    ),
    (
        STRUCT_002, 0,
        "No byte-order mark",
        "utf-8-no-bom",
        "byte-order-mark",
    ),
    (
        STRUCT_002, 0,
        "The text is valid UTF-8",
        "utf-8-text",
        "invalid-utf-8",
    ),
    (
        STRUCT_002, 0,
        "LF line endings",
        "lf-endings",
        "crlf-endings",
    ),
    (
        STRUCT_002, 0,
        "The file ends with a newline",
        "final-newline",
        "no-final-newline",
    ),
    (
        STRUCT_003, 0,
        "The first instruction is FROM",
        "from-first",
        "run-first",
    ),
    (
        STRUCT_003, 0,
        "ARG may come before FROM",
        "arg-first",
        "env-first",
    ),
    (
        STRUCT_003, 0,
        "Only directives, comments and blank lines may come before it",
        "comments-before",
        "copy-after-comments",
    ),
    (
        STRUCT_004, 0,
        "Keywords are upper case",
        "upper-case",
        "lower-case",
    ),
    (
        STRUCT_004, 0,
        "A keyword in mixed case is not upper case",
        "mixed-case-absent",
        "mixed-case",
    ),
    (
        STRUCT_004, 0,
        "The instruction after ONBUILD is judged too",
        "onbuild-trigger-upper-case",
        "onbuild-trigger-lower-case",
    ),
    (
        STRUCT_005, 0,
        "RUN --mount needs the syntax directive",
        "mount-with-directive",
        "mount-without-directive",
    ),
    (
        STRUCT_005, 0,
        "A RUN here-document needs the syntax directive",
        "run-heredoc-with-directive",
        "run-heredoc-without-directive",
    ),
    (
        STRUCT_005, 0,
        "A COPY here-document needs the syntax directive",
        "copy-heredoc-with-directive",
        "copy-heredoc-without-directive",
    ),
    (
        STRUCT_005, 0,
        "COPY --link needs the syntax directive",
        "copy-link-with-directive",
        "copy-link-without-directive",
    ),
    (
        STRUCT_005, 0,
        "ADD --checksum needs the syntax directive",
        "add-checksum-with-directive",
        "add-checksum-without-directive",
    ),
    (
        STRUCT_005, 0,
        "The directive names docker/dockerfile:1",
        "directive-exact-value",
        "directive-other-version",
    ),
    (
        STRUCT_005, 0,
        "The directive is line 1",
        "directive-first-line",
        "directive-after-comment",
    ),
    (
        "STRUCT-006", 0,
        "No ONBUILD instruction",
        "no-onbuild",
        "onbuild-run",
    ),
    (
        "STRUCT-006", 0,
        "ONBUILD is not allowed for any instruction",
        "onbuild-only-in-comment",
        "onbuild-copy",
    ),
    (
        STRUCT_007, 0,
        "A Linux base image",
        "linux-base",
        "windows-servercore",
    ),
    (
        STRUCT_007, 0,
        "The escape directive is not a backtick",
        "backslash-escape",
        "backtick-escape",
    ),
    (
        STRUCT_007, 0,
        "A Windows image named through an ARG default is found",
        "dotnet-linux-via-arg",
        "windows-via-arg",
    ),
    (
        STRUCT_007, 0,
        "A Windows image in a later stage is found",
        "linux-two-stages",
        "windows-second-stage",
    ),
]
