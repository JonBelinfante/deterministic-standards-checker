# python-kind: library
"""The clauses of NAME-002, one for each statement.

A method name that does not match [a-z][a-zA-Z0-9]* is a finding, at
its name token, once for each method. In a test (a file of kind test,
Jon's reading) a run of one or more underscores may separate parts,
and each part must match [a-z][a-zA-Z0-9]*. A constructor is not a
method.
"""

__all__ = ["CLAUSES"]

NAME_002 = "NAME-002"
LOWER_CAMEL_METHODS = "lower_camel_methods"
UPPER_START = "upper_start"
UNDERSCORE_IN_METHOD = "underscore_in_method"
TEST_UNDERSCORE_PARTS = "test_underscore_parts"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_002,
        0,
        (
            "A method name that starts with an upper-case letter fails, "
            "at the name token."
        ),
        LOWER_CAMEL_METHODS,
        UPPER_START,
    ),
    (
        NAME_002,
        0,
        "Outside a test, an underscore in a method name fails.",
        LOWER_CAMEL_METHODS,
        UNDERSCORE_IN_METHOD,
    ),
    (
        NAME_002,
        0,
        "A dollar sign in a method name fails.",
        LOWER_CAMEL_METHODS,
        "dollar_in_method",
    ),
    (
        NAME_002,
        0,
        (
            "In a test, underscores between lowerCamelCase parts are "
            "allowed."
        ),
        TEST_UNDERSCORE_PARTS,
        UNDERSCORE_IN_METHOD,
    ),
    (
        NAME_002,
        0,
        "In a test, a method name in plain lowerCamelCase passes.",
        "test_plain_camel",
        "test_upper_start",
    ),
    (
        NAME_002,
        0,
        (
            "In a test, a part after an underscore must be "
            "lowerCamelCase too: one that starts with a capital fails."
        ),
        TEST_UNDERSCORE_PARTS,
        "test_part_upper_start",
    ),
    (
        NAME_002,
        0,
        "A run of underscores separates two parts in a test.",
        "test_underscore_run",
        UNDERSCORE_IN_METHOD,
    ),
    (
        NAME_002,
        0,
        "In a test, a leading underscore fails: the first part is empty.",
        TEST_UNDERSCORE_PARTS,
        "test_leading_underscore",
    ),
    (
        NAME_002,
        0,
        "In a test, a trailing underscore fails: the last part is empty.",
        TEST_UNDERSCORE_PARTS,
        "test_trailing_underscore",
    ),
    (
        NAME_002,
        0,
        "In a test, a part that starts with a digit fails.",
        TEST_UNDERSCORE_PARTS,
        "test_digit_part",
    ),
    (
        NAME_002,
        0,
        (
            "In a test means a file of kind test: a method without "
            "@Test may have underscores there."
        ),
        "test_underscore_without_annotation",
        UNDERSCORE_IN_METHOD,
    ),
    (
        NAME_002,
        0,
        (
            "A file that is not a test fails on an underscore in an "
            "application too."
        ),
        TEST_UNDERSCORE_PARTS,
        "underscore_in_application",
    ),
    (
        NAME_002,
        0,
        (
            "@Test does not make a file a test: in a library an "
            "underscore still fails."
        ),
        TEST_UNDERSCORE_PARTS,
        "underscore_with_test_annotation_in_library",
    ),
    (
        NAME_002,
        0,
        "A constructor is not a method, so its name is not judged here.",
        "constructor_not_a_method",
        UPPER_START,
    ),
    (
        NAME_002,
        0,
        "The rule applies to a method of an interface.",
        "interface_method_lower",
        "interface_method_upper",
    ),
    (
        NAME_002,
        0,
        "The rule applies to a method of an enum.",
        LOWER_CAMEL_METHODS,
        "enum_method_upper",
    ),
    (
        NAME_002,
        0,
        "The rule applies to a method of a record.",
        LOWER_CAMEL_METHODS,
        "record_method_upper",
    ),
    (
        NAME_002,
        0,
        "The rule applies to a method of an anonymous class.",
        LOWER_CAMEL_METHODS,
        "anonymous_class_method_upper",
    ),
    (
        NAME_002,
        0,
        "The rule applies to a method in the body of an enum constant.",
        LOWER_CAMEL_METHODS,
        "enum_constant_body_method_upper",
    ),
    (
        NAME_002,
        0,
        "Once per fault: each badly named method is a finding.",
        LOWER_CAMEL_METHODS,
        "two_bad_methods",
    ),
    (
        NAME_002,
        0,
        "An element of an annotation type is a method and is judged.",
        "annotation_element_lower",
        "annotation_element_upper",
    ),
    (
        NAME_002,
        0,
        "A method with @Override is judged like any other.",
        LOWER_CAMEL_METHODS,
        "override_not_exempt",
    ),
    (
        NAME_002,
        0,
        "A call or a method reference of a badly named method is no fault.",
        "calls_not_judged",
        UPPER_START,
    ),
    (
        NAME_002,
        0,
        "A file with no valid kind line is judged too.",
        LOWER_CAMEL_METHODS,
        "no_kind_line",
    ),
    (
        NAME_002,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        UPPER_START,
    ),
]
