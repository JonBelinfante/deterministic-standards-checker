# python-kind: library
"""The clauses of DYN-007, one for each statement."""

__all__ = ["CLAUSES"]

DYN_007 = "DYN-007"
A_READ_OF_THE_PATH = "a_read_of_the_path"
A_PATH_APPEND = "a_path_append"
A_MODULE_ASSIGNMENT = "a_module_assignment"

CLAUSES = [
    (
        DYN_007,
        0,
        "A read of `sys.path` is allowed.",
        A_READ_OF_THE_PATH,
        A_PATH_APPEND,
    ),
    (
        DYN_007,
        0,
        "A read of `sys.argv` is allowed.",
        "argv",
        A_PATH_APPEND,
    ),
    (
        DYN_007,
        0,
        "A list called `path` is allowed.",
        "a_list_called_path",
        A_PATH_APPEND,
    ),
    (
        DYN_007,
        0,
        "A read of `sys.modules` is allowed.",
        "a_read_of_modules",
        A_MODULE_ASSIGNMENT,
    ),
    (
        DYN_007,
        0,
        "`sys.exit` is allowed.",
        "an_exit",
        A_PATH_APPEND,
    ),
    (
        DYN_007,
        0,
        "A read of an item of `sys.modules` is allowed.",
        "an_item_read",
        A_MODULE_ASSIGNMENT,
    ),
    (
        DYN_007,
        0,
        "`sys.path.append` fails.",
        A_READ_OF_THE_PATH,
        A_PATH_APPEND,
    ),
    (
        DYN_007,
        0,
        "`sys.path.insert` fails.",
        A_READ_OF_THE_PATH,
        "a_path_insert",
    ),
    (
        DYN_007,
        0,
        "An assignment to `sys.path` fails.",
        A_READ_OF_THE_PATH,
        "a_path_assignment",
    ),
    (
        DYN_007,
        0,
        "An augmented assignment to `sys.path` fails.",
        A_READ_OF_THE_PATH,
        "an_augmented_path",
    ),
    (
        DYN_007,
        0,
        "An assignment to `sys.modules` fails.",
        A_READ_OF_THE_PATH,
        A_MODULE_ASSIGNMENT,
    ),
    (
        DYN_007,
        0,
        "A delete from `sys.modules` fails.",
        A_READ_OF_THE_PATH,
        "a_module_delete",
    ),
    (
        DYN_007,
        0,
        "`sys.meta_path.append` fails.",
        A_READ_OF_THE_PATH,
        "a_meta_path_append",
    ),
    (
        DYN_007,
        0,
        "`sys._getframe` fails.",
        A_READ_OF_THE_PATH,
        "a_frame",
    ),
    (
        DYN_007,
        0,
        "An imported `path` fails.",
        A_READ_OF_THE_PATH,
        "an_imported_path",
    ),
    (
        DYN_007,
        0,
        "An alias of `sys` fails.",
        A_READ_OF_THE_PATH,
        "an_alias",
    ),
    (
        DYN_007,
        0,
        "An item of `sys.path` fails.",
        A_READ_OF_THE_PATH,
        "a_path_item",
    ),
]
