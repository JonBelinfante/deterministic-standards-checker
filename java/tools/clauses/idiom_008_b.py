# python-kind: library
"""The clauses of IDIOM-008, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `idiom_008.py`. This part holds the clauses on
the access of the constructor: a `public` class whose constructor is
`private` is not judged.
"""

__all__ = ["CLAUSES"]

IDIOM_008 = "IDIOM-008"
PRIVATE_CONSTRUCTOR = "public_private_constructor"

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
]
