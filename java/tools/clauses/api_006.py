# python-kind: library
"""The clauses of API-006, one for each statement.

A call of a method named `setAccessible` or `trySetAccessible`, on any
receiver and with any arguments, is a finding, at the first token of the
call: the first token of the receiver, or the name of the method when
there is no receiver (the standard's table has no row for API-006: the
default of the first token of the expression applies). The count is the
default, once for each fault: each call is a finding. The rule applies
to the kinds application and library only: a file of kind test, and a
file with no valid kind line, are not judged.

A call in a method or constructor that itself calls
`getRecordComponents()` is not judged. A lambda in it belongs to it; a
method of a local or an anonymous class is a method of its own; an
initialiser is neither a method nor a constructor. A call in a field
initialiser or an initialiser block of a local or an anonymous class is
judged, even inside such a method. Only a call with no arguments exempts
(Jon's reading of 30 December 2026).

Open points, not sampled: none.
"""

__all__ = ["CLAUSES"]

API_006 = "API-006"
PUBLIC_API = "public_api"
SET_ACCESSIBLE = "set_accessible"
NOT_PARSED = "not_parsed"
RECORD_COMPONENTS = "record_components"

CLAUSES = [
    (
        API_006,
        0,
        (
            "`field.setAccessible(true)` fails, at the first token of "
            "the receiver."
        ),
        PUBLIC_API,
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        "`field.trySetAccessible()` fails.",
        PUBLIC_API,
        "try_set_accessible",
    ),
    (
        API_006,
        0,
        "The argument does not matter: `setAccessible(false)` fails.",
        PUBLIC_API,
        "set_accessible_false",
    ),
    (
        API_006,
        0,
        (
            "The static form on an array, "
            "`AccessibleObject.setAccessible(fields, true)`, fails, at "
            "`AccessibleObject`."
        ),
        PUBLIC_API,
        "static_array_form",
    ),
    (
        API_006,
        0,
        "A call with no receiver, `setAccessible(true)`, fails, at the name.",
        PUBLIC_API,
        "unqualified_call",
    ),
    (
        API_006,
        0,
        "A call through `super` fails, at the `super`.",
        PUBLIC_API,
        "super_call",
    ),
    (
        API_006,
        0,
        (
            "A call on a chained receiver is reported at the first "
            "token of the receiver."
        ),
        PUBLIC_API,
        "chained_receiver",
    ),
    (
        API_006,
        0,
        (
            "Once for each fault: a `setAccessible` call and a "
            "`trySetAccessible` call are two findings."
        ),
        PUBLIC_API,
        "two_findings",
    ),
    (
        API_006,
        0,
        "A file of kind library is judged.",
        PUBLIC_API,
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        "A file of kind application is judged.",
        PUBLIC_API,
        "application_kind",
    ),
    (
        API_006,
        0,
        "A file of kind test is not judged.",
        "test_kind_not_judged",
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        (
            "A file with no valid kind line is judged only by the "
            "rules for every kind, so not by this one."
        ),
        "no_kind_line",
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        (
            "The declaration of a method named `setAccessible` or "
            "`trySetAccessible` is not a call."
        ),
        "declaration_not_call",
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        (
            "A method reference, `Field::trySetAccessible`, is not a "
            "call."
        ),
        "method_reference",
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        (
            "Methods with a similar name, such as `setAccessibility`, "
            "`setAccess`, `trySetAccess`, `isAccessible` and "
            "`setAccessibleName`, are not judged."
        ),
        "similar_names",
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        (
            "The text of a call in a comment or in a string literal is "
            "not a call."
        ),
        "comment_and_string",
        SET_ACCESSIBLE,
    ),
    (
        API_006,
        0,
        (
            "A call in a method or constructor that itself calls "
            "`getRecordComponents()` is not judged; one in another method "
            "of the same class is."
        ),
        RECORD_COMPONENTS,
        "record_components_other_method",
    ),
    (
        API_006,
        0,
        (
            "The method must call `getRecordComponents()`: `isRecord()`, "
            "`getComponentType()` and `getDeclaredFields()` do not exempt."
        ),
        RECORD_COMPONENTS,
        "similar_component_calls",
    ),
    (
        API_006,
        0,
        (
            "The call has no arguments: a method that calls "
            "`getRecordComponents(type)` is not exempt."
        ),
        RECORD_COMPONENTS,
        "record_components_argument",
    ),
    (
        API_006,
        0,
        (
            "A call of `getRecordComponents()` with no receiver exempts "
            "too; another call with no receiver, `helper()`, does not."
        ),
        "record_components_unqualified",
        "other_unqualified_call",
    ),
    (
        API_006,
        0,
        (
            "A `setAccessible` call in a method of a local class is not "
            "exempt by the `getRecordComponents()` of the method around "
            "it."
        ),
        RECORD_COMPONENTS,
        "record_components_local_class",
    ),
    (
        API_006,
        0,
        (
            "A call in a field initialiser of a local class is judged, "
            "inside a method that calls `getRecordComponents()` too."
        ),
        RECORD_COMPONENTS,
        "local_class_field_call",
    ),
    (
        API_006,
        0,
        (
            "A call in a nested block belongs to the method, and is "
            "exempt with it; a `getRecordComponents()` in a method of a "
            "local class does not exempt the method around it."
        ),
        "record_components_nested_block",
        "local_class_reads_components",
    ),
    (
        API_006,
        0,
        (
            "The default value of an annotation element belongs to that "
            "method, and a `getRecordComponents()` in it exempts; a call "
            "in the annotation of a package line is in no method, and is "
            "judged."
        ),
        "annotation_default",
        "package_annotation",
    ),
    (
        API_006,
        0,
        (
            "A call in a field initialiser of an anonymous class is "
            "judged, inside a method that calls `getRecordComponents()` "
            "too."
        ),
        RECORD_COMPONENTS,
        "anonymous_class_field_call",
    ),
    (
        API_006,
        0,
        (
            "A call in an initialiser block of a local or an anonymous "
            "class is judged, inside a method that calls "
            "`getRecordComponents()` too."
        ),
        RECORD_COMPONENTS,
        "inner_initialiser_blocks",
    ),
    (
        API_006,
        0,
        (
            "An initialiser that calls `getRecordComponents()` is not a "
            "method or a constructor: a call in it is judged."
        ),
        RECORD_COMPONENTS,
        "record_components_initialiser",
    ),
    (
        API_006,
        0,
        (
            "A lambda belongs to the method it is in, for either call; a "
            "method of a local or an anonymous class does not, so the "
            "`getRecordComponents()` of the method around it does not "
            "exempt it."
        ),
        "record_components_lambda",
        "record_components_outer_calls",
    ),
    (
        API_006,
        0,
        (
            "A method of an anonymous class that calls "
            "`getRecordComponents()` is exempt itself, and does not "
            "exempt the method around it."
        ),
        "record_components_anonymous",
        "record_components_inner_calls",
    ),
    (
        API_006,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        SET_ACCESSIBLE,
    ),
]
