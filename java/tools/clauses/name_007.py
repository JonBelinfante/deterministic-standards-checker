# python-kind: library
"""The clauses of NAME-007, one for each statement.

A type variable is a single capital letter with an optional digit
(T, K, T2), or a class-style name ending in a capital T (RequestT).
Any other type variable is a finding, at the name token of its
declaration, once for each type variable. The position table names no
row for NAME-007, so the default for a declaration applies. A use of a
type variable, in a bound or a signature, is not a declaration and is
not judged again.

Open point, not sampled: whether "class-style" means NAME-001's
pattern [A-Z][a-zA-Z0-9]*, so that `Request_T` or `Request$T` fails.
The samples use names that both readings judge alike.
"""

__all__ = ["CLAUSES"]

NAME_007 = "NAME-007"
SINGLE_CAPITAL_LETTERS = "single_capital_letters"
LETTER_AND_DIGIT = "letter_and_digit"
CLASS_STYLE_ENDING_IN_T = "class_style_ending_in_t"
CLASS_STYLE_NOT_ENDING_IN_T = "class_style_not_ending_in_t"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        NAME_007,
        0,
        (
            "A single capital letter passes; a single lower-case letter "
            "fails, at the name token of the type variable."
        ),
        SINGLE_CAPITAL_LETTERS,
        "lower_case_letter",
    ),
    (
        NAME_007,
        0,
        (
            "A capital letter followed by one digit passes; two digits "
            "fail, as one digit is the limit."
        ),
        LETTER_AND_DIGIT,
        "two_digits",
    ),
    (
        NAME_007,
        0,
        (
            "A class-style name ending in a capital T passes; a "
            "class-style name ending otherwise fails."
        ),
        CLASS_STYLE_ENDING_IN_T,
        CLASS_STYLE_NOT_ENDING_IN_T,
    ),
    (
        NAME_007,
        0,
        (
            "Two capitals pass when the second is T; two capitals that "
            "do not end in T, with no digit, fail."
        ),
        "two_letters_ending_in_t",
        "two_capitals_not_ending_in_t",
    ),
    (
        NAME_007,
        0,
        "A class-style name ending in a lower-case t fails.",
        CLASS_STYLE_ENDING_IN_T,
        "lower_t_ending",
    ),
    (
        NAME_007,
        0,
        (
            "A name that starts with a lower-case letter is not "
            "class-style, even when it ends in T, and fails."
        ),
        CLASS_STYLE_ENDING_IN_T,
        "lower_camel_ending_in_t",
    ),
    (
        NAME_007,
        0,
        "The type variables of a class are judged.",
        SINGLE_CAPITAL_LETTERS,
        "class_type_variable",
    ),
    (
        NAME_007,
        0,
        "The type variables of an interface are judged.",
        SINGLE_CAPITAL_LETTERS,
        "interface_type_variable",
    ),
    (
        NAME_007,
        0,
        "The type variables of a record are judged.",
        SINGLE_CAPITAL_LETTERS,
        "record_type_variable",
    ),
    (
        NAME_007,
        0,
        "The type variables of a constructor are judged.",
        SINGLE_CAPITAL_LETTERS,
        "constructor_type_variable",
    ),
    (
        NAME_007,
        0,
        "Once per fault: each badly named type variable is a finding.",
        SINGLE_CAPITAL_LETTERS,
        "two_bad_type_variables",
    ),
    (
        NAME_007,
        0,
        (
            "A type variable is judged where it is declared: its uses in "
            "a bound or a signature are no further finding."
        ),
        SINGLE_CAPITAL_LETTERS,
        "uses_not_judged",
    ),
    (
        NAME_007,
        0,
        (
            "A type argument or a bound that names a class is not a type "
            "variable and is not judged."
        ),
        "type_arguments_not_judged",
        CLASS_STYLE_NOT_ENDING_IN_T,
    ),
    (
        NAME_007,
        0,
        "A file with no valid kind line is judged too.",
        SINGLE_CAPITAL_LETTERS,
        "no_kind_line",
    ),
    (
        NAME_007,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        CLASS_STYLE_NOT_ENDING_IN_T,
    ),
]
