# python-kind: library
"""The clauses of IDIOM-008, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `idiom_008.py`. This part holds the clauses on
the access of the constructor (a `public` class whose constructor is
`private` is not judged), and more on the body of the constructor and of
the accessor in a class with one field.
"""

__all__ = ["CLAUSES"]

IDIOM_008 = "IDIOM-008"
PRIVATE_CONSTRUCTOR = "public_private_constructor"
ONE_FIELD = "one_field"

CLAUSES = [
    (
        IDIOM_008,
        0,
        (
            "A `public` class whose constructor is `private` is not "
            "judged; one whose constructor has no access modifier fails."
        ),
        PRIVATE_CONSTRUCTOR,
        "public_package_constructor",
    ),
    (
        IDIOM_008,
        0,
        "A `public` class whose constructor is `protected` fails.",
        PRIVATE_CONSTRUCTOR,
        "public_protected_constructor",
    ),
    (
        IDIOM_008,
        0,
        (
            "The class must be `public`: a class with no access modifier "
            "and a `private` constructor fails."
        ),
        PRIVATE_CONSTRUCTOR,
        "package_class_private_constructor",
    ),
    (
        IDIOM_008,
        0,
        (
            "A nested `public` class with a `private` constructor is not "
            "judged; a nested `protected` or `private` one fails."
        ),
        "nested_public_private_constructor",
        "nested_classes_private_constructor",
    ),
    (
        IDIOM_008,
        0,
        (
            "With one field, a constructor whose one statement is an `if` "
            "is not only the assignment, and the class passes."
        ),
        "constructor_if_only",
        ONE_FIELD,
    ),
    (
        IDIOM_008,
        0,
        (
            "With one field, a constructor whose one statement is a call, "
            "`init(count);`, assigns nothing, and the class passes."
        ),
        "constructor_call_only",
        ONE_FIELD,
    ),
    (
        IDIOM_008,
        0,
        (
            "A method named like the field with an empty body does not "
            "return it, and the class passes."
        ),
        "accessor_empty_body",
        ONE_FIELD,
    ),
    (
        IDIOM_008,
        0,
        (
            "An accessor body is the one `return`: a body with a "
            "statement after it is not an accessor, and the class passes."
        ),
        "accessor_statement_after",
        ONE_FIELD,
    ),
]
