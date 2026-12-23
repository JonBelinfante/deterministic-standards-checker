# python-kind: library
"""The clauses of STRUCT-002, one for each statement.

Two named forms have no clause yet, because their reading is open: a
primitive type in a pattern, `instanceof` or `switch`, and a file with
no class declaration.
"""

__all__ = ["CLAUSES"]

STRUCT_002 = "STRUCT-002"
JAVA21_ONLY = "java21_only"
UNDERSCORE_IN_NAMES = "underscore_in_names"
SUPER_IS_FIRST = "super_is_first"
STATEMENT_BEFORE_SUPER = "statement_before_super"

CLAUSES = [
    (
        STRUCT_002,
        0,
        "`_` as an unnamed local variable fails, at the `_`.",
        JAVA21_ONLY,
        "unnamed_local_variable",
    ),
    (
        STRUCT_002,
        0,
        "`_` as an unnamed catch parameter fails, at the `_`.",
        JAVA21_ONLY,
        "unnamed_catch_parameter",
    ),
    (
        STRUCT_002,
        0,
        "`_` as an unnamed lambda parameter fails, at the `_`.",
        JAVA21_ONLY,
        "unnamed_lambda_parameter",
    ),
    (
        STRUCT_002,
        0,
        "`_` as an unnamed pattern fails, at the `_`.",
        JAVA21_ONLY,
        "unnamed_pattern",
    ),
    (
        STRUCT_002,
        0,
        "`_` as the name of a pattern variable fails, at the `_`.",
        JAVA21_ONLY,
        "unnamed_pattern_variable",
    ),
    (
        STRUCT_002,
        0,
        "Once per fault: two unnamed patterns give two findings.",
        JAVA21_ONLY,
        "two_unnamed_patterns",
    ),
    (
        STRUCT_002,
        0,
        (
            "A name with an underscore among other characters is a "
            "name: `_count`, `count_`, `__`."
        ),
        UNDERSCORE_IN_NAMES,
        "unnamed_local_variable",
    ),
    (
        STRUCT_002,
        0,
        "A string template fails, at the first token of the expression.",
        "template_look_alikes",
        "string_template",
    ),
    (
        STRUCT_002,
        0,
        "`import module` fails, at the `import` keyword.",
        "import_look_alikes",
        "import_module",
    ),
    (
        STRUCT_002,
        0,
        (
            "A statement before `super(...)` fails, at the first "
            "token of the statement."
        ),
        SUPER_IS_FIRST,
        STATEMENT_BEFORE_SUPER,
    ),
    (
        STRUCT_002,
        0,
        (
            "A statement before `this(...)` fails, at the first "
            "token of the statement."
        ),
        SUPER_IS_FIRST,
        "statement_before_this",
    ),
    (
        STRUCT_002,
        0,
        "A comment before `super(...)` is not a statement.",
        "comment_before_super",
        STATEMENT_BEFORE_SUPER,
    ),
    (
        STRUCT_002,
        0,
        "A statement after `super(...)` is Java 21 syntax.",
        "statement_after_super",
        STATEMENT_BEFORE_SUPER,
    ),
    (
        STRUCT_002,
        0,
        "A call of `super.method()` is not `super(...)`.",
        "super_method_after_statement",
        STATEMENT_BEFORE_SUPER,
    ),
    (
        STRUCT_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        "unnamed_local_variable",
    ),
]
