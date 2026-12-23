# python-kind: library
"""The clauses of NAME-009, one for each statement.

A name of one letter is a finding, at the name token of its
declaration, once for each such name. The exemptions are `i`, `j` and
`k` declared as counters in the header of a basic `for`, `e` as a
catch parameter, a type variable and a lambda parameter. The position
table names no row for NAME-009, so the default for a declaration
applies.

Open points, not sampled: which declarations count as a "name" beyond
variables, fields, parameters, record components and pattern variables
(a method, a type, an enum constant, a label, a package part), and
whether a use of a name is judged as well (no sample uses a non-exempt
one-letter name); and whether `i`, `j` or `k` as the variable of an
enhanced `for` is a counter.
"""

__all__ = ["CLAUSES"]

NAME_009 = "NAME-009"
DESCRIPTIVE_NAMES = "descriptive_names"
FOR_COUNTERS = "for_counters"
CATCH_PARAMETER_E = "catch_parameter_e"
LOCAL_VARIABLE = "local_variable"
FIELD = "field"
PARAMETER = "parameter"
COUNTER_OUTSIDE_FOR = "counter_outside_for"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_009,
        0,
        "A local variable of one letter fails, at its name token.",
        DESCRIPTIVE_NAMES,
        LOCAL_VARIABLE,
    ),
    (
        NAME_009,
        0,
        "A field of one letter fails.",
        DESCRIPTIVE_NAMES,
        FIELD,
    ),
    (
        NAME_009,
        0,
        "A method parameter of one letter fails.",
        DESCRIPTIVE_NAMES,
        PARAMETER,
    ),
    (
        NAME_009,
        0,
        "A record component of one letter fails.",
        DESCRIPTIVE_NAMES,
        "record_component",
    ),
    (
        NAME_009,
        0,
        "A pattern variable of one letter fails.",
        DESCRIPTIVE_NAMES,
        "pattern_variable",
    ),
    (
        NAME_009,
        0,
        (
            "Two characters are not a single letter: a name of two "
            "characters, a letter and a digit included, passes."
        ),
        DESCRIPTIVE_NAMES,
        LOCAL_VARIABLE,
    ),
    (
        NAME_009,
        0,
        "`i`, `j` and `k` declared as counters in a `for` header pass.",
        FOR_COUNTERS,
        COUNTER_OUTSIDE_FOR,
    ),
    (
        NAME_009,
        0,
        "Only `i`, `j` and `k` are exempt in a `for` header: `l` fails.",
        FOR_COUNTERS,
        "letter_after_k",
    ),
    (
        NAME_009,
        0,
        (
            "Another one-letter variable declared in a `for` header "
            "beside a counter fails."
        ),
        FOR_COUNTERS,
        "other_letter_in_for_header",
    ),
    (
        NAME_009,
        0,
        (
            "The variable of an enhanced `for` that is not `i`, `j` or "
            "`k` fails."
        ),
        FOR_COUNTERS,
        "enhanced_for_variable",
    ),
    (
        NAME_009,
        0,
        "`e` as a catch parameter passes, in a multi-catch too.",
        CATCH_PARAMETER_E,
        "e_outside_catch",
    ),
    (
        NAME_009,
        0,
        "A catch parameter of another single letter fails.",
        CATCH_PARAMETER_E,
        "catch_parameter_not_e",
    ),
    (
        NAME_009,
        0,
        "A type variable may be a single letter.",
        "type_variables",
        FIELD,
    ),
    (
        NAME_009,
        0,
        (
            "A lambda parameter may be a single letter, typed or not; a "
            "method parameter may not."
        ),
        "lambda_parameters",
        PARAMETER,
    ),
    (
        NAME_009,
        0,
        "Once per fault: each one-letter name is a finding.",
        DESCRIPTIVE_NAMES,
        "two_single_letters",
    ),
    (
        NAME_009,
        0,
        "A file with no valid kind line is judged too.",
        DESCRIPTIVE_NAMES,
        "no_kind_line",
    ),
    (
        NAME_009,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        FIELD,
    ),
]
