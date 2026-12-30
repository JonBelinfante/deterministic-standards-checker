# python-kind: library
"""The clauses of STRUCT-003, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_003 = "STRUCT-003"
LIBRARY_ON_LINE_1 = "library_on_line_1"
NO_DECLARATION = "no_declaration"

CLAUSES = [
    (
        STRUCT_003,
        0,
        "An application declares itself on line 1.",
        "application_on_line_1",
        NO_DECLARATION,
    ),
    (
        STRUCT_003,
        0,
        "A library declares itself on line 1.",
        LIBRARY_ON_LINE_1,
        NO_DECLARATION,
    ),
    (
        STRUCT_003,
        0,
        "A test declares itself on line 1.",
        "test_on_line_1",
        NO_DECLARATION,
    ),
    (
        STRUCT_003,
        0,
        "A file with no declaration fails, at line 1 column 1.",
        LIBRARY_ON_LINE_1,
        NO_DECLARATION,
    ),
    (
        STRUCT_003,
        0,
        "The checker never infers the kind: a `main` method is no kind.",
        "application_on_line_1",
        "no_declaration_with_main",
    ),
    (
        STRUCT_003,
        0,
        "The checker never infers the kind: a name ending in `Test` is none.",
        "test_on_line_1",
        "no_declaration_test_name",
    ),
    (
        STRUCT_003,
        0,
        "A licence comment goes below the declaration, not above it.",
        "licence_below_the_kind_line",
        "licence_before_the_kind_line",
    ),
    (
        STRUCT_003,
        0,
        "The package line goes below the declaration, not above it.",
        LIBRARY_ON_LINE_1,
        "package_before_the_kind_line",
    ),
    (
        STRUCT_003,
        0,
        "A blank line before the declaration is too late: it is line 1.",
        LIBRARY_ON_LINE_1,
        "blank_line_first",
    ),
    (
        STRUCT_003,
        0,
        "Only line 1 is read: a declaration on line 2 does not count.",
        LIBRARY_ON_LINE_1,
        "kind_on_line_2_only",
    ),
    (
        STRUCT_003,
        0,
        "The kind is application, library or test: `script` fails.",
        LIBRARY_ON_LINE_1,
        "unknown_kind",
    ),
    (
        STRUCT_003,
        0,
        "A declaration with no kind fails.",
        LIBRARY_ON_LINE_1,
        "missing_kind",
    ),
    (
        STRUCT_003,
        0,
        "The kind is in lower case.",
        LIBRARY_ON_LINE_1,
        "upper_case_kind",
    ),
    (
        STRUCT_003,
        0,
        "There is a space after the slashes.",
        LIBRARY_ON_LINE_1,
        "no_space_after_the_slashes",
    ),
    (
        STRUCT_003,
        0,
        "There is a space after the colon.",
        LIBRARY_ON_LINE_1,
        "no_space_after_the_colon",
    ),
    (
        STRUCT_003,
        0,
        "Nothing comes before the slashes: a leading space fails.",
        LIBRARY_ON_LINE_1,
        "leading_space",
    ),
    (
        STRUCT_003,
        0,
        "Nothing follows the kind: a full stop fails.",
        LIBRARY_ON_LINE_1,
        "full_stop_after_the_kind",
    ),
    (
        STRUCT_003,
        0,
        "Nothing follows the kind: a trailing space fails.",
        LIBRARY_ON_LINE_1,
        "trailing_space",
    ),
    (
        STRUCT_003,
        0,
        "Nothing follows the kind: a trailing tab fails.",
        LIBRARY_ON_LINE_1,
        "trailing_tab",
    ),
    (
        STRUCT_003,
        0,
        "The kind line ends at a CR LF: the CR is not part of the line.",
        "crlf_after_the_kind",
        NO_DECLARATION,
    ),
    (
        STRUCT_003,
        0,
        "The kind line ends at a lone CR: the CR is not part of the line.",
        "cr_after_the_kind",
        NO_DECLARATION,
    ),
    (
        STRUCT_003,
        0,
        "A byte order mark before the kind line is absent for this rule.",
        "bom_before_the_kind_line",
        NO_DECLARATION,
    ),
    (
        STRUCT_003,
        0,
        "Nothing follows the kind: a second kind fails.",
        LIBRARY_ON_LINE_1,
        "extra_text_after_the_kind",
    ),
    (
        STRUCT_003,
        0,
        "The declaration is a `//` comment, not a `/* */` comment.",
        LIBRARY_ON_LINE_1,
        "block_comment_kind",
    ),
    (
        STRUCT_003,
        0,
        "Only line 1 is judged: a second bad line adds no finding.",
        LIBRARY_ON_LINE_1,
        "two_bad_kind_lines",
    ),
    (
        STRUCT_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed_no_declaration",
        NO_DECLARATION,
    ),
]
