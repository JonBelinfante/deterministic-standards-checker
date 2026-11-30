# python-kind: library
"""The clauses of HDR-001, one for each statement."""

__all__ = ["CLAUSES"]

CLAUSES = [
    (
        "HDR-001",
        0,
        (
            "A script's first line is exactly `#!/usr/bin/env "
            "python3`."
        ),
        "script_with_the_shebang",
        "script_with_another_interpreter",
    ),
    (
        "HDR-001",
        0,
        "A script cannot name `python` and not `python3`.",
        "script_with_the_shebang",
        "script_with_env_python",
    ),
    (
        "HDR-001",
        0,
        "A script has a shebang.",
        "script_with_the_shebang",
        "script_with_no_shebang",
    ),
    (
        "HDR-001",
        0,
        "The shebang has nothing after it.",
        "script_with_the_shebang",
        "script_with_a_trailing_space",
    ),
    (
        "HDR-001",
        0,
        "A library has no shebang.",
        "library_without_one",
        "library_with_a_shebang",
    ),
    (
        "HDR-001",
        0,
        "A test has no shebang.",
        "test_without_one",
        "test_with_a_shebang",
    ),
    (
        "HDR-001",
        0,
        (
            "A file with no profile may have no shebang or the exact "
            "one."
        ),
        "no_profile_and_the_shebang",
        "no_profile_and_another_shebang",
    ),
    (
        "HDR-001",
        0,
        (
            "A file with no profile and no shebang is not judged "
            "further."
        ),
        "no_profile_and_no_shebang",
        "no_profile_and_another_shebang",
    ),
    (
        "HDR-001",
        0,
        (
            "Bytes that are not text are judged by LAY-001 and not "
            "here."
        ),
        "not_text",
        "script_with_no_shebang",
    ),
]
