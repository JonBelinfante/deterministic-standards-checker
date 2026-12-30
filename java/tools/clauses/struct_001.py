# python-kind: library
"""The clauses of STRUCT-001, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_001 = "STRUCT-001"
PARSES = "parses"
MISSING_SEMICOLON = "missing_semicolon"

CLAUSES = [
    (
        STRUCT_001,
        0,
        "A file that has a syntax error fails, at line 1 column 1.",
        PARSES,
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        "A brace that is never closed is a syntax error.",
        PARSES,
        "unclosed_brace",
    ),
    (
        STRUCT_001,
        0,
        "A closing brace with no opening brace is a syntax error.",
        PARSES,
        "stray_closing_brace",
    ),
    (
        STRUCT_001,
        0,
        "A string literal that is never closed is a syntax error.",
        PARSES,
        "unterminated_string",
    ),
    (
        STRUCT_001,
        0,
        "A block comment that is never closed is a syntax error.",
        PARSES,
        "unterminated_block_comment",
    ),
    (
        STRUCT_001,
        0,
        "A text block that is never closed is a syntax error.",
        PARSES,
        "unclosed_text_block",
    ),
    (
        STRUCT_001,
        0,
        "A reserved word used as a name is a syntax error.",
        "keywords_as_names",
        "keyword_as_name",
    ),
    (
        STRUCT_001,
        0,
        "A statement directly in a class body is a syntax error.",
        PARSES,
        "statement_in_class_body",
    ),
    (
        STRUCT_001,
        0,
        (
            "The finding is at line 1 column 1, wherever the error is "
            "in the file."
        ),
        PARSES,
        "error_on_a_late_line",
    ),
    (
        STRUCT_001,
        0,
        "Once per file: two syntax errors give one finding.",
        PARSES,
        "two_syntax_errors",
    ),
    (
        STRUCT_001,
        0,
        (
            "A module declaration is not an ordinary compilation unit "
            "(Known gaps, decision C11)."
        ),
        "package_info",
        "module_declaration",
    ),
    (
        STRUCT_001,
        0,
        "A file with only a package declaration is an ordinary unit.",
        "package_info",
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        (
            "Java 21 syntax parses: sealed types, records, patterns, "
            "text blocks."
        ),
        "java21_forms",
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        (
            "Words such as `record` and `sealed` are valid names, "
            "not syntax errors."
        ),
        "keywords_as_names",
        "keyword_as_name",
    ),
    (
        STRUCT_001,
        0,
        "The file is parsed, never compiled: a type error is not here.",
        "compile_error_only",
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        "Text that looks like an error in a comment or string is not one.",
        "error_text_in_comment_and_string",
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        "`import module` is newer syntax: STRUCT-002 judges it, not this.",
        "newer_import_module",
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        "An unnamed variable `_` is newer syntax: STRUCT-002 judges it.",
        "newer_unnamed_variable",
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        "A string template is newer syntax: STRUCT-002 judges it.",
        "newer_string_template",
        MISSING_SEMICOLON,
    ),
    (
        STRUCT_001,
        0,
        (
            "A file with no class declaration is newer syntax: "
            "STRUCT-002 judges it."
        ),
        "newer_compact_source",
        MISSING_SEMICOLON,
    ),
]
