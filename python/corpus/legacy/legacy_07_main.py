#!/usr/bin/env python3
# python-kind: script
"""Print the arguments."""

import sys


def main():
    for arg in sys.argv[1:]:
        print("arg: %s" % arg)


if __name__ == "__main__":
    main()
