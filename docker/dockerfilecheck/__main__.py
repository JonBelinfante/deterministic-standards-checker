#!/usr/bin/env python3
# python-kind: script
"""Run the checker from the command line.

Usage:
    python3 -m dockerfilecheck check --root DIR [--format text|json]
        FILE...
    python3 -m dockerfilecheck rules
    python3 -m dockerfilecheck explain RULE
    python3 -m dockerfilecheck version

Exit codes:
    0  every file conforms.
    1  a file does not conform.
    2  a usage or input error.
    3  the checker did not run.
"""

import sys

from dockerfilecheck import cli


def main() -> int:
    """Run the command line on the arguments of the process.

    Returns:
        The exit code of the run.
    """
    return cli.main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
