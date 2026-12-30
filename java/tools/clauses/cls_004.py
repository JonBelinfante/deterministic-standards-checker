# python-kind: library
"""The clauses of CLS-004, one for each statement.

A type whose name has a last word of `Util`, `Utils`, `Helper`,
`Helpers` or `Misc` is a finding, at the name token of the type, once
for each type (the standard's table has the row for CLS-004). A word
starts at an upper-case letter, as in `OrderHelper` (the words `Order`
and `Helper`) and `IOUtils` (the words `I`, `O` and `Utils`, or `IO`
and `Utils`: the last word is `Utils` either way). Every type is
judged, an interface, an enum, a record, an annotation type, a nested
type and a local type included. The rule is judged in files of kind
application and library only.

Jon's readings (Q171): a digit or an underscore after the last word
does not hide it (`Util2`, `Util_`, `Helper_`, `Misc3`, `OrderHelper2`
fail); a name with no upper-case letter has no word and is not judged.

Open points, not sampled: `Order_Helper`; a name in capitals
(`OrderUTILS`); a type variable named `Helper`; an anonymous class,
which has no name.
"""

__all__ = ["CLAUSES"]

CLS_004 = "CLS-004"
JOB_NAMED = "job_named"
HELPER = "helper_class"
KINDS_JOB_NAMED = "kinds_job_named"
NOT_PARSED = "not_parsed"

CLAUSES = [
    (
        CLS_004,
        0,
        (
            "A class named for its job passes; one with the last word "
            "`Helper` fails, at the name token of the class."
        ),
        JOB_NAMED,
        HELPER,
    ),
    (
        CLS_004,
        0,
        "The last word `Util` fails.",
        JOB_NAMED,
        "util_class",
    ),
    (
        CLS_004,
        0,
        "The last word `Utils` fails.",
        JOB_NAMED,
        "utils_class",
    ),
    (
        CLS_004,
        0,
        "The last word `Helpers` fails.",
        JOB_NAMED,
        "helpers_class",
    ),
    (
        CLS_004,
        0,
        "The last word `Misc` fails.",
        JOB_NAMED,
        "misc_class",
    ),
    (
        CLS_004,
        0,
        "A name that is only the word `Helper` has it as its last word.",
        JOB_NAMED,
        "bare_helper",
    ),
    (
        CLS_004,
        0,
        (
            "An acronym before the word does not hide it: the last "
            "word of `IOUtils` is `Utils`."
        ),
        JOB_NAMED,
        "acronym_prefix",
    ),
    (
        CLS_004,
        0,
        "A listed word that is not the last word is not judged.",
        "helper_not_last",
        HELPER,
    ),
    (
        CLS_004,
        0,
        "A word that is close to a listed word, `Utility`, is not judged.",
        "utility_not_listed",
        HELPER,
    ),
    (
        CLS_004,
        0,
        (
            "A listed word that starts with a lower-case letter is not "
            "a word of its own: `Orderhelper` is one word."
        ),
        "lower_case_helper",
        HELPER,
    ),
    (
        CLS_004,
        0,
        (
            "Only the name of a type is judged: a field, a method and "
            "a local variable with such a name are not."
        ),
        "names_not_types",
        HELPER,
    ),
    (
        CLS_004,
        0,
        (
            "The use of a type with such a name that is declared "
            "elsewhere is not a declaration, and gives no finding."
        ),
        "used_type_not_declared",
        HELPER,
    ),
    (
        CLS_004,
        0,
        (
            "The constructor of a badly named class adds no finding of "
            "its own."
        ),
        JOB_NAMED,
        "constructor_not_counted",
    ),
    (
        CLS_004,
        0,
        "An interface is judged, at its name token.",
        KINDS_JOB_NAMED,
        "interface_helper",
    ),
    (
        CLS_004,
        0,
        "An enum is judged, at its name token.",
        KINDS_JOB_NAMED,
        "enum_helper",
    ),
    (
        CLS_004,
        0,
        "A record is judged, at its name token.",
        KINDS_JOB_NAMED,
        "record_helper",
    ),
    (
        CLS_004,
        0,
        "An annotation type is judged, at its name token.",
        KINDS_JOB_NAMED,
        "annotation_helper",
    ),
    (
        CLS_004,
        0,
        "A nested type is judged, at its own name token.",
        KINDS_JOB_NAMED,
        "nested_helper",
    ),
    (
        CLS_004,
        0,
        "A local class is judged, at its own name token.",
        KINDS_JOB_NAMED,
        "local_helper",
    ),
    (
        CLS_004,
        0,
        "A name with no upper-case letter has no word and is not judged.",
        "no_capital",
        HELPER,
    ),
    (
        CLS_004,
        0,
        "A digit after the word does not hide it: `Util2` fails.",
        JOB_NAMED,
        "util_digit",
    ),
    (
        CLS_004,
        0,
        "An underscore after the word does not hide it: `Util_` fails.",
        JOB_NAMED,
        "util_underscore",
    ),
    (
        CLS_004,
        0,
        "An underscore after the word `Helper` fails: `Helper_`.",
        JOB_NAMED,
        "helper_underscore",
    ),
    (
        CLS_004,
        0,
        "A digit after the word `Misc` fails: `Misc3`.",
        JOB_NAMED,
        "misc_digit",
    ),
    (
        CLS_004,
        0,
        (
            "A digit after the last word of a longer name fails: "
            "`OrderHelper2`."
        ),
        JOB_NAMED,
        "prefixed_helper_digit",
    ),
    (
        CLS_004,
        0,
        "Once per fault: each badly named type is a finding.",
        JOB_NAMED,
        "two_bad_types",
    ),
    (
        CLS_004,
        0,
        "A file of kind application is judged.",
        JOB_NAMED,
        "application_kind",
    ),
    (
        CLS_004,
        0,
        "A test is not judged.",
        "test_kind_not_judged",
        HELPER,
    ),
    (
        CLS_004,
        0,
        (
            "A file with no valid kind line is judged only by the rules "
            "for every kind, so not by this one."
        ),
        "no_kind_line",
        HELPER,
    ),
    (
        CLS_004,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        HELPER,
    ),
]
