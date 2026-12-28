# python-kind: library
"""The clauses of CMT-001, one for each statement.

A comment is commented-out code when its text, after the comment marker,
parses as one or more Java statements or declarations and ends in `;`, `{`
or `}`. A run of adjacent comment lines gives one finding, at the `//` or
`/*` that starts the first line of the run (the standard's position row and
its count table for CMT-001). A blank line, or a line of code, ends a run. A
comment of any marker (`//`, `//` with no space, `/* ... */` on one line or
on several) is judged. The rule is for every kind: a file of kind
application, library or test is judged, and so is a file with no valid kind
line. A file that does not parse is judged by STRUCT-001 only. Every sample
keeps a blank line after the kind line, so that no run starts there.

The pass samples avoid prose that parses as Java: a comment such as
`// count items;` is a declaration, and `// note: run();` is a labelled
statement, so each is a finding by the text.

Jon's readings (Q190): (1) the lines of a run are joined and parsed as one
text; (2) only a complete parse counts as code, so a fragment such as
`// if (x) {`, `// } else {` or a lone `// }` is not judged; (3) a run of
prose lines and code lines is judged as one text, and passes; (4) a comment
after code on the same line is not judged; (5) a Javadoc comment and a `///`
comment are not judged, and a leading `*` with its white space on each line
of a block comment is stripped, so a block of code in the star layout is a
finding; (6) an `import` or `package` line counts as a declaration.

Jon's decision (Q194), no reading changes: samples that pin the edges of
Q190: a block comment with code on its last line before the `*/`, code right
after the `/*`, code with the `;` right before the `*/`; a line-comment run
that is followed by a `/* ... */`, a `/** ... */` or a `///` comment, which
is not pulled into the run; and a `//` comment whose first character is part
of the code, so that code stays code only if that character is kept.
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
            "The lines of a run are joined and parsed as one text: an "
            "`if` block commented out over several lines is one finding, "
            "at the first line."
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
        (
            "A statement written over two comment lines, each of which "
            "does not parse alone, is one finding, at the first line."
        ),
        PROSE,
        "statement_over_two_lines",
    ),
    (
        CMT_001,
        0,
        (
            "A fragment that opens or closes a block (`// if (x) {`, "
            "`// } else {`, `// }`) does not parse alone and is not "
            "judged."
        ),
        "fragments_not_judged",
        "run_of_block",
    ),
    (
        CMT_001,
        0,
        (
            "A run of prose lines and code lines is judged as one text, "
            "which does not parse: not judged."
        ),
        "mixed_prose_and_code",
        "run_of_lines",
    ),
    (
        CMT_001,
        0,
        (
            "A comment after code on the same line is not judged, "
            "whatever it holds."
        ),
        "trailing_comment_not_judged",
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        "A Javadoc comment is not judged, whatever it holds.",
        "javadoc_not_judged",
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        "A `///` comment is not judged, whatever it holds.",
        "triple_slash_not_judged",
        STATEMENT,
    ),
    (
        CMT_001,
        0,
        (
            "A leading `*` and white space on each line of a block "
            "comment are stripped: a block of code in the star layout "
            "fails, at the `/*`."
        ),
        PROSE,
        "star_layout_block",
    ),
    (
        CMT_001,
        0,
        (
            "A commented-out `import` line is a declaration and fails, "
            "at the `//`."
        ),
        PROSE,
        "import_comment",
    ),
    (
        CMT_001,
        0,
        (
            "A commented-out `package` line is a declaration and fails, "
            "at the `//`."
        ),
        PROSE,
        "package_comment",
    ),
    (
        CMT_001,
        0,
        (
            "A block comment that starts alone on its line and has code "
            "on its last line, before the `*/`, fails, at the `/*`."
        ),
        PROSE,
        "block_code_on_last_line",
    ),
    (
        CMT_001,
        0,
        "A block comment with code right after the `/*` fails.",
        PROSE,
        "block_code_right_after_marker",
    ),
    (
        CMT_001,
        0,
        "A block comment with the `;` right before the `*/` fails.",
        PROSE,
        "block_code_right_before_end",
    ),
    (
        CMT_001,
        0,
        (
            "A `/* ... */` comment on the line after a `//` comment of "
            "code is not part of the run: the run alone is a finding."
        ),
        PROSE,
        "line_then_block_comment",
    ),
    (
        CMT_001,
        0,
        (
            "A Javadoc comment on the line after a `//` comment of code "
            "is not part of the run: the run alone is a finding."
        ),
        PROSE,
        "line_then_javadoc",
    ),
    (
        CMT_001,
        0,
        (
            "A `///` comment on the line after a `//` comment of code "
            "is not part of the run: the run alone is a finding."
        ),
        PROSE,
        "line_then_triple_slash",
    ),
    (
        CMT_001,
        0,
        (
            "The first character after `//` is part of the text: "
            "`//x = 1;` is code, though `= 1;` is not."
        ),
        PROSE,
        "marker_first_character_is_code",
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
    (
        CMT_001,
        0,
        (
            "A leading `*` is removed on the last line too, when that "
            "line holds the code and the `*/`: `/* note` and then "
            "`* count = 1; */` read `note count = 1;`, a declaration, "
            "and fail, at the `/*`."
        ),
        PROSE,
        "star_code_on_last_line",
    ),
]
