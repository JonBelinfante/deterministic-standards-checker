# python-kind: library
"""The clauses of CLS-001, one for each statement.

A class, enum or record that has more than 15 distinct method names is
a finding, at the name token of the class, once for each class (the
standard's table has the row for CLS-001). Not counted: constructors,
methods annotated `@Override`, and methods of one statement named
`getX`, `isX` or `setX`; overloads of one name count once. An interface
or annotation type is not judged. The rule is judged in files of kind
application and library only.

The text says (amended 28 December 2026): `X` in `getX`, `isX` and
`setX` is an upper-case letter or a digit, then any rest, so `get()`,
`issue()`, `settle()` and `get_size()` are not accessors; and a nested
class counts for itself only. An anonymous class is not judged.

Open points, not sampled: a getter, an `isX` or a `setX` with an empty
or no body; whether one compound statement, an `if` with two branches,
is one statement; whether `X` may be a non-ASCII upper-case letter; a
method of an enum constant body.

An anonymous class is a nested class, so its methods count for itself
only and are not added to those of the class that holds it; the sample
`anonymous_not_judged` follows that.
"""

__all__ = ["CLAUSES"]

CLS_001 = "CLS-001"
FIFTEEN = "fifteen_names"
SIXTEEN = "sixteen_names"
NOT_PARSED = "not_parsed"

ACCESSOR_DIGIT_NOT_COUNTED = "accessor_digit_not_counted"
ACCESSOR_ONE_LETTER_NOT_COUNTED = "accessor_one_letter_not_counted"

CLAUSES = [
    (
        CLS_001,
        0,
        (
            "A class with 15 distinct method names passes; one with 16 "
            "fails, at the name token of the class."
        ),
        FIFTEEN,
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        (
            "Once per class: a class with 20 names is one finding, not "
            "one for each name over the limit."
        ),
        FIFTEEN,
        "twenty_names",
    ),
    (
        CLS_001,
        0,
        (
            "Overloads of one name count once: 15 names with 20 "
            "declarations pass, and the sixteenth name still fails."
        ),
        "overloads_once",
        "overloads_sixteen_names",
    ),
    (
        CLS_001,
        0,
        "Constructors are not counted.",
        "constructors_not_counted",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        "Methods annotated `@Override` are not counted.",
        "override_not_counted",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        (
            "An annotation other than `@Override` does not exempt a "
            "method."
        ),
        FIFTEEN,
        "override_other_annotation",
    ),
    (
        CLS_001,
        0,
        (
            "A method of one statement named `getX` is not counted; "
            "one of two statements is."
        ),
        "getter_not_counted",
        "getter_two_statements",
    ),
    (
        CLS_001,
        0,
        (
            "A method of one statement named `isX` is not counted; "
            "one of two statements is."
        ),
        "is_not_counted",
        "is_two_statements",
    ),
    (
        CLS_001,
        0,
        (
            "A method of one statement named `setX` is not counted; "
            "one of two statements is."
        ),
        "setter_not_counted",
        "setter_two_statements",
    ),
    (
        CLS_001,
        0,
        (
            "`X` in `getX` may be a digit (`get2`, `is2`, `set2`); a "
            "lower-case letter after `get` is not an accessor "
            "(`getsize`)."
        ),
        ACCESSOR_DIGIT_NOT_COUNTED,
        "accessor_lower_case_get_counted",
    ),
    (
        CLS_001,
        0,
        (
            "A lower-case letter after `is` is not an accessor "
            "(`issue` is counted)."
        ),
        ACCESSOR_DIGIT_NOT_COUNTED,
        "accessor_lower_case_is_counted",
    ),
    (
        CLS_001,
        0,
        (
            "A lower-case letter after `set` is not an accessor "
            "(`settle` is counted)."
        ),
        ACCESSOR_DIGIT_NOT_COUNTED,
        "accessor_lower_case_set_counted",
    ),
    (
        CLS_001,
        0,
        (
            "`X` may be the last character (`getA`, `isA`, `setA` are "
            "not counted); `get` with nothing after it is counted."
        ),
        ACCESSOR_ONE_LETTER_NOT_COUNTED,
        "bare_get_counted",
    ),
    (
        CLS_001,
        0,
        "`is` with nothing after it is counted.",
        ACCESSOR_ONE_LETTER_NOT_COUNTED,
        "bare_is_counted",
    ),
    (
        CLS_001,
        0,
        "`set` with nothing after it is counted.",
        ACCESSOR_ONE_LETTER_NOT_COUNTED,
        "bare_set_counted",
    ),
    (
        CLS_001,
        0,
        (
            "An underscore after the prefix is not an upper-case "
            "letter or a digit: `get_size` is counted."
        ),
        FIFTEEN,
        "accessor_underscore_counted",
    ),
    (
        CLS_001,
        0,
        (
            "A name with one exempt overload and one counted overload "
            "counts once, and counts."
        ),
        "exempt_overload_pair_counts_once",
        "exempt_overload_pair_counted",
    ),
    (
        CLS_001,
        0,
        "A static method and a private method are counted.",
        "static_private_at_limit",
        "static_private_counted",
    ),
    (
        CLS_001,
        0,
        (
            "An enum is judged: 15 names pass, 16 fail, at the name "
            "token of the enum."
        ),
        "enum_fifteen",
        "enum_sixteen",
    ),
    (
        CLS_001,
        0,
        (
            "A record is judged: 15 declared names pass, 16 fail, at "
            "the name token of the record; its implicit accessors are "
            "not declared and not counted."
        ),
        "record_fifteen",
        "record_sixteen",
    ),
    (
        CLS_001,
        0,
        "An interface is not judged, however many methods it has.",
        "interface_sixteen",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        (
            "An annotation type is not judged, however many elements "
            "it has."
        ),
        "annotation_sixteen",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        (
            "The methods of a nested class are not added to those of "
            "the class that holds it."
        ),
        "nested_not_added",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        (
            "A nested class is judged on its own methods, and the "
            "finding is at its own name token."
        ),
        FIFTEEN,
        "nested_class_over",
    ),
    (
        CLS_001,
        0,
        "Once per fault: each class over the limit is a finding.",
        FIFTEEN,
        "two_classes",
    ),
    (
        CLS_001,
        0,
        (
            "An annotation or a modifier before the class does not "
            "move the finding from the name token."
        ),
        FIFTEEN,
        "annotated_class",
    ),
    (
        CLS_001,
        0,
        (
            "An anonymous class is not judged, however many methods it "
            "has."
        ),
        "anonymous_not_judged",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        "A file of kind application is judged, and `main` is counted.",
        FIFTEEN,
        "application_kind",
    ),
    (
        CLS_001,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        SIXTEEN,
    ),
    (
        CLS_001,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        SIXTEEN,
    ),
]
