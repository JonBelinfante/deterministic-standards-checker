# python-kind: library
"""The clauses of IMM-006, one for each statement.

A field, a record component or a parameter whose type is `Optional`,
`OptionalInt`, `OptionalLong` or `OptionalDouble` is a finding, at the
first token of the type name (a qualified name starts at its first
part), never at the name of the field or parameter (the standard's table
has the row for IMM-006), once for each fault. The name must be a JDK
name: a single-type import from `java.util`, or the name written in
full. A return type and a local variable are not in the list. A type
written `Optional<?>`, with the simple name and an unbounded wildcard,
is not judged; a bounded wildcard, any other argument and
`java.util.Optional<?>` are. The rule is judged in files of kind
application and library only.

Assumed, not in the text: a type argument (`List<Optional<String>>`)
does not make the field of type `Optional`; a raw `Optional` is still
`Optional`; the parameter of an abstract method of an interface is a
parameter.

Decided by Jon (Q178): an array or varargs of `Optional` is judged by
its element type, and the finding is at the `Optional` token; an
explicitly typed lambda parameter and an enhanced `for` variable are not
judged.

Decided by Jon (Q180): one declaration with several declarators
(`Optional<String> a, b;`) is one finding, at the type token, since the
declarators share one type.
"""

__all__ = ["CLAUSES"]

IMM_006 = "IMM-006"
RETURN_TYPE = "return_type"
FIELD_OPTIONAL = "field_optional"
UNBOUNDED = "unbounded_wildcard"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        IMM_006,
        0,
        (
            "A field of type `Optional` fails, at the first token of "
            "the type name."
        ),
        RETURN_TYPE,
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        "A field of type `OptionalInt` fails.",
        RETURN_TYPE,
        "field_optional_int",
    ),
    (
        IMM_006,
        0,
        "A field of type `OptionalLong` fails.",
        RETURN_TYPE,
        "field_optional_long",
    ),
    (
        IMM_006,
        0,
        "A field of type `OptionalDouble` fails.",
        RETURN_TYPE,
        "field_optional_double",
    ),
    (
        IMM_006,
        0,
        "A method parameter of type `Optional` fails.",
        RETURN_TYPE,
        "parameter_optional",
    ),
    (
        IMM_006,
        0,
        "A method parameter of type `OptionalInt` fails.",
        RETURN_TYPE,
        "parameter_optional_int",
    ),
    (
        IMM_006,
        0,
        "A constructor parameter of type `Optional` fails.",
        RETURN_TYPE,
        "constructor_parameter",
    ),
    (
        IMM_006,
        0,
        "A record component of type `Optional` fails.",
        RETURN_TYPE,
        "record_component",
    ),
    (
        IMM_006,
        0,
        (
            "A parameter of an abstract method of an interface fails "
            "too."
        ),
        RETURN_TYPE,
        "interface_parameter",
    ),
    (
        IMM_006,
        0,
        (
            "A return type of `Optional` is not judged: it is what "
            "the type is for."
        ),
        RETURN_TYPE,
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        "A local variable of type `Optional` is not judged.",
        "local_variable",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        (
            "An `Optional` inside a type argument "
            "(`List<Optional<String>>`) does not make the field or "
            "parameter an `Optional`."
        ),
        "type_argument",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        (
            "An array field is judged by its element type and fails, "
            "at the `Optional` token."
        ),
        RETURN_TYPE,
        "array_field",
    ),
    (
        IMM_006,
        0,
        "An array parameter is judged by its element type and fails.",
        RETURN_TYPE,
        "array_parameter",
    ),
    (
        IMM_006,
        0,
        "A varargs parameter is judged by its element type and fails.",
        RETURN_TYPE,
        "varargs_parameter",
    ),
    (
        IMM_006,
        0,
        "An explicitly typed lambda parameter is not judged.",
        "lambda_parameter",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        "An enhanced `for` variable is not judged.",
        "enhanced_for_variable",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        "A raw `Optional` field is still an `Optional` and fails.",
        RETURN_TYPE,
        "raw_optional",
    ),
    (
        IMM_006,
        0,
        (
            "`Optional<?>` is not judged, as a field, a parameter or a "
            "record component; a bounded wildcard, `Optional<? extends "
            "T>` or `Optional<? super T>`, fails."
        ),
        UNBOUNDED,
        "bounded_wildcard",
    ),
    (
        IMM_006,
        0,
        (
            "The simple name is needed: `java.util.Optional<?>` fails, at "
            "its first part."
        ),
        UNBOUNDED,
        "qualified_wildcard",
    ),
    (
        IMM_006,
        0,
        (
            "The wildcard is the argument itself: `Optional<List<?>>` and "
            "`Optional<Object>` fail."
        ),
        UNBOUNDED,
        "wildcard_deeper",
    ),
    (
        IMM_006,
        0,
        (
            "An array or varargs of `Optional<?>` is judged by its "
            "element type, so it is not a finding; one of "
            "`Optional<String>` is."
        ),
        "unbounded_wildcard_array",
        "array_parameter",
    ),
    (
        IMM_006,
        0,
        (
            "A name written in full, `java.util.Optional`, is a JDK "
            "name and fails, at its first part."
        ),
        RETURN_TYPE,
        "qualified_optional",
    ),
    (
        IMM_006,
        0,
        (
            "An annotation or a modifier before the type does not "
            "move the finding from the type name."
        ),
        RETURN_TYPE,
        "modifier_before_type",
    ),
    (
        IMM_006,
        0,
        "The field of a nested class is judged too.",
        RETURN_TYPE,
        "nested_field",
    ),
    (
        IMM_006,
        0,
        "Once for each fault: two fields are two findings.",
        RETURN_TYPE,
        "two_faults",
    ),
    (
        IMM_006,
        0,
        (
            "Two declarators in one declaration, `Optional<String> a, "
            "b;`, are one finding, at the type token."
        ),
        RETURN_TYPE,
        "two_declarators",
    ),
    (
        IMM_006,
        0,
        "A field and a parameter are two findings.",
        RETURN_TYPE,
        "field_and_parameter",
    ),
    (
        IMM_006,
        0,
        "A simple name that is not imported is not a JDK name.",
        "no_import",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        (
            "A wildcard import does not make a simple name a JDK name, "
            "since only a single-type import does."
        ),
        "wildcard_import",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        (
            "A name imported or written in full from another package "
            "is not a JDK name."
        ),
        "other_package",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        "A file of kind application is judged.",
        RETURN_TYPE,
        "application_kind",
    ),
    (
        IMM_006,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        FIELD_OPTIONAL,
    ),
    (
        IMM_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD_OPTIONAL,
    ),
]
