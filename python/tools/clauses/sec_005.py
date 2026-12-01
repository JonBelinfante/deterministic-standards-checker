# python-kind: library
"""The clauses of SEC-005, one for each statement."""

__all__ = ["CLAUSES"]

SEC_005 = "SEC-005"
SAFE_LOAD = "safe_load"
NO_LOADER = "no_loader"

CLAUSES = [
    (
        SEC_005,
        0,
        "`yaml.safe_load` is allowed.",
        SAFE_LOAD,
        NO_LOADER,
    ),
    (
        SEC_005,
        0,
        "`Loader=yaml.SafeLoader` is allowed.",
        "a_safe_loader",
        NO_LOADER,
    ),
    (
        SEC_005,
        0,
        "A positional `SafeLoader` is allowed.",
        "a_positional_safe_loader",
        "a_positional_full_loader",
    ),
    (
        SEC_005,
        0,
        "`CSafeLoader` is allowed.",
        "a_c_safe_loader",
        NO_LOADER,
    ),
    (
        SEC_005,
        0,
        "An imported `SafeLoader` is allowed.",
        "an_imported_safe_loader",
        NO_LOADER,
    ),
    (
        SEC_005,
        0,
        "A `load` of another name is allowed.",
        "another_load",
        NO_LOADER,
    ),
    (
        SEC_005,
        0,
        "`yaml.load` with no loader fails.",
        SAFE_LOAD,
        NO_LOADER,
    ),
    (
        SEC_005,
        0,
        "`yaml.Loader` fails.",
        SAFE_LOAD,
        "the_full_loader_class",
    ),
    (
        SEC_005,
        0,
        "`yaml.UnsafeLoader` fails.",
        SAFE_LOAD,
        "an_unsafe_loader",
    ),
    (
        SEC_005,
        0,
        "A positional `FullLoader` fails.",
        SAFE_LOAD,
        "a_positional_full_loader",
    ),
    (
        SEC_005,
        0,
        "An alias of `yaml` fails.",
        SAFE_LOAD,
        "an_alias",
    ),
    (
        SEC_005,
        0,
        "An imported `load` fails.",
        SAFE_LOAD,
        "an_imported_load",
    ),
]
