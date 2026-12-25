# python-kind: library
"""The clauses of CMT-001, one for each statement.

A comment is commented-out code when its text, after the comment marker,
parses as one or more Java statements or declarations and ends in `;`, `{`
or `}`. A run of adjacent comment lines gives one finding, at the `//` or
`/*` that starts the first line of the run (the standard's position row and
its count table for CMT-001). A blank line, or a
line of code, ends a run. A comment of any marker (`//`, `//` with no space,
`/* ... */` on one line or on several) is judged. The rule is for every kind:
a file of kind application, library or test is judged, and so is a file with
no valid kind line. A file that does not parse is judged by STRUCT-001 only.
Every sample keeps a blank line after the kind line, so that no run starts
there.

The pass samples avoid prose that parses as Java: a comment such as
`// count items;` is a declaration, and `// note: run();` is a labelled
statement, so each is a finding by the text.

Open points, not sampled: whether a run is judged as one joined text or each
comment on its own (`run_of_block` gives one finding at its first line
either way); a fragment that ends in `{` or `}` and does not
parse alone (`// if (x) {`, `// }`); a run of prose and code together; a
comment after code on the same line; a Javadoc comment, a `///` comment and
the leading `*` of the lines of a block comment; an `import` or `package`
line.
"""

__all__ = ["CLAUSES"]

CMT_001 = "CMT-001"
PROSE = "prose_comments"
STATEMENT = "statement_comment"

CLAUSES = [
    (
        CMT_001,
        0,
        (
            "A `//` comment that is an assignment statement fails, at "
            "the `//`."
        ),
        PROSE,
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        "A `//` comment that is a method call statement fails.",
        PROSE,
        "call_comment",
    ),
    (
        CMT_001,
        0,
        "A `//` comment that is a local variable declaration fails.",
        PROSE,
        "local_declaration_comment",
    ),
    (
        CMT_001,
        0,
        "A `//` comment that is a field declaration fails.",
        PROSE,
        "field_declaration_comment",
    ),
    (
        CMT_001,
        0,
        (
            "A `//` comment that is a method declaration, ending in `}`, "
            "fails."
        ),
        PROSE,
        "method_declaration_comment",
    ),
    (
        CMT_001,
        0,
        (
            "A comment of several statements on one line is one "
            "finding."
        ),
        PROSE,
        "several_statements",
    ),
    (
        CMT_001,
        0,
        (
            "Once per run: adjacent comment lines of code give one "
            "finding, at the first line."
        ),
        PROSE,
        "run_of_lines",
    ),
    (
        CMT_001,
        0,
        (
            "An `if` block commented out over several lines is one "
            "finding, at the first line."
        ),
        PROSE,
        "run_of_block",
    ),
    (
        CMT_001,
        0,
        (
            "A line of code between two comments ends a run: each run "
            "is a finding."
        ),
        PROSE,
        "separate_runs",
    ),
    (
        CMT_001,
        0,
        (
            "A blank line between two comments ends a run: each run is "
            "a finding."
        ),
        PROSE,
        "blank_line_ends_run",
    ),
    (
        CMT_001,
        0,
        "A `/* ... */` comment on one line that is code fails, at the `/*`.",
        PROSE,
        "block_comment_statement",
    ),
    (
        CMT_001,
        0,
        (
            "A `/* ... */` comment of several lines that is code is one "
            "finding, at the `/*`."
        ),
        PROSE,
        "block_comment_lines",
    ),
    (
        CMT_001,
        0,
        "A comment with no space after the marker is judged like any other.",
        PROSE,
        "no_space_after_marker",
    ),
    (
        CMT_001,
        0,
        "A comment of prose is not code, nor is a banner or an empty `//`.",
        PROSE,
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        "A comment of prose that ends in `;` but does not parse is not code.",
        "prose_with_semicolon",
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        (
            "A Javadoc comment that has code inside its prose is not "
            "commented-out code."
        ),
        "javadoc_with_code_text",
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        (
            "Code that does not end in `;`, `{` or `}` is not "
            "commented-out code."
        ),
        "unfinished_code",
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        "A comment marker and code inside a string literal are not a comment.",
        "string_with_comment_marker",
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        "A file of kind application is judged.",
        PROSE,
        "application_kind",
    ),
    (
        CMT_001,
        0,
        "A file of kind test is judged.",
        PROSE,
        "test_kind_judged",
    ),
    (
        CMT_001,
        0,
        "A file with no valid kind line is judged: the rule is for all kinds.",
        PROSE,
        "no_kind_line",
    ),
    (
        CMT_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        STATEMENT,
    ),
]
