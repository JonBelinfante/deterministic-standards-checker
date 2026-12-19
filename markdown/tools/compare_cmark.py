#!/usr/bin/env python3
# python-kind: script
"""Compare the parser's trees with cmark's (Markdown decision 007).

cmark 0.31.2 is the reference implementation of CommonMark 0.31.2. Each
input is read by the parser and by `cmark --to xml --sourcepos`, and
both trees are reduced to the same projection:

- every block, in document order, with how deep it is, its kind, the
  line and column of its start and the character of the source at that
  place; a heading has its level and form, and a list its bullet or its
  start number;
- in every paragraph and heading, the kinds of its inlines in order
  (code span, autolink, inline HTML, link, image, text), with what a
  link or an image holds between its opening and its closing.

The parser's tree is projected by `tools.oracle_tree` and cmark's by
`tools.oracle_cmark`. The projection removes the differences that hold
for every file, and `tools.oracle_known` lists those and the known
differences that only some inputs show. Any other difference fails.

The inputs are the comfort files, the corpus, the golden samples and the
examples in `.oracle/spec.json`. That file is downloaded by hand and is
never committed. The version of cmark and the SHA-256 of that file are
pinned in `tools/oracle-pins.json`.

Usage:
    python3.12 -B -m tools.compare_cmark

Run from markdown/, or as `make py-reference`.

Exit codes:
    0  every input is read alike, or differs in a known way.
    1  an input differs in a way that is not known.
    2  an argument is wrong, or a file of the flavour cannot be read.
    3  nothing more is compared: cmark or the examples are missing or
       are not the pinned ones, or cmark failed.
"""

import argparse
from collections.abc import Callable, Sequence
from dataclasses import dataclass
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys

from markdowncheck.syntax import front_matter, parse
from tools import oracle_blocks as blocks
from tools import oracle_cmark, oracle_known, oracle_tree

ROOT = Path(__file__).resolve().parent.parent
PINS = ROOT / "tools" / "oracle-pins.json"
SPEC = ROOT / ".oracle" / "spec.json"
SPEC_NAME = ".oracle/spec.json"
SAMPLES = (
    "testdata/comfort/*.md",
    "corpus/**/*.md",
    "testdata/golden/*/pass/*.md",
    "testdata/golden/*/fail/*.md",
)
PROGRAM = "cmark"
XML_ARGUMENTS = ("--to", "xml", "--sourcepos")
SECONDS = 60
EXIT_OK = 0
EXIT_DIFFERS = 1
EXIT_USAGE = 2
EXIT_NOT_RUN = 3

type Run = Callable[..., subprocess.CompletedProcess[bytes]]
type Which = Callable[[str], str | None]

@dataclass(frozen=True)
class Source:
    """One input of the comparison.

    Attributes:
        name: What the input is called in a report.
        data: The bytes of the input.
        example: Its number in the specification, or None for a file.
    """

    name: str
    data: bytes
    example: int | None = None


def first_difference(
    ours: Sequence[blocks.Block], theirs: Sequence[blocks.Block]
) -> str | None:
    """Say where two projections first differ.

    Args:
        ours: The projection of the parser's tree.
        theirs: The projection of cmark's tree.

    Returns:
        The first block that differs, on both sides, or None when the
        projections are the same.
    """
    pairs = itertools.zip_longest(ours, theirs)
    for number, (our, their) in enumerate(pairs, start=1):
        if our != their:
            return (
                f"block {number}\n"
                f"    parser: {our or 'no block'}\n"
                f"    cmark:  {their or 'no block'}"
            )
    return None


def _ask(run: Run, command: list[str], data: bytes) -> str:
    """Run cmark and give what it wrote.

    Args:
        run: What runs a command, as `subprocess.run` does.
        command: The program and its arguments.
        data: What cmark reads on standard input.

    Returns:
        Its standard output.

    Raises:
        NotRunError: cmark could not be run, failed or did not write
            UTF-8.
    """
    try:
        done = run(
            command,
            input=data,
            capture_output=True,
            check=True,
            timeout=SECONDS,
        )
        return done.stdout.decode(blocks.ENCODING)
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError) as error:
        raise blocks.NotRunError(f"cmark failed: {error}") from error


def pins() -> tuple[str, dict[str, object]]:
    """Read what the oracle is pinned to.

    Returns:
        The version of cmark, and what is pinned of the examples: their
        SHA-256 under `sha256` and how many there are under `examples`.

    Raises:
        NotRunError: The pins cannot be read or are not of that shape.
    """
    try:
        found = json.loads(PINS.read_bytes())
    except (OSError, ValueError) as error:
        message = f"{PINS.name} cannot be read: {error}"
        raise blocks.NotRunError(message) from error
    fields = found if isinstance(found, dict) else {}
    version, spec = fields.get(PROGRAM), fields.get("spec")
    if not isinstance(version, str) or not isinstance(spec, dict):
        message = f"{PINS.name} does not pin cmark and the examples"
        raise blocks.NotRunError(message)
    return version, spec


def program(version: str, run: Run, which: Which) -> str:
    """Find cmark, and check that it is the pinned version.

    Args:
        version: The pinned version.
        run: What runs a command, as `subprocess.run` does.
        which: What finds a program, as `shutil.which` does.

    Returns:
        The path of cmark.

    Raises:
        NotRunError: cmark is not installed, or is another version.
    """
    path = which(PROGRAM)
    if path is None:
        message = f"cmark is not installed: cmark {version} is needed"
        raise blocks.NotRunError(message)
    words = _ask(run, [path, "--version"], b"").split(maxsplit=2)
    if words[:2] != [PROGRAM, version]:
        found = " ".join(words[:2]) or "nothing"
        message = f"cmark {version} is needed, and {found} answered"
        raise blocks.NotRunError(message)
    return path


def _spec_bytes(pinned: object) -> bytes:
    try:
        data = SPEC.read_bytes()
    except OSError as error:
        message = (
            f"{SPEC_NAME} cannot be read: download the examples of"
            f" CommonMark 0.31.2 by hand ({error})"
        )
        raise blocks.NotRunError(message) from error
    found = hashlib.sha256(data).hexdigest()
    if pinned is None:
        message = (
            f"{PINS.name} pins no SHA-256 for {SPEC_NAME} yet. The file here"
            f" has {found}: record it once the file is known to be the"
            " examples of CommonMark 0.31.2"
        )
        raise blocks.NotRunError(message)
    if found != pinned:
        message = (
            f"{SPEC_NAME} has the SHA-256 {found}, and {PINS.name} pins"
            f" {pinned}"
        )
        raise blocks.NotRunError(message)
    return data


def _example(entry: object) -> Source:
    fields = entry if isinstance(entry, dict) else {}
    number, markdown = fields.get("example"), fields.get("markdown")
    if not isinstance(number, int) or not isinstance(markdown, str):
        raise blocks.NotRunError(f"{SPEC_NAME} holds what is no example")
    data = markdown.encode(blocks.ENCODING)
    return Source(f"example {number}", data, number)


def examples(pinned: dict[str, object]) -> list[Source]:
    """Read the examples of the specification, if they are as pinned.

    Args:
        pinned: What the pins say of the examples.

    Returns:
        The examples, in the order of the file.

    Raises:
        NotRunError: The file is missing, is not the pinned one or does
            not hold the pinned number of examples.
    """
    data = _spec_bytes(pinned.get("sha256"))
    try:
        entries = json.loads(data)
    except ValueError as error:
        raise blocks.NotRunError(f"{SPEC_NAME} is not JSON") from error
    count = pinned.get("examples")
    if not isinstance(entries, list) or len(entries) != count:
        message = f"{SPEC_NAME} does not hold {count} examples"
        raise blocks.NotRunError(message)
    return [_example(entry) for entry in entries]


def samples() -> list[Source]:
    """Read the flavour's own Markdown inputs.

    Returns:
        The comfort files, the corpus and the golden samples that exist,
        each once, in order of their paths.

    Raises:
        OSError: A file cannot be read.
    """
    paths: set[Path] = set()
    for pattern in SAMPLES:
        paths.update(ROOT.glob(pattern))
    return [
        Source(path.relative_to(ROOT).as_posix(), path.read_bytes())
        for path in sorted(paths)
    ]


@dataclass
class Tally:
    """How many inputs of one run have ended in each way."""

    alike: int = 0
    known: int = 0
    skipped: int = 0
    differing: int = 0

    def add(self, source: Source, path: str, run: Run) -> None:
        """Compare one input, count it and report it if it differs.

        Args:
            source: The input.
            path: The path of cmark.
            run: What runs a command, as `subprocess.run` does.

        Raises:
            NotRunError: cmark failed, or its XML cannot be read.
        """
        parsed = parse.parse(source.data)
        if parsed.document is None:
            self.skipped += 1
            print(f"{source.name}: not compared: not UTF-8, so no tree")
            return
        text = parsed.decoded.text
        if source.example is None:
            text = front_matter.mask(text)
        data = text.encode(blocks.ENCODING)
        xml = _ask(run, [path, *XML_ARGUMENTS], data)
        difference = first_difference(
            oracle_tree.project(parsed.document, text),
            oracle_cmark.project(xml, text),
        )
        if difference is None:
            self.alike += 1
            return
        self._differs(source, text, difference)

    def _differs(self, source: Source, text: str, difference: str) -> None:
        known = oracle_known.excuse(text, source.example)
        if known is None:
            self.differing += 1
            print(f"{source.name}: differs at {difference}")
            return
        self.known += 1
        print(f"{source.name}: known difference: {known}")

    def summary(self) -> str:
        """Give the last line of the report.

        Returns:
            How many inputs ended in each way.
        """
        return (
            f"compare_cmark: {self.alike} alike, {self.known} with a known"
            f" difference, {self.skipped} not compared,"
            f" {self.differing} differing"
        )


def compare(run: Run, which: Which) -> int:
    """Compare every input, once the oracle is found to be as pinned.

    Args:
        run: What runs a command, as `subprocess.run` does.
        which: What finds a program, as `shutil.which` does.

    Returns:
        The exit code of a run that compared.

    Raises:
        NotRunError: cmark or the examples are not as pinned, or cmark
            failed.
        OSError: A file of the flavour cannot be read.
    """
    version, spec = pins()
    path = program(version, run, which)
    sources = [*examples(spec), *samples()]
    tally = Tally()
    for source in sources:
        tally.add(source, path, run)
    print(tally.summary())
    return EXIT_DIFFERS if tally.differing else EXIT_OK


def main(
    argv: Sequence[str] | None = None,
    *,
    run: Run = subprocess.run,
    which: Which = shutil.which,
) -> int:
    """Run the comparison.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        run: What runs a command, as `subprocess.run` does.
        which: What finds a program, as `shutil.which` does.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="compare_cmark")
    parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return compare(run, which)
    except blocks.NotRunError as error:
        print(f"compare_cmark: {error}", file=sys.stderr)
        return EXIT_NOT_RUN
    except OSError as error:
        print(f"compare_cmark: {error}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
