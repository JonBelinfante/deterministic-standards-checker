# python-kind: library
"""Clauses for SEC, HLTH, LABEL, ENV, MODE and MISC, part 2."""

__all__ = ["CLAUSES"]

MODE_001 = "MODE-001"
MISC_002 = "MISC-002"
MISC_003 = "MISC-003"
EXPOSE_8080 = "expose-8080"

CLAUSES = [
    (
        MODE_001, 0,
        "Any mode with the world-write bit, with options before it",
        "chmod-recursive-644",
        "chmod-666",
    ),
    (
        MODE_001, 0,
        "A mode that removes world-write is fine; ugo+rwx adds it",
        "chmod-removes-world-write",
        "chmod-ugo-plus-rwx",
    ),
    (
        MODE_001, 0,
        "COPY --chmod with a world-write bit",
        "copy-chmod-755",
        "copy-chmod-777",
    ),
    (
        MODE_001, 0,
        "ADD --chmod with a world-write bit",
        "copy-chmod-755",
        "add-chmod-o-plus-w",
    ),
    (
        MODE_001, 0,
        "The exec form of RUN is judged",
        "chmod-755",
        "chmod-exec-form",
    ),
    (
        "MISC-001", 0,
        "WORKDIR is an absolute path",
        "absolute-workdir",
        "relative-workdir",
    ),
    (
        "MISC-001", 0,
        "A variable may hold an absolute path; ./app is relative",
        "variable-workdir",
        "dot-workdir",
    ),
    (
        MISC_002, 0,
        "A relative COPY destination comes after a WORKDIR",
        "workdir-then-copy",
        "copy-before-workdir",
    ),
    (
        MISC_002, 0,
        "An absolute destination needs none",
        "absolute-destination",
        "no-workdir",
    ),
    (
        MISC_002, 0,
        "A WORKDIR of the stage it is built from counts",
        "base-stage-workdir",
        "workdir-in-another-stage",
    ),
    (
        MISC_002, 0,
        "ADD is judged as COPY is; a variable destination is not relative",
        "variable-destination",
        "add-before-workdir",
    ),
    (
        MISC_003, 0,
        "No EXPOSE of 22",
        EXPOSE_8080,
        "expose-22",
    ),
    (
        MISC_003, 0,
        "No EXPOSE of 23 among other ports",
        "expose-2222",
        "expose-23",
    ),
    (
        MISC_003, 0,
        "No EXPOSE of 3389 (with a protocol)",
        EXPOSE_8080,
        "expose-3389",
    ),
    (
        MISC_003, 0,
        "A protocol suffix does not hide the port",
        EXPOSE_8080,
        "expose-22-tcp",
    ),
    (
        MISC_003, 0,
        "A range that holds an administration port",
        "expose-range-outside",
        "expose-range-with-22",
    ),
]
