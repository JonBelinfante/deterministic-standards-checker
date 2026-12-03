#!/usr/bin/env python3
# python-kind: script
"""Run the checker as `python3 -m bashcheck`.

Usage:
    python3 -m bashcheck COMMAND ...

Exit codes:
    0  every file conforms.
    1  a file does not conform.
    2  a usage or input error.
    3  the checker did not run.
"""

import sys

from bashcheck.cli import main as run_command_line


def main() -> int:
    """Run the command line on the arguments of the process.

    Returns:
        The exit code of the run.
    """
    return run_command_line()


if __name__ == "__main__":
    sys.exit(main())
