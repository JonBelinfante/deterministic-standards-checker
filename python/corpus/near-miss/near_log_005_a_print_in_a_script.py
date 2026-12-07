#!/usr/bin/env python3
# python-kind: script
"""Write a greeting.

Usage:
    greet.py

Exit codes:
    0  the greeting was written.
"""

import sys

EXIT_OK = 0


def main() -> int:
    """Write the greeting.

    Returns:
        The exit code.
    """
    print("hello")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
