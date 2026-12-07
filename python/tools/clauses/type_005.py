# python-kind: library
"""The clauses of TYPE-005, one for each statement."""

__all__ = ["CLAUSES"]

TYPE_005 = "TYPE-005"
TYPE_STATEMENTS = "type_statements"
A_BARE_TUPLE_ALIAS = "a_bare_tuple_alias"
TYPE_PARAMETERS = "type_parameters"

CLAUSES = [
    (
        TYPE_005,
        0,
        "A type alias statement is allowed.",
        TYPE_STATEMENTS,
        A_BARE_TUPLE_ALIAS,
    ),
    (
        TYPE_005,
        0,
        "An alias annotated `TypeAlias` is allowed.",
        "a_type_alias_annotation",
        A_BARE_TUPLE_ALIAS,
    ),
    (
        TYPE_005,
        0,
        "A bare assignment of a built-in generic fails.",
        TYPE_STATEMENTS,
        A_BARE_TUPLE_ALIAS,
    ),
    (
        TYPE_005,
        0,
        "A bare assignment of a list type fails.",
        TYPE_STATEMENTS,
        "a_bare_list_alias",
    ),
    (
        TYPE_005,
        0,
        "A bare assignment of a union of builtins fails.",
        TYPE_STATEMENTS,
        "a_bare_union_of_builtins",
    ),
    (
        TYPE_005,
        0,
        "A bare assignment of a type or `None` fails.",
        TYPE_STATEMENTS,
        "a_bare_optional",
    ),
    (
        TYPE_005,
        0,
        "A bare assignment of `Optional[X]` fails.",
        TYPE_STATEMENTS,
        "an_optional_alias",
    ),
    (
        TYPE_005,
        0,
        "A bare assignment of `Callable[...]` fails.",
        TYPE_STATEMENTS,
        "a_callable_alias",
    ),
    (
        TYPE_005,
        0,
        "A bare assignment of `Literal[...]` fails.",
        TYPE_STATEMENTS,
        "a_literal_alias",
    ),
    (
        TYPE_005,
        0,
        "A `TypeVar` call fails, since type parameters exist.",
        TYPE_PARAMETERS,
        "a_type_variable",
    ),
    (
        TYPE_005,
        0,
        "A `ParamSpec` call fails.",
        TYPE_PARAMETERS,
        "a_param_spec",
    ),
    (
        TYPE_005,
        0,
        "A `TypeVarTuple` call fails.",
        TYPE_PARAMETERS,
        "a_type_variable_tuple",
    ),
    (
        TYPE_005,
        0,
        "A dotted `typing.TypeVar` call fails.",
        TYPE_PARAMETERS,
        "a_dotted_type_variable",
    ),
    (
        TYPE_005,
        0,
        "A union of classes in Pascal case is a type.",
        TYPE_STATEMENTS,
        "a_union_of_classes",
    ),
    (
        TYPE_005,
        0,
        "Values, and a union of constants, are not types.",
        "ordinary_assignments",
        A_BARE_TUPLE_ALIAS,
    ),
]
