# python-kind: script
"""Run the checker: `python3 -m pythoncheck COMMAND ...`."""

import sys

from pythoncheck import cli


def main() -> int:
    """Run the command line on the arguments of the process."""
    return cli.main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
