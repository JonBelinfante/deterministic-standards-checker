"""Run the checker: python3 -m dockerfilecheck COMMAND ..."""
import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
