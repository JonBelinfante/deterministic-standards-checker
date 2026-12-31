# python-kind: library
"""The clauses of FUNC-003, one for each statement.

A method or constructor has at most 5 parameters. A finding is at the
name token of the method or constructor, once for each one over the
limit, however many parameters it has. The components of a record are
not parameters: an explicit canonical constructor of a record is
exempt, a compact constructor has no list to count, and a constructor of
a record whose whole body is one call `this(...)` is exempt. The same
constructor of a class is judged.
"""

__all__ = ["CLAUSES"]

FUNC_003 = "FUNC-003"
FIVE = "five_parameters"
SIX = "six_parameters"
RECORD_THIS_CALL = "record_this_call_only"

CLAUSES = [
    (
        FUNC_003,
        0,
        (
            "A method with 5 parameters passes; one with 6 fails, at "
            "its name token."
        ),
        FIVE,
        SIX,
    ),
    (
        FUNC_003,
        0,
        "A constructor is judged like a method, at its name token.",
        "constructor_five_parameters",
        "constructor_six_parameters",
    ),
    (
        FUNC_003,
        0,
        "A varargs parameter counts as one parameter.",
        "varargs_counts_once",
        "varargs_makes_six",
    ),
    (
        FUNC_003,
        0,
        (
            "Commas inside type arguments and annotation arguments "
            "separate no parameters, and `final`, annotations and "
            "array types do not change the count; the finding is at "
            "the name token, not at the first line of the list."
        ),
        "decorated_parameters_at_5",
        "decorated_parameters_at_6",
    ),
    (
        FUNC_003,
        0,
        "A record's components are not parameters.",
        "record_components_not_parameters",
        SIX,
    ),
    (
        FUNC_003,
        0,
        (
            "An explicit canonical constructor of a record, with the "
            "types and names of the components in order, is exempt; "
            "an explicit constructor with other types that does more "
            "than call `this(...)` is judged, at its name token."
        ),
        "canonical_constructor_exempt",
        "noncanonical_types_six_parameters",
    ),
    (
        FUNC_003,
        0,
        (
            "An explicit constructor of a record whose list is not "
            "the components (here one parameter more), and that does "
            "more than call `this(...)`, is judged, at its name token."
        ),
        "canonical_constructor_exempt",
        "noncanonical_extra_parameter",
    ),
    (
        FUNC_003,
        0,
        (
            "A constructor of a record whose whole body is one call "
            "`this(...)` is exempt; with a statement after the call it "
            "is judged."
        ),
        RECORD_THIS_CALL,
        "noncanonical_extra_parameter",
    ),
    (
        FUNC_003,
        0,
        (
            "The same holds when the parameters have other types than "
            "the components, and a comment in the body is not a "
            "statement; a second statement is."
        ),
        "record_this_call_other_types",
        "noncanonical_types_six_parameters",
    ),
    (
        FUNC_003,
        0,
        (
            "A constructor of a class whose whole body is one call "
            "`this(...)` is judged: only a record's is exempt."
        ),
        RECORD_THIS_CALL,
        "class_this_call_only",
    ),
    (
        FUNC_003,
        0,
        (
            "The constructor belongs to the nearest type: one of a class "
            "nested in a record is judged."
        ),
        RECORD_THIS_CALL,
        "class_nested_in_record",
    ),
    (
        FUNC_003,
        0,
        (
            "The one statement is a call: a constructor of a record whose "
            "only statement is an `if` is judged."
        ),
        RECORD_THIS_CALL,
        "record_if_only",
    ),
    (
        FUNC_003,
        0,
        (
            "The one call is `this(...)`: a constructor of a record whose "
            "only statement is `init();` is judged."
        ),
        RECORD_THIS_CALL,
        "record_other_call_only",
    ),
    (
        FUNC_003,
        0,
        "A compact constructor has no parameter list to count.",
        "compact_constructor_no_list",
        SIX,
    ),
    (
        FUNC_003,
        0,
        "The type parameters of a method are not parameters.",
        "type_parameters_not_counted",
        SIX,
    ),
    (
        FUNC_003,
        0,
        "The parameters of a lambda are not parameters of a method.",
        "lambda_parameters_not_counted",
        SIX,
    ),
    (
        FUNC_003,
        0,
        "A method without a body, in an interface, is judged too.",
        FIVE,
        "interface_method_six_parameters",
    ),
    (
        FUNC_003,
        0,
        (
            "Once for each method: a method with 9 parameters gives "
            "one finding."
        ),
        FIVE,
        "nine_parameters",
    ),
    (
        FUNC_003,
        0,
        "Each method over the limit gives its own finding.",
        FIVE,
        "two_methods_six_parameters",
    ),
    (
        FUNC_003,
        0,
        "A file of kind application is judged.",
        FIVE,
        "application_kind_six_parameters",
    ),
    (
        FUNC_003,
        0,
        "A file of kind test is judged.",
        FIVE,
        "test_kind_six_parameters",
    ),
    (
        FUNC_003,
        0,
        "A file with no valid kind line is judged too.",
        FIVE,
        "no_kind_line_six_parameters",
    ),
    (
        FUNC_003,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        "not_parsed",
        SIX,
    ),
]
