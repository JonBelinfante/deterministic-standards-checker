#!/usr/bin/env python3
# python-kind: script
"""Run the survey from the command line (Repository decision 007).

Usage:
    python3.12 -B -m survey python --root DIR [--context PATH]...
        [--entry NAME]... [--min-lines N] [--min-nodes N]
        [--json FILE] [--markdown FILE] [--title TEXT] PATH...
    python3.12 -B -m survey history --repo DIR --before REV --after REV
        [--context PATH]... [--entry NAME]... [--json FILE]
        [--markdown FILE] [--title TEXT] PATH...

Exit codes:
    0  the survey ran. A survey has no verdict.
    2  a usage error.
"""

import sys

from survey import cli


def main() -> int:
    """Run the command line on the arguments of the process.

    Returns:
        The exit code of the run.
    """
    return cli.main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
