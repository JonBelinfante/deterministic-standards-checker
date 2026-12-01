#!/usr/bin/env python3
# python-kind: script
"""Record one of the baselines that the tests compare with.

Usage:
    python3.12 -B -m tools.record digest
    python3.12 -B -m tools.record own-standard

The `digest` baseline holds the hash of the syntax facts of each file in
testdata/syntax. The `own-standard` baseline holds the count of findings
of the checker on its own code. Read the difference before committing
it.

Exit codes:
    0  the baseline is written.
    2  the name is not one of the two.
"""

import sys

from tests import own_standard, syntax_facts

EXIT_OK = 0
EXIT_USAGE = 2


def main() -> int:
    """Write the baseline that the command line names.

    Returns:
        The exit code.
    """
    names = sys.argv[1:]
    if names == ["digest"]:
        print(f"{syntax_facts.record()} files recorded")
    elif names == ["own-standard"]:
        own_standard.record()
    else:
        print("usage: record digest | own-standard", file=sys.stderr)
        return EXIT_USAGE
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
