# python-kind: library
"""The clauses of NAME-004, one for each statement.

A static final field whose declared type is one of the listed types
(a primitive, a boxed primitive, String, BigInteger, BigDecimal,
Duration, Instant, LocalDate, LocalTime, LocalDateTime, Pattern or
Path) must match [A-Z][A-Z0-9]*(_[A-Z0-9]+)*, unless it is named
serialVersionUID. A finding is at the name token, once for each field.
A listed type counts only as a JDK name (Jon's reading): imported by
name, written fully qualified, or in java.lang. A field of an interface
or annotation type is static final without the modifiers.
"""

__all__ = ["CLAUSES"]

NAME_004 = "NAME-004"
CAMEL_CASE_NAME = "camel_case_name"
BOUNDARY_NAMES = "boundary_names"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_004,
        0,
        (
            "A static final field of a primitive type is named in "
            "UPPER_SNAKE_CASE: one in lowerCamelCase fails, at the "
            "name token."
        ),
        "primitives_upper",
        "primitives_lower",
    ),
    (
        NAME_004,
        0,
        "The same holds for each boxed primitive type.",
        "boxed_upper",
        "boxed_lower",
    ),
    (
        NAME_004,
        0,
        (
            "The same holds for String, BigInteger, BigDecimal, "
            "Duration, Instant, LocalDate, LocalTime, LocalDateTime, "
            "Pattern and Path."
        ),
        "reference_types_upper",
        "reference_types_lower",
    ),
    (
        NAME_004,
        0,
        "A name in mixed case with an underscore fails.",
        BOUNDARY_NAMES,
        "mixed_case_name",
    ),
    (
        NAME_004,
        0,
        "A name in lowerCamelCase fails.",
        BOUNDARY_NAMES,
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        (
            "Digits are allowed after the first letter and after an "
            "underscore."
        ),
        BOUNDARY_NAMES,
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        "A trailing underscore fails.",
        BOUNDARY_NAMES,
        "trailing_underscore",
    ),
    (
        NAME_004,
        0,
        "A leading underscore fails.",
        BOUNDARY_NAMES,
        "leading_underscore",
    ),
    (
        NAME_004,
        0,
        "Two underscores in a row fail.",
        BOUNDARY_NAMES,
        "double_underscore",
    ),
    (
        NAME_004,
        0,
        "A field named serialVersionUID is exempt.",
        "serial_version_uid",
        "serial_version_uid_wrong_case",
    ),
    (
        NAME_004,
        0,
        "A name that only resembles serialVersionUID is not exempt.",
        "serial_version_uid",
        "serial_version_uid_wrong_case",
    ),
    (
        NAME_004,
        0,
        (
            "A field that is final but not static, or static but not "
            "final, or a final local, is not judged."
        ),
        "not_static_final",
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        (
            "A static final field of any other type is not judged: "
            "the list holds the types whose values cannot change."
        ),
        "other_types_not_judged",
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        (
            "A field of an interface is static final without the "
            "modifiers, so a listed type in lowerCamelCase fails."
        ),
        "interface_constant_upper",
        "interface_constant_lower",
    ),
    (
        NAME_004,
        0,
        "A field of an annotation type is judged the same way.",
        "annotation_constant_upper",
        "annotation_constant_lower",
    ),
    (
        NAME_004,
        0,
        (
            "A listed type name that is not imported is not a JDK name, "
            "so the field is not judged."
        ),
        "listed_type_not_imported",
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        (
            "A listed type name imported from another package is not "
            "a JDK name."
        ),
        "other_package_import",
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        "A listed type written fully qualified is a JDK name: judged.",
        "qualified_type_upper",
        "qualified_type_lower",
    ),
    (
        NAME_004,
        0,
        (
            "A type written Other.String is not java.lang.String: a "
            "two-part name whose first part is not a JDK package is not "
            "judged as a listed type."
        ),
        "qualified_other_package_type",
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        "An array is not a primitive, so an array constant is not judged.",
        "array_types_not_judged",
        CAMEL_CASE_NAME,
    ),
    (
        NAME_004,
        0,
        "A field is static final whatever the order of its modifiers.",
        BOUNDARY_NAMES,
        "final_static_order",
    ),
    (
        NAME_004,
        0,
        "A static final field of a nested type is judged too.",
        BOUNDARY_NAMES,
        "nested_type_constant",
    ),
    (
        NAME_004,
        0,
        "Once per fault: each badly named constant is a finding.",
        BOUNDARY_NAMES,
        "two_bad_constants",
    ),
    (
        NAME_004,
        0,
        "A file with no valid kind line is judged too.",
        BOUNDARY_NAMES,
        "no_kind_line",
    ),
    (
        NAME_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        CAMEL_CASE_NAME,
    ),
]
