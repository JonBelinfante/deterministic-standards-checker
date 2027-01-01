# python-kind: library
"""What the agent tools share: flavours, processes, JSON and paths."""

from __future__ import annotations

__all__ = [
    "CannotRunError",
    "Done",
    "Flavour",
    "UsageError",
    "inside",
    "in_parallel",
    "load_flavours",
    "render",
    "run",
    "tables",
]

from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess

from tools.agent_tools import events

ROOT = Path(__file__).resolve().parents[2]
BEAT_SECONDS = 60
FLAVOURS_FILE = Path(__file__).resolve().parent / "flavours.json"
ENCODING = "utf-8"
INDENT = 2
BAR = "|"
ESCAPED = "\\|"
HELD = "\0"
PROPOSED = "*/docs/design/flavour-record.json"
RULER_CHARACTERS = set("|-: ")


class UsageError(Exception):
    """The caller asked for something the tool does not do (exit 2)."""


class CannotRunError(Exception):
    """The tool could not do its work, so it has no answer (exit 3)."""


@dataclass(frozen=True)
class Flavour:
    """One record of flavours.json, as far as the tools read it.

    Attributes:
        name: The key of the record.
        folder: The folder of the flavour, from the repository root.
        package: The name of the checker's package.
        interpreter: The command that runs the flavour's Python.
        rule_prefix: The start of every rule identifier.
        suffix: The file suffix of a golden sample.
        positions: Whether golden samples record a line and column.
        scope_keys: The keys a rule entry may have to say where it
            applies.
        kind: The start of the line in which a file declares its kind,
            or nothing for a flavour with no declaration.
    """

    name: str
    folder: str
    package: str
    interpreter: str
    rule_prefix: str
    suffix: str
    positions: bool
    scope_keys: tuple[str, ...]
    kind: str = ""


@dataclass(frozen=True)
class Done:
    """A child process that ran to its end.

    Attributes:
        code: Its exit code.
        output: What it wrote, standard output then standard error.
    """

    code: int
    output: str


def _flavour(name: str, record: dict[str, object]) -> Flavour:
    return Flavour(
        name, record["folder"], record["package"], record["interpreter"],
        record["rule_prefix"], record["sample_suffixes"][0],
        record["positions"], tuple(record["rule_scope_keys"]),
        record["kind_pattern"] or "",
    )


def _proposal(path: Path) -> Flavour | None:
    # A record that is half written is no flavour yet, and must not stop
    # the tools from working on the others.
    try:
        record = json.loads(path.read_text(encoding=ENCODING))
        return _flavour(path.parents[2].name, record)
    except (ValueError, KeyError, IndexError, TypeError):
        return None


def _proposed(root: Path, recorded: set[str]) -> dict[str, Flavour]:
    # A new flavour's record lives in its own docs/ until the scaffolder
    # adds it to flavours.json.
    found = [_proposal(path) for path in sorted(root.glob(PROPOSED))]
    return {
        flavour.name: flavour
        for flavour in found
        if flavour and flavour.folder not in recorded
    }


def load_flavours(path: Path = FLAVOURS_FILE) -> dict[str, Flavour]:
    """Read the flavours.

    A flavour that is being started is read from the record proposed in
    its `docs/design/flavour-record.json`, so that the tools for its
    standard work before its skeleton exists. A proposed record is left
    out if it cannot be read, or if flavours.json already has a flavour
    in that folder.

    Args:
        path: The file of records, at tools/agent_tools/ in a
            repository.

    Returns:
        Each flavour, by name.
    """
    records = json.loads(path.read_text(encoding=ENCODING))
    flavours = {
        name: _flavour(name, record) for name, record in records.items()
    }
    recorded = {flavour.folder for flavour in flavours.values()}
    proposed = _proposed(path.resolve().parents[2], recorded)
    return {**proposed, **flavours}


def _wait(
    child: subprocess.Popen[str], command: Sequence[str], seconds: int
) -> tuple[str, str]:
    # Wait for the child, and write a progress line each BEAT seconds.
    waited = 0.0
    while waited < seconds:
        step = min(BEAT_SECONDS, seconds - waited)
        try:
            return child.communicate(timeout=step)
        except subprocess.TimeoutExpired:
            waited += step
            events.log(ROOT, "run", events.PROGRESS,
                       command=" ".join(command[:4]), waited=int(waited))
    child.kill()
    child.communicate()
    message = f"timed out after {seconds} seconds: {command[0]}"
    raise CannotRunError(message)


def run(command: Sequence[str], cwd: Path, seconds: int) -> Done:
    """Run a child process and keep what it writes.

    A command that takes more than a minute writes a progress line to
    the event log each minute, with the seconds it has run, so that a
    long gate is seen to be alive.

    Args:
        command: The command and its arguments.
        cwd: The folder to run it in.
        seconds: How long it may take.

    Returns:
        Its exit code and its output.

    Raises:
        CannotRunError: The command is missing or took too long.
    """
    try:
        child = subprocess.Popen(
            list(command), cwd=cwd, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True,
        )
    except FileNotFoundError as error:
        message = f"command not found: {command[0]}"
        raise CannotRunError(message) from error
    out, err = _wait(child, command, seconds)
    return Done(child.returncode, out + err)


def render(value: object) -> str:
    """Write a value as the JSON every tool prints.

    Args:
        value: What to write.

    Returns:
        JSON with sorted keys, an indent of 2 and a final newline.
    """
    return json.dumps(value, indent=INDENT, sort_keys=True) + "\n"


def inside(root: Path, name: str) -> Path:
    """Resolve a path and make sure it stays inside a folder.

    Args:
        root: The folder it must stay inside.
        name: The path, relative to the folder.

    Returns:
        The resolved path.

    Raises:
        UsageError: The path leads outside the folder.
    """
    base = root.resolve()
    path = (base / name).resolve()
    if path != base and base not in path.parents:
        message = f"path is outside the repository: {name}"
        raise UsageError(message)
    return path


def _cells(line: str) -> list[str]:
    # Split one row of a Markdown table into its cells.
    # A bar written as \| is text in a cell, and does not end it.
    text = line.strip().replace(ESCAPED, HELD).strip(BAR)
    return [cell.strip().replace(HELD, BAR) for cell in text.split(BAR)]


def _blocks(markdown: str) -> list[list[str]]:
    # Group the lines of a document that start with a bar.
    found: list[list[str]] = [[]]
    for line in markdown.splitlines():
        if line.lstrip().startswith(BAR):
            found[-1].append(line)
        elif found[-1]:
            found.append([])
    return [block for block in found if block]


def _is_ruler(line: str) -> bool:
    # Say whether a line is the ruler under a table's header.
    return set(line.strip()) <= RULER_CHARACTERS


def _rows(block: list[str]) -> list[dict[str, str]]:
    # Read one table, or refuse it when a row has the wrong width.
    header = _cells(block[0])
    found = []
    for line in block[2:]:
        values = _cells(line)
        if len(values) != len(header):
            message = f"table row has {len(values)} cells, not {len(header)}"
            raise UsageError(message)
        found.append(
            {name: values[index] for index, name in enumerate(header)}
        )
    return found


def tables(markdown: str) -> list[list[dict[str, str]]]:
    """Read every table of a Markdown document.

    Args:
        markdown: The text of the document.

    Returns:
        For each table, its rows as header-to-cell mappings.
    """
    return [
        _rows(block)
        for block in _blocks(markdown)
        if len(block) > 1 and _is_ruler(block[1])
    ]


def in_parallel(
    function: Callable[[object], object],
    items: Sequence[object],
    jobs: int,
) -> list[object]:
    """Apply a function to each item, up to `jobs` at a time.

    With one job the items are done one after another in this thread,
    so the coverage tool, which follows one thread, sees the code run.

    Args:
        function: What to do with an item.
        items: The items.
        jobs: How many to do at once.

    Returns:
        The results, in the order of the items, whatever the jobs.
    """
    if jobs <= 1:
        return [function(item) for item in items]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return list(pool.map(function, items))
