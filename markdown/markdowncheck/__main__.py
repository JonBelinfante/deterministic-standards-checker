#!/usr/bin/env python3
# python-kind: script
"""Run the checker from the command line.

Usage:
    python3 -m markdowncheck check --root DIR [--format text|json] \
        FILE...
    python3 -m markdowncheck rules
    python3 -m markdowncheck explain RULE
    python3 -m markdowncheck version

Exit codes:
    0  every file conforms.
    1  a file does not conform.
    2  a usage or input error.
    3  the checker did not run.
"""

import sys

from markdowncheck import cli


def main() -> int:
    """Run the command line on the arguments of the process.

    Standard output and standard error are set to UTF-8, whatever the
    locale, so that the bytes of the verdict do not depend on it
    (PRD section 10, AC1). A character UTF-8 cannot write, such as a
    lone surrogate in a file name, comes out as a backslash escape.

    Returns:
        The exit code of the run.
    """
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    return cli.main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
