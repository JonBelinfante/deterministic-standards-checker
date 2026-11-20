"""Replace exact text in a file, and refuse when the text is missing or ambiguous.

    python3 tools/edit_text.py FILE OLD NEW [--all]       one replacement
    python3 tools/edit_text.py FILE --json PAIRS.json     many: a JSON list of [old, new] pairs ("-" reads standard input)

OLD must appear exactly once unless --all is given. With several pairs, nothing is written unless every pair applies. Prints
how many replacements were made in each file. Exit 0 done, 1 refused (nothing written), 2 usage error.
"""
import argparse
import json
import sys


class Refused(Exception):
    """The edit was not made."""


def apply(text: str, pairs: list, replace_all: bool = False) -> tuple:
    """The new text and the number of replacements; raises Refused when a pair is missing or ambiguous."""
    count = 0
    for old, new in pairs:
        if old == "":
            raise Refused("OLD is empty")
        found = text.count(old)
        if found == 0:
            raise Refused(f"not found: {old[:70]!r}")
        if found > 1 and not replace_all:
            raise Refused(f"found {found} times (use --all, or add context): {old[:70]!r}")
        text = text.replace(old, new)
        count += found
    return text, count


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="edit_text", description=__doc__.split("\n")[0])
    parser.add_argument("file")
    parser.add_argument("old", nargs="?")
    parser.add_argument("new", nargs="?")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    if args.json:
        source = sys.stdin if args.json == "-" else open(args.json, encoding="utf-8")
        pairs = json.load(source)
    elif args.old is not None and args.new is not None:
        pairs = [[args.old, args.new]]
    else:
        parser.error("give OLD and NEW, or --json PAIRS")
    try:
        with open(args.file, encoding="utf-8", newline="") as f:
            text = f.read()
        text, count = apply(text, pairs, args.all)
    except (Refused, OSError) as problem:
        print(f"edit_text: {problem}", file=sys.stderr)
        return 1
    with open(args.file, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"{args.file}: {count} replacement(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
