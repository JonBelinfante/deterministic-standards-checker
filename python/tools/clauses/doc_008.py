# python-kind: library
"""The clauses of DOC-008, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "DOC-008",
        0,
        "A class lists the attributes that `__init__` sets.",
        "attributes_listed",
        "no_attributes_section",
    ),
    (
        "DOC-008",
        0,
        "Every attribute is listed.",
        "attributes_listed",
        "an_attribute_is_missing",
    ),
    (
        "DOC-008",
        0,
        "A class with no docstring has no section.",
        "attributes_listed",
        "no_docstring",
    ),
    (
        "DOC-008",
        0,
        "An annotated attribute is listed.",
        "attributes_listed",
        "an_annotated_attribute",
    ),
    (
        "DOC-008",
        0,
        "A changed attribute is listed.",
        "attributes_listed",
        "a_changed_attribute",
    ),
    (
        "DOC-008",
        0,
        "Only an `Attributes:` section counts.",
        "attributes_listed",
        "another_section_does_not_count",
    ),
    (
        "DOC-008",
        0,
        "A nested class is judged.",
        "attributes_listed",
        "a_nested_class",
    ),
    (
        "DOC-008",
        0,
        "A private attribute is not listed.",
        "private_attributes_are_not_listed",
        "no_attributes_section",
    ),
    (
        "DOC-008",
        0,
        "A class with no `__init__` has nothing to list.",
        "no_init",
        "no_attributes_section",
    ),
    (
        "DOC-008",
        0,
        "A name that is not on `self` is not an attribute.",
        "no_attributes_set",
        "no_attributes_section",
    ),
    (
        "DOC-008",
        0,
        "An attribute of another object is not judged.",
        "an_attribute_of_another_object",
        "no_attributes_section",
    ),
    (
        "DOC-008",
        0,
        "An attribute set outside `__init__` is not judged.",
        "an_attribute_set_outside_init",
        "no_attributes_section",
    ),
    (
        "DOC-008",
        0,
        "A list with more than the attributes is allowed.",
        "more_than_the_attributes_is_listed",
        "no_attributes_section",
    ),
]
