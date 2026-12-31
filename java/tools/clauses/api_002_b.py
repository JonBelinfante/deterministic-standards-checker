# python-kind: library
"""The clauses of API-002, part 2.

The rule text, the readings and the notes are in the first part of
the clauses of the rule, `api_002.py`. This part holds the clauses on a
method or constructor that itself converts between the old types and
`java.time`, by a call of `toInstant` or `toZonedDateTime` on any
receiver, or of `Date.from` or `GregorianCalendar.from` (JDK names). A
use in its signature or its body is not judged. A lambda in it belongs
to it, and a method of a local or an anonymous class is a method of its
own. A method reference is not a call, as for API-006 and API-007.

Jon's reading of 30 December 2026: a call of `toInstant()` or
`toZonedDateTime()` with no receiver converts too.
"""

__all__ = ["CLAUSES"]

API_002 = "API-002"
TO_INSTANT = "converts_to_instant"
FROM_CALLS = "converts_from"
BESIDE = "beside_converting_method"

CLAUSES = [
    (
        API_002,
        0,
        (
            "A use in the signature or the body of a method that calls "
            "`toInstant`, on any receiver, is not judged; a field, and a "
            "method beside it that does not convert, are."
        ),
        TO_INSTANT,
        BESIDE,
    ),
    (
        API_002,
        0,
        "A use in a method that calls `toZonedDateTime` is not judged.",
        "converts_to_zoned",
        BESIDE,
    ),
    (
        API_002,
        0,
        (
            "A call of `toInstant()` with no receiver converts too: a use "
            "in the method is not judged."
        ),
        "converts_no_receiver",
        BESIDE,
    ),
    (
        API_002,
        0,
        "The return type of a method that converts is not judged.",
        "converts_return_type",
        "return_type",
    ),
    (
        API_002,
        0,
        (
            "A use in a nested block of a method that converts, here in "
            "an `if`, is not judged."
        ),
        "converts_nested_use",
        BESIDE,
    ),
    (
        API_002,
        0,
        (
            "A use in a method that calls `Date.from` or "
            "`GregorianCalendar.from`, in full too, is not judged; "
            "`Date.from` in a field is."
        ),
        FROM_CALLS,
        "qualified_from_call",
    ),
    (
        API_002,
        0,
        (
            "The `from` is that of the JDK `Date` or `GregorianCalendar`: "
            "a `Date.from` of another package, `LocalDate.from`, "
            "`Calendar.from` and a `getInstant` do not exempt."
        ),
        FROM_CALLS,
        "from_other_types",
    ),
    (
        API_002,
        0,
        "A use in a constructor that converts is not judged.",
        "converting_constructor",
        BESIDE,
    ),
    (
        API_002,
        0,
        (
            "An initialiser that converts is not a method or a "
            "constructor: a use in it is judged."
        ),
        TO_INSTANT,
        "converting_initialiser",
    ),
    (
        API_002,
        0,
        (
            "A lambda belongs to the method it is in, for the use and for "
            "the conversion; a method of a local or an anonymous class "
            "does not, so a use in one is judged."
        ),
        "converting_lambda",
        "outer_method_converts",
    ),
    (
        API_002,
        0,
        (
            "A method of an anonymous class that converts is exempt "
            "itself, and does not exempt the method around it."
        ),
        "converting_anonymous",
        "inner_method_converts",
    ),
    (
        API_002,
        0,
        (
            "A method of a local class that converts does not exempt the "
            "method around it."
        ),
        "converting_anonymous",
        "local_class_converts",
    ),
    (
        API_002,
        0,
        (
            "A use in a field is judged, in a local class inside a method "
            "that converts too; the method's own use is not."
        ),
        TO_INSTANT,
        "local_class_field",
    ),
    (
        API_002,
        0,
        (
            "A use in a field of an anonymous class inside a method that "
            "converts is judged; the method's own use is not."
        ),
        TO_INSTANT,
        "anonymous_class_field",
    ),
    (
        API_002,
        0,
        (
            "A constructor reference in full, `java.util.Date::new`, is a "
            "use, at `java`, and does not convert."
        ),
        TO_INSTANT,
        "qualified_constructor_reference",
    ),
    (
        API_002,
        0,
        (
            "A method reference, `Date::toInstant`, is a use and is not a "
            "call: the method is judged."
        ),
        TO_INSTANT,
        "to_instant_reference",
    ),
    (
        API_002,
        0,
        (
            "A root that is a call, `java.util().Calendar.getInstance()`, "
            "is not a use, in a method that does not convert."
        ),
        "call_on_call_get_instance",
        "qualified_get_instance",
    ),
    (
        API_002,
        0,
        (
            "A use in no type at all, in the annotation of the package "
            "line of a `package-info.java`, is judged, at `java`."
        ),
        "java_time_types",
        "package_annotation",
    ),
]
