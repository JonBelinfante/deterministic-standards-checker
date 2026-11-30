# python-kind: library
"""The clauses of DOC-008, one for each statement."""

__all__ = ["CLAUSES"]

DOC_008 = "DOC-008"
ATTRIBUTES_LISTED = "attributes_listed"
NO_ATTRIBUTES_SECTION = "no_attributes_section"

CLAUSES = [
    (
        DOC_008,
        0,
        "A class lists the attributes that `__init__` sets.",
        ATTRIBUTES_LISTED,
        NO_ATTRIBUTES_SECTION,
    ),
    (
        DOC_008,
        0,
        "Every attribute is listed.",
        ATTRIBUTES_LISTED,
        "an_attribute_is_missing",
    ),
    (
        DOC_008,
        0,
        "A class with no docstring has no section.",
        ATTRIBUTES_LISTED,
        "no_docstring",
    ),
    (
        DOC_008,
        0,
        "An annotated attribute is listed.",
        ATTRIBUTES_LISTED,
        "an_annotated_attribute",
    ),
    (
        DOC_008,
        0,
        "A changed attribute is listed.",
        ATTRIBUTES_LISTED,
        "a_changed_attribute",
    ),
    (
        DOC_008,
        0,
        "Only an `Attributes:` section counts.",
        ATTRIBUTES_LISTED,
        "another_section_does_not_count",
    ),
    (
        DOC_008,
        0,
        "A nested class is judged.",
        ATTRIBUTES_LISTED,
        "a_nested_class",
    ),
    (
        DOC_008,
        0,
        "A private attribute is not listed.",
        "private_attributes_are_not_listed",
        NO_ATTRIBUTES_SECTION,
    ),
    (
        DOC_008,
        0,
        "A class with no `__init__` has nothing to list.",
        "no_init",
        NO_ATTRIBUTES_SECTION,
    ),
    (
        DOC_008,
        0,
        "A name that is not on `self` is not an attribute.",
        "no_attributes_set",
        NO_ATTRIBUTES_SECTION,
    ),
    (
        DOC_008,
        0,
        "An attribute of another object is not judged.",
        "an_attribute_of_another_object",
        NO_ATTRIBUTES_SECTION,
    ),
    (
        DOC_008,
        0,
        "An attribute set outside `__init__` is not judged.",
        "an_attribute_set_outside_init",
        NO_ATTRIBUTES_SECTION,
    ),
    (
        DOC_008,
        0,
        "A list with more than the attributes is allowed.",
        "more_than_the_attributes_is_listed",
        NO_ATTRIBUTES_SECTION,
    ),
]
