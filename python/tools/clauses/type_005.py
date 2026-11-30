# python-kind: library
"""The clauses of TYPE-005, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "TYPE-005",
        0,
        "A type alias statement is allowed.",
        "type_statements",
        "a_bare_tuple_alias",
    ),
    (
        "TYPE-005",
        0,
        "An alias annotated `TypeAlias` is allowed.",
        "a_type_alias_annotation",
        "a_bare_tuple_alias",
    ),
    (
        "TYPE-005",
        0,
        "A bare assignment of a built-in generic fails.",
        "type_statements",
        "a_bare_tuple_alias",
    ),
    (
        "TYPE-005",
        0,
        "A bare assignment of a list type fails.",
        "type_statements",
        "a_bare_list_alias",
    ),
    (
        "TYPE-005",
        0,
        "A bare assignment of a union of builtins fails.",
        "type_statements",
        "a_bare_union_of_builtins",
    ),
    (
        "TYPE-005",
        0,
        "A bare assignment of a type or `None` fails.",
        "type_statements",
        "a_bare_optional",
    ),
    (
        "TYPE-005",
        0,
        "A bare assignment of `Optional[X]` fails.",
        "type_statements",
        "an_optional_alias",
    ),
    (
        "TYPE-005",
        0,
        "A bare assignment of `Callable[...]` fails.",
        "type_statements",
        "a_callable_alias",
    ),
    (
        "TYPE-005",
        0,
        "A bare assignment of `Literal[...]` fails.",
        "type_statements",
        "a_literal_alias",
    ),
    (
        "TYPE-005",
        0,
        "A `TypeVar` call fails, since type parameters exist.",
        "type_parameters",
        "a_type_variable",
    ),
    (
        "TYPE-005",
        0,
        "A `ParamSpec` call fails.",
        "type_parameters",
        "a_param_spec",
    ),
    (
        "TYPE-005",
        0,
        "A `TypeVarTuple` call fails.",
        "type_parameters",
        "a_type_variable_tuple",
    ),
    (
        "TYPE-005",
        0,
        "A dotted `typing.TypeVar` call fails.",
        "type_parameters",
        "a_dotted_type_variable",
    ),
    (
        "TYPE-005",
        0,
        "A union of classes in Pascal case is a type.",
        "type_statements",
        "a_union_of_classes",
    ),
    (
        "TYPE-005",
        0,
        "Values, and a union of constants, are not types.",
        "ordinary_assignments",
        "a_bare_tuple_alias",
    ),
]
