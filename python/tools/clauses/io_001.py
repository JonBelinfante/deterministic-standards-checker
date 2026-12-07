# python-kind: library
"""The clauses of IO-001, one for each statement."""

__all__ = ["CLAUSES"]

IO_001 = "IO-001"
OPEN_WITH_AN_ENCODING = "open_with_an_encoding"
OPEN_WITH_NO_ENCODING = "open_with_no_encoding"
PATH_OPEN_WITH_NO_ENCODING = "path_open_with_no_encoding"

CLAUSES = [
    (
        IO_001,
        0,
        "`open` with an encoding is allowed.",
        OPEN_WITH_AN_ENCODING,
        OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "`open` in binary mode is allowed.",
        "open_in_binary",
        OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "`open` in binary mode by keyword is allowed.",
        "open_in_binary_by_keyword",
        "open_for_writing",
    ),
    (
        IO_001,
        0,
        "`open` with a positional encoding is allowed.",
        "open_with_a_positional_encoding",
        "open_for_reading",
    ),
    (
        IO_001,
        0,
        "`read_text` with an encoding is allowed.",
        "read_text_with_an_encoding",
        "read_text_with_no_encoding",
    ),
    (
        IO_001,
        0,
        "`write_text` with a positional encoding is allowed.",
        "write_text_with_a_positional_encoding",
        "write_text_with_no_encoding",
    ),
    (
        IO_001,
        0,
        "`Path.open` in binary mode is allowed.",
        "path_open_in_binary",
        "path_open_for_writing",
    ),
    (
        IO_001,
        0,
        "`Path.open` with a positional encoding is allowed.",
        "path_open_with_a_positional_encoding",
        PATH_OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "Keywords that are passed on are allowed.",
        "hidden_keywords",
        OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "Arguments that are passed on are allowed.",
        "hidden_arguments",
        OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "An `open` method of another name is allowed.",
        "a_method_of_another_name",
        PATH_OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "`os.open` is allowed.",
        "os_open",
        OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "`open` with no encoding fails.",
        OPEN_WITH_AN_ENCODING,
        OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "`open` for reading with no encoding fails.",
        OPEN_WITH_AN_ENCODING,
        "open_for_reading",
    ),
    (
        IO_001,
        0,
        "`open` for writing with no encoding fails.",
        OPEN_WITH_AN_ENCODING,
        "open_for_writing",
    ),
    (
        IO_001,
        0,
        "`open` with a mode that is not a literal fails.",
        OPEN_WITH_AN_ENCODING,
        "open_with_a_mode_that_is_not_literal",
    ),
    (
        IO_001,
        0,
        "`read_text` with no encoding fails.",
        OPEN_WITH_AN_ENCODING,
        "read_text_with_no_encoding",
    ),
    (
        IO_001,
        0,
        "`write_text` with no encoding fails.",
        OPEN_WITH_AN_ENCODING,
        "write_text_with_no_encoding",
    ),
    (
        IO_001,
        0,
        "`Path.open` with no encoding fails.",
        OPEN_WITH_AN_ENCODING,
        PATH_OPEN_WITH_NO_ENCODING,
    ),
    (
        IO_001,
        0,
        "`Path.open` for writing fails.",
        OPEN_WITH_AN_ENCODING,
        "path_open_for_writing",
    ),
    (
        IO_001,
        0,
        "`io.open` with no encoding fails.",
        OPEN_WITH_AN_ENCODING,
        "io_open",
    ),
    (
        IO_001,
        0,
        "`open` of an attribute path fails.",
        OPEN_WITH_AN_ENCODING,
        "an_attribute_path",
    ),
    (
        IO_001,
        0,
        "`open` of a `pathlib.Path` fails.",
        OPEN_WITH_AN_ENCODING,
        "a_pathlib_path",
    ),
]
