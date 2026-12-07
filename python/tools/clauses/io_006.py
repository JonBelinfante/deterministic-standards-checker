# python-kind: library
"""The clauses of IO-006, one for each statement."""

__all__ = ["CLAUSES"]

IO_006 = "IO-006"
A_PARAMETER = "a_parameter"
INPUT_WITH_NO_PROMPT = "input_with_no_prompt"

CLAUSES = [
    (
        IO_006,
        0,
        "A parameter is allowed.",
        A_PARAMETER,
        INPUT_WITH_NO_PROMPT,
    ),
    (
        IO_006,
        0,
        "The name `input` with no call is allowed.",
        "the_name_alone",
        INPUT_WITH_NO_PROMPT,
    ),
    (
        IO_006,
        0,
        "A method called `input` is allowed.",
        "a_method_called_input",
        INPUT_WITH_NO_PROMPT,
    ),
    (
        IO_006,
        0,
        "A script may call `input`.",
        "a_script",
        INPUT_WITH_NO_PROMPT,
    ),
    (
        IO_006,
        0,
        "A test may call `input`.",
        "a_test",
        INPUT_WITH_NO_PROMPT,
    ),
    (
        IO_006,
        0,
        "`input()` in a library fails.",
        A_PARAMETER,
        INPUT_WITH_NO_PROMPT,
    ),
    (
        IO_006,
        0,
        "`input` with a prompt fails.",
        A_PARAMETER,
        "input_with_a_prompt",
    ),
    (
        IO_006,
        0,
        "`input` that is assigned fails.",
        A_PARAMETER,
        "input_assigned",
    ),
]
