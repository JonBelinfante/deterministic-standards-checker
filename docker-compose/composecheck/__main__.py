#!/usr/bin/env python3
# python-kind: script
"""Run the checker from the command line.

Usage:
    python3 -m composecheck check --root DIR [--env-file FILE]
        [--format text|json] FILE...
    python3 -m composecheck rules
    python3 -m composecheck explain RULE
    python3 -m composecheck version

Exit codes:
    0  every file conforms.
    1  a file does not conform.
    2  a usage or input error.
    3  the checker did not run.
"""

import sys

from composecheck import cli


def main() -> int:
    """Run the command line on the arguments of the process.

    Returns:
        The exit code of the run.
    """
    return cli.main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
