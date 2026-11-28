"""Write the rule tables of the standard document from dockerfilecheck/data/rules.json.

Only the regions between `<!-- rules:begin ID -->` and `<!-- rules:end ID -->` are rewritten; all other text is left as
written. It is an error for a marker to be unclosed, repeated or unknown, or for a table of rules to have no marker, so no
rule can be left out of the document (PRD AC5).

Usage:  python3 -B -m tools.standard_docs [--check] [DOCUMENT]     (default docs/dockerfile-standard.md)

Run from docker/. This is the Compose checker's own copy of the pattern (docs/decisions/001-independent-of-bash.md).
"""
import sys

from dockerfilecheck.catalogue import ID_PREFIX, Catalogue

BEGIN, END, CLOSE = "<!-- rules:begin ", "<!-- rules:end ", " -->"
HEADER = "| ID | Rule | Why | How to fix | Principle |"
RULER = "|---|---|---|---|---|"


def marker(line: str, prefix: str):
    if line.startswith(prefix) and line.endswith(CLOSE):
        return line[len(prefix):-len(CLOSE)]
    return None


def table(rules) -> list[str]:
    rows = [HEADER, RULER]
    for r in rules:
        cells = [r.id.replace(ID_PREFIX, "", 1), r.text, r.why, r.fix, ", ".join(r.principles)]
        rows.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return rows


def render(document: str, catalogue: Catalogue) -> str:
    by_table = {}
    for rule in catalogue.rules:
        by_table.setdefault(rule.table, []).append(rule)
    lines, out, done, i = document.split("\n"), [], set(), 0
    while i < len(lines):
        line = lines[i]
        name = marker(line, BEGIN)
        if name is None:
            _reject_stray_end(lines, i)
            out.append(line)
            i += 1
        elif name not in by_table:  # not built yet: keep the hand-written table as it is
            end = _table_end(lines, i, name)
            out += lines[i:end + 1]
            i = end + 1
        else:
            if name in done:
                raise ValueError(f"line {i + 1}: table {name} appears twice")
            done.add(name)
            end = _table_end(lines, i, name)
            out += [line] + table(by_table[name]) + [lines[end]]
            i = end + 1
    missing = sorted(set(by_table) - done)
    if missing:
        raise ValueError(f"tables with rules but no marker in the document: {missing}")
    return "\n".join(out)


def _reject_stray_end(lines: list, i: int) -> None:
    if marker(lines[i], END) is not None:
        raise ValueError(f"line {i + 1}: end marker without a begin marker")


def _table_end(lines: list, i: int, name: str) -> int:
    """The line of the end marker of the table whose begin marker is on line `i`."""
    end = next((k for k in range(i + 1, len(lines)) if marker(lines[k], END) == name), None)
    if end is None:
        raise ValueError(f"line {i + 1}: table {name} is never closed")
    return end


def unbuilt(document: str, catalogue: Catalogue) -> list[str]:
    """The tables of the document that no rule of the catalogue belongs to yet."""
    built = {rule.table for rule in catalogue.rules}
    names = [marker(line, BEGIN) for line in document.split("\n")]
    return [name for name in names if name is not None and name not in built]


def main(argv: list[str]) -> int:
    check = "--check" in argv
    paths = [a for a in argv if not a.startswith("--")]
    path = paths[0] if paths else "docs/dockerfile-standard.md"
    with open(path, encoding="utf-8") as f:
        current = f.read()
    generated = render(current, Catalogue.load())
    if generated == current:
        return 0
    if check:
        print(f"{path} is out of date; run python3 -B -m tools.standard_docs", file=sys.stderr)
        return 1
    with open(path, "w", encoding="utf-8") as f:
        f.write(generated)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
