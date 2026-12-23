# python-kind: library
"""The clauses of NAME-001, one for each statement.

A type name that does not match [A-Z][a-zA-Z0-9]* is a finding, at its
name token, once for each type. The rule applies to a class, interface,
enum, record and annotation type, nested and local ones too.
"""

__all__ = ["CLAUSES"]

NAME_001 = "NAME-001"
UPPER_CAMEL_TYPE = "upper_camel_type"
LOWER_START = "lower_start"
CAPITALS_AND_DIGITS = "capitals_and_digits"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_001,
        0,
        (
            "A class name that starts with a lower-case letter fails, "
            "at the name token."
        ),
        UPPER_CAMEL_TYPE,
        LOWER_START,
    ),
    (
        NAME_001,
        0,
        "An underscore in a type name fails.",
        UPPER_CAMEL_TYPE,
        "underscore_in_name",
    ),
    (
        NAME_001,
        0,
        "A trailing underscore fails too.",
        UPPER_CAMEL_TYPE,
        "trailing_underscore",
    ),
    (
        NAME_001,
        0,
        "Capitals in a row and digits after the first letter are allowed.",
        CAPITALS_AND_DIGITS,
        LOWER_START,
    ),
    (
        NAME_001,
        0,
        "A letter outside ASCII does not match the pattern.",
        UPPER_CAMEL_TYPE,
        "non_ascii_letter",
    ),
    (
        NAME_001,
        0,
        "The rule applies to an interface name.",
        "interface_upper",
        "interface_lower",
    ),
    (
        NAME_001,
        0,
        "The rule applies to an enum name.",
        "enum_upper",
        "enum_lower",
    ),
    (
        NAME_001,
        0,
        "The rule applies to a record name.",
        "record_upper",
        "record_lower",
    ),
    (
        NAME_001,
        0,
        "The rule applies to an annotation type name.",
        "annotation_upper",
        "annotation_lower",
    ),
    (
        NAME_001,
        0,
        "The rule applies to the name of a nested type.",
        "nested_upper",
        "nested_lower",
    ),
    (
        NAME_001,
        0,
        "The rule applies to the name of a local class.",
        "local_upper",
        "local_class_lower",
    ),
    (
        NAME_001,
        0,
        "The rule applies to the name of a local record.",
        "local_upper",
        "local_record_lower",
    ),
    (
        NAME_001,
        0,
        "Once per fault: each badly named type is a finding.",
        UPPER_CAMEL_TYPE,
        "two_bad_types",
    ),
    (
        NAME_001,
        0,
        (
            "The constructor of a badly named class adds no finding of "
            "its own."
        ),
        UPPER_CAMEL_TYPE,
        "constructor_not_counted",
    ),
    (
        NAME_001,
        0,
        "An anonymous class has no name, so it gives no finding.",
        "anonymous_class",
        LOWER_START,
    ),
    (
        NAME_001,
        0,
        "A type variable is not judged here, whatever its case.",
        "type_variable_lower",
        LOWER_START,
    ),
    (
        NAME_001,
        0,
        (
            "An annotation or a modifier before the type does not move "
            "the finding from the name token."
        ),
        UPPER_CAMEL_TYPE,
        "annotated_type",
    ),
    (
        NAME_001,
        0,
        "A file with no valid kind line is judged too.",
        UPPER_CAMEL_TYPE,
        "no_kind_line",
    ),
    (
        NAME_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        LOWER_START,
    ),
]
