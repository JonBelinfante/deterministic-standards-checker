#!/usr/bin/env python3
# python-kind: script
"""Parse every `.java` file under a folder and report the failures.

A development tool (delivery plan P-12). It reads the files under the
folder it is given and nothing else: a symbolic link, to a file or to a
folder, is not followed, and is counted and named as skipped. It never
writes into the folder.

The first mode only parses. The second mode (`--rules`, delivery plan
A-6) runs every rule on a copy of each file, made in a temporary folder
with a kind line added, and names each file on which the checker would
give exit 3. The kind line is the tool's choice, since the checker never
guesses one: `application` when the text has `static void main(`,
`test` when a folder of the path below the given folder is named `test`
or `tests`, otherwise `library`. The copy is the only file written, and
it is removed at once.

Usage:
    python3.12 -B -m tools.parse_files [--rules] FOLDER

Output, on standard output: one line for each file that is not
"parsed" (`PATH: STATE: KIND`), or, with `--rules`, on which the
checker did not run (`PATH: exit 3: MESSAGE`), with the path relative
to the folder, then the counts.

Exit codes:
    0  every file parsed, or, with `--rules`, every file was judged
       (the checker gives exit 0 or 1 on each).
    1  at least one file did not parse, or did not get a verdict.
    2  the folder is not a folder, or a file could not be read.
"""

__all__ = [
    "EXIT_FAILED",
    "EXIT_OK",
    "EXIT_USAGE",
    "Judge",
    "SUFFIX",
    "failure",
    "find",
    "kind_of",
    "main",
    "run",
    "with_kind",
]

import argparse
from collections.abc import Callable, Sequence
import os
from pathlib import Path
import sys
import tempfile
from typing import TextIO

from javacheck import catalogue, config, deadline, sources
from javacheck.exits import DidNotRunError
from javacheck.orchestrator import Orchestrator
from javacheck.rules import base, registry
from javacheck.syntax.parse import parse

SUFFIX = ".java"
BOM = b"\xef\xbb\xbf"
MAIN = b"static void main("
TEST_FOLDERS = ("test", "tests")
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2


def find(folder: Path) -> tuple[list[Path], list[Path]]:
    """List the files to parse and the links that are skipped.

    Args:
        folder: The folder to look under.

    Returns:
        The `.java` files and the symbolic links named `.java` or
        pointing anywhere, each in sorted order, as paths below folder.
    """
    files: list[Path] = []
    links: list[Path] = []
    for top, dirs, names in os.walk(folder, followlinks=False):
        here = Path(top)
        dirs.sort()
        links.extend(
            here / directory
            for directory in dirs
            if (here / directory).is_symlink()
        )
        for name in sorted(names):
            path = here / name
            if path.is_symlink():
                links.append(path)
            elif name.endswith(SUFFIX):
                files.append(path)
    return sorted(files), sorted(links)


def failure(data: bytes) -> tuple[str, str] | None:
    """Parse one file.

    Args:
        data: The bytes of the file.

    Returns:
        The state and the kind of error, or None when it parsed.
    """
    result = parse(data)
    if result.error is None:
        return None
    return result.state, result.error.kind


def kind_of(relative: str, data: bytes) -> str:
    """Choose the kind line for a copy of a file.

    The checker never guesses a kind; this tool does, for a file that
    has none.

    Args:
        relative: The path below the folder, with `/` separators.
        data: The bytes of the file.

    Returns:
        `application` when the text has `static void main(`, `test`
        when a folder of the path is named `test` or `tests`, otherwise
        `library`.
    """
    if MAIN in data:
        return "application"
    folders = relative.split("/")[:-1]
    if any(name in TEST_FOLDERS for name in folders):
        return "test"
    return "library"


def with_kind(data: bytes, kind: str) -> bytes:
    """Add a kind line, ending in LF, at the start of a file's text.

    A byte order mark stays first, since the checker reads the kind line
    after it.

    Args:
        data: The bytes of the file.
        kind: The kind: `application`, `library` or `test`.

    Returns:
        The bytes of the copy.
    """
    mark = BOM if data.startswith(BOM) else b""
    line = f"// java-kind: {kind}\n".encode("ascii")
    return mark + line + data[len(mark) :]


def _where(error: Exception) -> str:
    # Name the innermost frame of the fault that the checker hid, as
    # `[FILE:LINE FUNCTION]`. It holds no value from the file.
    cause = error.__cause__
    trace = cause.__traceback__ if cause is not None else None
    if trace is None:
        return ""
    while trace.tb_next is not None:
        trace = trace.tb_next
    code = trace.tb_frame.f_code
    return f" [{Path(code.co_filename).name}:{trace.tb_lineno} {code.co_name}]"


class Judge:
    """Run every rule on a copy of a file that has a kind line.

    Attributes:
        factory: Starts a deadline for each file.
        orchestrator: What runs the rules, as the command line builds
            it.
    """

    def __init__(
        self,
        rules: Sequence[base.Rule] | None = None,
        clock: Callable[[], int] | None = None,
    ) -> None:
        """Build the catalogue and the rules.

        Args:
            rules: The rules to run, or None for every rule, built with
                the default thresholds.
            clock: A function that gives the time in nanoseconds, or
                None for the clock of the system.
        """
        data = catalogue.Catalogue.load()
        made = (
            rules
            if rules is not None
            else registry.all_rules(config.Thresholds())
        )
        self.factory = deadline.factory(clock)
        self.orchestrator = Orchestrator(data, made, self.factory)

    def __call__(self, relative: str, data: bytes) -> str | None:
        """Judge one file.

        The copy exists only inside one temporary folder, which is
        removed on the way out.

        Args:
            relative: The path below the folder, with `/` separators.
            data: The bytes of the file.

        Returns:
            None when the checker gives a verdict (exit 0 or 1), or
            `exit 3: MESSAGE` when it does not.
        """
        copy = with_kind(data, kind_of(relative, data))
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(copy)
            try:
                declared = sources.load(root, [relative], self.factory)
                self.orchestrator.check(declared)
            except (DidNotRunError, deadline.TimeLimitError) as error:
                return f"exit 3: {error}{_where(error)}"
        return None


def _parse_line(relative: str, data: bytes) -> str | None:
    # The text after the path for a file that does not parse, or None.
    found = failure(data)
    return None if found is None else f"{found[0]}: {found[1]}"


def _scan(
    folder: Path,
    files: Sequence[Path],
    out: TextIO,
    examine: Callable[[str, bytes], str | None],
) -> int | None:
    # Examine each file and print each failure. Give the number of files
    # that failed, or None when a file cannot be read.
    failed = 0
    for path in files:
        relative = path.relative_to(folder).as_posix()
        try:
            found = examine(relative, path.read_bytes())
        except OSError as error:
            print(f"{relative}: {error.strerror}", file=sys.stderr)
            return None
        if found is not None:
            failed += 1
            print(f"{relative}: {found}", file=out)
    return failed


def run(
    folder: Path,
    out: TextIO,
    examine: Callable[[str, bytes], str | None] | None = None,
) -> int:
    """Examine the files under a folder and print the report.

    Args:
        folder: The folder.
        out: Where the report is written.
        examine: What to do with each file: a function that gives the
            text after the path for a file that fails, or None. By
            default it parses the file. A `Judge` runs the rules.

    Returns:
        The exit code.
    """
    if folder.is_symlink() or not folder.is_dir():
        print(f"{folder}: not a folder", file=sys.stderr)
        return EXIT_USAGE
    files, links = find(folder)
    judging = examine is not None
    failed = _scan(folder, files, out, examine or _parse_line)
    if failed is None:
        return EXIT_USAGE
    for path in links:
        print(
            f"{path.relative_to(folder).as_posix()}: skipped: symbolic link",
            file=out,
        )
    print(f"files: {len(files)}", file=out)
    labels = ("judged", "not judged") if judging else ("parsed", "failed")
    done, undone = labels
    print(f"{done}: {len(files) - failed}", file=out)
    print(f"{undone}: {failed}", file=out)
    print(f"skipped: {len(links)}", file=out)
    return EXIT_FAILED if failed else EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    """Run the tool.

    Args:
        argv: The arguments, or None for the command line.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(
        prog="parse_files", description=__doc__.split("\n")[0]
    )
    parser.add_argument("folder", type=Path, help="the folder to look under")
    parser.add_argument(
        "--rules",
        action="store_true",
        help="run every rule on a copy of each file, with a kind line added",
    )
    args = parser.parse_args(argv)
    return run(args.folder, sys.stdout, Judge() if args.rules else None)


if __name__ == "__main__":
    sys.exit(main())
