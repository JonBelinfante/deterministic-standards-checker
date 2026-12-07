# python-kind: library
"""The clauses of TYPE-004, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_004 = "TYPE-004"
BUILT_IN_FORMS = "built_in_forms"
LIST_FROM_TYPING = "list_from_typing"

CLAUSES = [
    (
        TYPE_004,
        0,
        "Built-in generics are allowed.",
        BUILT_IN_FORMS,
        LIST_FROM_TYPING,
    ),
    (
        TYPE_004,
        0,
        "`typing.List` fails.",
        BUILT_IN_FORMS,
        LIST_FROM_TYPING,
    ),
    (
        TYPE_004,
        0,
        "`typing.Dict` fails.",
        BUILT_IN_FORMS,
        "dict_from_typing",
    ),
    (
        TYPE_004,
        0,
        "`typing.Set` fails.",
        BUILT_IN_FORMS,
        "set_from_typing",
    ),
    (
        TYPE_004,
        0,
        "`typing.FrozenSet` fails.",
        BUILT_IN_FORMS,
        "frozenset_from_typing",
    ),
    (
        TYPE_004,
        0,
        "`typing.Tuple` fails.",
        BUILT_IN_FORMS,
        "tuple_from_typing",
    ),
    (
        TYPE_004,
        0,
        "`typing.Type` fails.",
        BUILT_IN_FORMS,
        "type_from_typing",
    ),
    (
        TYPE_004,
        0,
        "`typing.Text` fails.",
        BUILT_IN_FORMS,
        "text_from_typing",
    ),
    (
        TYPE_004,
        0,
        "`Optional[X]` fails.",
        BUILT_IN_FORMS,
        "optional",
    ),
    (
        TYPE_004,
        0,
        "`Union[X, Y]` fails.",
        BUILT_IN_FORMS,
        "union",
    ),
    (
        TYPE_004,
        0,
        "A dotted `typing.List` fails.",
        BUILT_IN_FORMS,
        "a_dotted_typing_name",
    ),
    (
        TYPE_004,
        0,
        "A return annotation is judged.",
        BUILT_IN_FORMS,
        "in_a_return",
    ),
    (
        TYPE_004,
        0,
        "A variable annotation is judged.",
        BUILT_IN_FORMS,
        "in_a_variable_annotation",
    ),
    (
        TYPE_004,
        0,
        "A type alias statement is judged.",
        BUILT_IN_FORMS,
        "in_a_type_alias_statement",
    ),
    (
        TYPE_004,
        0,
        "A `TypeAlias` value is judged.",
        BUILT_IN_FORMS,
        "in_a_type_alias_annotation",
    ),
    (
        TYPE_004,
        0,
        "A name inside a generic is judged.",
        BUILT_IN_FORMS,
        "inside_a_generic",
    ),
    (
        TYPE_004,
        0,
        "A typing name outside an annotation is not judged.",
        "typing_names_outside_annotations",
        LIST_FROM_TYPING,
    ),
    (
        TYPE_004,
        0,
        "Other typing names are allowed.",
        "other_typing_names",
        LIST_FROM_TYPING,
    ),
]
