#!/usr/bin/env python3
# python-kind: script
"""Fix the findings of the Markdown checker that have one right answer.

Usage:
    fix.py [--root DIR] FILE...

The files are checked with the bundled checker, the findings below are
fixed in place, and the check is run again, until nothing more changes.
The findings that need a decision are left alone and listed, grouped by
stage, as `check.py --plan` lists them.

What is fixed, and nothing else:
    FILE-001  the byte order mark is removed.
    FILE-002  CR LF and CR become LF.
    FILE-004  trailing spaces and tabs are removed, except on a line
              that may be a hard line break (two or more spaces, and a
              line after it), and the file ends with one LF.
    FILE-005  a run of blank lines becomes one blank line.
    BODY-005  a blank line is written before or after a table, when the
              table is not inside a list item or a block quote.
    BODY-006  a table row is written in the compact or the tight style.
    DIALECT-001  a one-line setext heading becomes an ATX heading.
    BODY-001  an unnamed fence is named `text`.
    BODY-002  a `*` or `+` bullet becomes `-`.
    BODY-004  a bare URL or email address becomes an autolink.

A file is changed only when it is a `.md` file inside the root, is valid
UTF-8, and the checker is the one that was built. Nothing is deleted
but what a fix names, and the same input always gives the same output.

The wrapper starts on Python 3.9 or later, like `check.py`.

Exit codes:
    0  every file conforms.
    1  a file does not conform.
    2  a usage or input error.
    3  the checker did not run, or its file is damaged.
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import re
import sys

import blank_lines
import check
import table_style

ENCODING = "utf-8"
NEWLINE = "\n"
BOM = "\ufeff"
MAX_PASSES = 20
SUFFIX = ".md"
LOCATION = "location"
LINE = "line"
COLUMN = "column"
LINE_END = "the line ends in a space or a tab"
EMAIL = re.compile(r"[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+")
EMAIL_END = ".-"
SPACE = " "
BLANK = SPACE + "\t"
BULLETS = "*+"
FENCE = re.compile(r"(`{3,}|~{3,})[ \t]*$")
UNDERLINE = re.compile(r" {0,3}(=+|-+)[ \t]*$")
URL = re.compile(r"[^\s<>]+")
URL_END = ".,;:!?'\""
HARD_BREAK = 2
BREAK_MARKS = 3
MAX_HEADING_INDENT = 3
LEVELS = {"=": 1, "-": 2}
USAGE = "usage: fix.py [--root DIR] FILE...\n"


class NoVerdictError(Exception):
    """The checker gave no verdict, so nothing more is fixed.

    Attributes:
        code: The exit code to give.
    """

    def __init__(self, code: int) -> None:
        super().__init__(code)
        self.code = code


def thematic(text: str) -> bool:
    """Say whether a line is a thematic break made of one bullet mark.

    Args:
        text: The line, with its indent removed.

    Returns:
        True for `* * *` and the like.
    """
    marks = text.replace(SPACE, "")
    return len(marks) >= BREAK_MARKS and len(set(marks)) == 1


def is_bullet(text: str, mark: str) -> bool:
    """Say whether a line, with its indent removed, is a bullet item.

    Args:
        text: The line, with its indent removed.
        mark: The bullet mark.

    Returns:
        True when the line opens with the mark and a space.
    """
    return text.startswith(mark + SPACE) and not thematic(text)


def bullet_step(lines: list[str], number: int, indent: int,
                mark: str) -> int | None:
    """Change one line of a list, when it is one of its bullets.

    Args:
        lines: The lines of the file, changed in place.
        number: The index of the line, from 0.
        indent: The indent of the bullets.
        mark: The mark that is being replaced.

    Returns:
        1 when the line was changed, 0 when it belongs to the list but
        is not a bullet of it, and None when the list has ended.
    """
    text = lines[number]
    if not text.strip(BLANK):
        return 0
    shown = len(text) - len(text.lstrip(BLANK))
    if shown < indent or (shown == indent
                          and not is_bullet(text[indent:], mark)):
        return None
    if shown > indent:
        return 0
    lines[number] = text[:indent] + "-" + text[indent + 1:]
    return 1


def fix_bullets(lines: list[str], line: int, column: int) -> int:
    """Write `-` for the bullets of the list that a finding names.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the finding, from 1.
        column: The column of the item, from 1.

    Returns:
        The number of lines changed.
    """
    indent = column - 1
    mark = lines[line - 1][indent:indent + 1]
    if mark not in BULLETS or not is_bullet(lines[line - 1][indent:], mark):
        return 0
    changed = 0
    for number in range(line - 1, len(lines)):
        step = bullet_step(lines, number, indent, mark)
        if step is None:
            break
        changed += step
    return changed


def fix_fence(lines: list[str], line: int, column: int) -> int:
    """Name an unnamed fence `text`.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the finding, from 1.
        column: The column of the fence, from 1.

    Returns:
        1 when the line was changed, otherwise 0.
    """
    text = lines[line - 1]
    found = FENCE.match(text[column - 1:])
    if found is None:
        return 0
    lines[line - 1] = text[:column - 1] + found.group(1) + "text"
    return 1


def fix_email(lines: list[str], line: int, column: int) -> int:
    """Write a bare email address as an autolink.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the finding, from 1.
        column: The column of the address, from 1.

    Returns:
        1 when the line was changed, otherwise 0.
    """
    text, start = lines[line - 1], column - 1
    found = EMAIL.match(text, start)
    if found is None:
        return 0
    address = found.group().rstrip(EMAIL_END)
    lines[line - 1] = f"{text[:start]}<{address}>{text[start + len(address):]}"
    return 1


def fix_url(lines: list[str], line: int, column: int) -> int:
    """Write a bare URL or email address as an autolink.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the finding, from 1.
        column: The column of the URL or the address, from 1.

    Returns:
        1 when the line was changed, otherwise 0.
    """
    text = lines[line - 1]
    found = URL.match(text, column - 1)
    if found is None:
        return 0
    url = found.group()
    while url and (url[-1] in URL_END
                   or (url[-1] == ")" and url.count("(") < url.count(")"))):
        url = url[:-1]
    if "://" not in url:
        return fix_email(lines, line, column)
    start = column - 1
    lines[line - 1] = f"{text[:start]}<{url}>{text[start + len(url):]}"
    return 1


def fix_setext(lines: list[str], line: int, column: int) -> int:
    """Write a one-line setext heading as an ATX heading.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the heading text, from 1.
        column: The column of the heading, from 1.

    Returns:
        1 when the heading was changed, otherwise 0.
    """
    if column != 1 or line >= len(lines):
        return 0
    under = UNDERLINE.match(lines[line])
    text = lines[line - 1].strip(BLANK)
    shown = len(lines[line - 1]) - len(lines[line - 1].lstrip(BLANK))
    if under is None or not text or shown > MAX_HEADING_INDENT:
        return 0
    level = LEVELS[under.group(1)[0]]
    lines[line - 1] = f"{'#' * level}{SPACE}{text}"
    del lines[line]
    return 1


def fix_trailing(lines: list[str], line: int, column: int) -> int:
    """Remove the white space at the end of a line.

    A line that may be a hard line break is left for a person.

    Args:
        lines: The lines of the file, changed in place.
        line: The line of the finding, from 1.
        column: The column of the finding, from 1.

    Returns:
        1 when the line was changed, otherwise 0.
    """
    text = lines[line - 1]
    spaces = len(text) - len(text.rstrip(BLANK))
    follows = line < len(lines) and lines[line].strip(BLANK) != ""
    breaks = follows and spaces >= HARD_BREAK and text.endswith(SPACE)
    if not spaces or breaks or column < 1:
        return 0
    lines[line - 1] = text.rstrip(BLANK)
    return 1


LINE_FIXES = {
    "MKD-FILE-005": blank_lines.fix_blank_run,
    "MKD-BODY-001": fix_fence,
    "MKD-BODY-002": fix_bullets,
    "MKD-BODY-004": fix_url,
    "MKD-DIALECT-001": fix_setext,
}


DETAIL_FIXES = {
    ("MKD-FILE-004", LINE_END): fix_trailing,
    ("MKD-BODY-005", blank_lines.TABLE_BEFORE): blank_lines.fix_table_before,
    ("MKD-BODY-005", blank_lines.TABLE_AFTER): blank_lines.fix_table_after,
    ("MKD-BODY-006", table_style.COMPACT_DETAIL): table_style.fix_compact,
    ("MKD-BODY-006", table_style.TIGHT_DETAIL): table_style.fix_tight,
}


def apply_findings(text: str, findings: list[dict[str, object]],
                   counts: Counter[str]) -> str:
    """Apply the fixes for the findings of one file.

    Fixes run from the last position to the first, so that a changed or
    deleted line never moves one that is still to be fixed.

    Args:
        text: The file, as text with LF line endings.
        findings: The findings of the checker for the file.
        counts: The number of changes by rule, added to.

    Returns:
        The changed text.
    """
    lines = text.split(NEWLINE)
    ordered = sorted(findings, reverse=True, key=lambda found: (
        found[LOCATION][LINE], found[LOCATION][COLUMN]))
    for found in ordered:
        rule, where = found["rule"], found[LOCATION]
        fixer = DETAIL_FIXES.get((rule, found["detail"]))
        if fixer is None:
            fixer = LINE_FIXES.get(rule)
        if fixer is not None and where[LINE] <= len(lines):
            counts[rule] += fixer(lines, where[LINE], where[COLUMN])
    return NEWLINE.join(lines)


def normalise(text: str, counts: Counter[str]) -> str:
    """Remove the byte order mark and write LF line endings.

    Args:
        text: The decoded file.
        counts: The number of changes by rule, added to.

    Returns:
        The text without a mark and with LF endings.
    """
    if text.startswith(BOM):
        text = text[len(BOM):]
        counts["MKD-FILE-001"] += 1
    if "\r" in text:
        text = text.replace("\r\n", NEWLINE).replace("\r", NEWLINE)
        counts["MKD-FILE-002"] += 1
    return text


def end_file(text: str, counts: Counter[str]) -> str:
    """End the file with one LF.

    Args:
        text: The file.
        counts: The number of changes by rule, added to.

    Returns:
        The text, ending in exactly one LF, unless it is all blank.
    """
    ended = text.rstrip(NEWLINE) + NEWLINE if text.strip() else text
    if ended != text:
        counts["MKD-FILE-004"] += 1
    return ended


def fix_one(path: Path, findings: list[dict[str, object]],
            counts: Counter[str]) -> bool:
    """Fix one file, and write it when it changed.

    Args:
        path: The file.
        findings: The findings of the checker for the file.
        counts: The number of changes by rule, added to.

    Returns:
        True when the file was written.
    """
    try:
        before = path.read_bytes().decode(ENCODING)
    except (OSError, UnicodeDecodeError):
        return False
    text = normalise(before, counts)
    text = apply_findings(text, findings, counts)
    text = end_file(text, counts)
    if text == before:
        return False
    path.write_bytes(text.encode(ENCODING))
    return True


def target(root: Path, name: str) -> Path | None:
    """Find the file that a name means, when it may be changed.

    Args:
        root: The root.
        name: The name, relative to the root.

    Returns:
        The resolved path of a `.md` file inside the root, or None.
    """
    path = (root / name).resolve()
    inside = path.is_relative_to(root)
    allowed = inside and path.suffix == SUFFIX and path.is_file()
    return path if allowed else None


def one_pass(root: Path, files: list[str], counts: Counter[str]) -> bool:
    """Check the files once and fix what can be fixed.

    Args:
        root: The resolved root.
        files: The file names.
        counts: The number of changes by rule, added to.

    Returns:
        True when a file changed, and False when none did.

    Raises:
        NoVerdictError: The checker gave no verdict.
    """
    result = check.run_checker(str(root), files, "json")
    if result.returncode not in (0, 1):
        sys.stderr.write(result.stderr)
        raise NoVerdictError(result.returncode)
    changed = False
    for entry in json.loads(result.stdout)["files"]:
        path = target(root, entry["path"])
        if path is not None:
            changed = fix_one(path, entry["findings"], counts) or changed
    return changed


def summary(counts: Counter[str]) -> str:
    """Say what was fixed.

    Args:
        counts: The number of changes by rule.

    Returns:
        One line per rule, or a line that nothing was changed.
    """
    done = {rule: number for rule, number in counts.items() if number}
    if not done:
        return "Nothing could be fixed by the tool.\n"
    lines = [f"  {rule}: {done[rule]}" for rule in sorted(done)]
    return "Fixed:\n" + NEWLINE.join(lines) + NEWLINE


def fix_files(argv: list[str]) -> int:
    """Fix the files that the arguments name, then check them.

    Args:
        argv: The arguments.

    Returns:
        The exit code of the final check, or 2 for a usage error.
    """
    root, _, files = check.parse(argv)
    if not files or not root:
        sys.stderr.write(USAGE)
        return check.EXIT_USAGE
    base = Path(root).resolve()
    counts: Counter[str] = Counter()
    try:
        for _ in range(MAX_PASSES):
            if not one_pass(base, files, counts):
                break
    except NoVerdictError as stop:
        return stop.code
    sys.stdout.write(summary(counts))
    return check.check_files(["--root", str(base), "--plan", *files])


def main() -> int:
    """Run the fixer on the arguments of the process.

    Returns:
        The exit code.
    """
    if not check.checker_is_intact():
        sys.stderr.write("fix.py: markdowncheck.pyz is missing or does not "
                         "match markdowncheck.pyz.sha256\n")
        return check.EXIT_BROKEN
    return fix_files(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
