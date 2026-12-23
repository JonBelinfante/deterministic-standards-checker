# python-kind: library
"""The clauses of STRUCT-002, one for each statement."""

__all__ = ["CLAUSES"]

STRUCT_002 = "STRUCT-002"
JAVA21_ONLY = "java21_only"
UNDERSCORE_IN_NAMES = "underscore_in_names"
SUPER_IS_FIRST = "super_is_first"
STATEMENT_BEFORE_SUPER = "statement_before_super"
COMPONENT_IN_INSTANCEOF = "primitive_component_in_instanceof"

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
    (
        STRUCT_002,
        0,
        (
            "A primitive type pattern in `instanceof` fails, at the "
            "primitive type."
        ),
        COMPONENT_IN_INSTANCEOF,
        "primitive_instanceof_pattern",
    ),
    (
        STRUCT_002,
        0,
        "A primitive type test in `instanceof` fails, at the type.",
        COMPONENT_IN_INSTANCEOF,
        "primitive_instanceof_type",
    ),
    (
        STRUCT_002,
        0,
        (
            "A primitive type pattern in a `case` label fails, at the "
            "primitive type."
        ),
        "primitive_component_in_switch",
        "primitive_case_pattern",
    ),
    (
        STRUCT_002,
        0,
        "Once per fault: two primitive `case` patterns give two findings.",
        "primitive_component_in_switch",
        "two_primitive_case_patterns",
    ),
    (
        STRUCT_002,
        0,
        (
            "A primitive component of a record pattern is Java 21 "
            "syntax, in `instanceof`."
        ),
        COMPONENT_IN_INSTANCEOF,
        "primitive_instanceof_pattern",
    ),
    (
        STRUCT_002,
        0,
        (
            "A primitive component of a record pattern is Java 21 "
            "syntax, in a `case` label."
        ),
        "primitive_component_in_switch",
        "primitive_case_pattern",
    ),
    (
        STRUCT_002,
        0,
        "A switch on a primitive selector with ordinary labels is not judged.",
        "primitive_selector_switch",
        "primitive_case_pattern",
    ),
    (
        STRUCT_002,
        0,
        "An array of a primitive type is a reference type: not judged.",
        "primitive_array_type",
        "primitive_instanceof_type",
    ),
    (
        STRUCT_002,
        0,
        (
            "A top-level method outside any type fails, at the name "
            "of the method."
        ),
        "interface_only",
        "compact_source_method",
    ),
    (
        STRUCT_002,
        0,
        (
            "A top-level field outside any type fails, at the name "
            "of the field."
        ),
        "interface_only",
        "compact_source_field",
    ),
    (
        STRUCT_002,
        0,
        (
            "Once per file: only the first top-level member is "
            "reported."
        ),
        "interface_only",
        "compact_source_two_members",
    ),
    (
        STRUCT_002,
        0,
        "A top-level method beside a class declaration fails too.",
        "interface_only",
        "method_beside_a_class",
    ),
    (
        STRUCT_002,
        0,
        "A file with only an interface declaration is not judged.",
        "interface_only",
        "compact_source_method",
    ),
    (
        STRUCT_002,
        0,
        "A file with only an enum declaration is not judged.",
        "enum_only",
        "compact_source_method",
    ),
    (
        STRUCT_002,
        0,
        "A file with only a record declaration is not judged.",
        "record_only",
        "compact_source_method",
    ),
    (
        STRUCT_002,
        0,
        "A file with only an annotation type declaration is not judged.",
        "annotation_only",
        "compact_source_method",
    ),
    (
        STRUCT_002,
        0,
        "An empty file is not judged.",
        "empty_file",
        "compact_source_method",
    ),
    (
        STRUCT_002,
        0,
        "A `package-info.java` file, with only a package, is not judged.",
        "package_info",
        "compact_source_method",
    ),
    (
        STRUCT_002,
        0,
        (
            "Once per statement: two statements before `super(...)` "
            "give two findings."
        ),
        SUPER_IS_FIRST,
        "two_statements_before_super",
    ),
    (
        STRUCT_002,
        0,
        (
            "A declaration before `super(...)` fails, at its first "
            "token."
        ),
        SUPER_IS_FIRST,
        "declaration_before_super",
    ),
]
