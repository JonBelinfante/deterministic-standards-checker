# python-kind: library
"""The clauses of SEC-007, one for each statement."""

__all__ = ["CLAUSES"]

SEC_007 = "SEC-007"
AN_ELEMENT = "an_element"
PARSE = "parse"

CLAUSES = [
    (
        SEC_007,
        0,
        "Building an element is allowed.",
        AN_ELEMENT,
        PARSE,
    ),
    (
        SEC_007,
        0,
        "Writing XML is allowed.",
        "tostring",
        PARSE,
    ),
    (
        SEC_007,
        0,
        "JSON is allowed.",
        "json",
        PARSE,
    ),
    (
        SEC_007,
        0,
        "Building a sub-element is allowed.",
        "a_sub_element",
        PARSE,
    ),
    (
        SEC_007,
        0,
        "A `parse` of another name is allowed.",
        "a_parse_of_another_name",
        PARSE,
    ),
    (
        SEC_007,
        0,
        "`parse` fails.",
        AN_ELEMENT,
        PARSE,
    ),
    (
        SEC_007,
        0,
        "`fromstring` fails.",
        AN_ELEMENT,
        "fromstring",
    ),
    (
        SEC_007,
        0,
        "`XML` fails.",
        AN_ELEMENT,
        "xml",
    ),
    (
        SEC_007,
        0,
        "`iterparse` fails.",
        AN_ELEMENT,
        "iterparse",
    ),
    (
        SEC_007,
        0,
        "`minidom.parseString` fails.",
        AN_ELEMENT,
        "minidom",
    ),
    (
        SEC_007,
        0,
        "`xml.sax.parse` fails.",
        AN_ELEMENT,
        "sax",
    ),
    (
        SEC_007,
        0,
        "An imported parser fails.",
        AN_ELEMENT,
        "an_imported_function",
    ),
]
