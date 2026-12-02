# python-kind: library
"""Run the checker: python3 -m composecheck COMMAND ..."""

from __future__ import annotations

import sys

from composecheck.cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
