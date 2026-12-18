#!/usr/bin/env python3
# python-kind: script
"""Create a new flavour's skeleton from an existing flavour.

Usage:
    new_flavour NEW [--from FLAVOUR] [--stage skeleton|release]
        [--apply] [--out DIR] [--records FILE]

Run it as `python3 -B -m tools.agent_tools.new_flavour`. NEW already
has a record in flavours.json (or in FILE, to try a flavour that is not
recorded). The files are read from this repository and written under
DIR, which is the repository unless --out says otherwise: a scratch
folder shows what a flavour would get. Without `--apply` it lists the
files it would write and writes nothing.

skeleton.json lists, for each flavour that can be a source, the files
to copy under the new names and the files to write from templates/, for
two stages. The skeleton stage is phase 0: it makes a flavour that
builds and passes its own tests. The release stage is for phase B, once
the standard and the comfort files exist: the plugin, the release tests
and the Makefile targets for releasing, which are added to the end of
the Makefile. A leftover is a file that still names the source flavour
after the renaming, for a person or an agent to read.

Exit codes:
    0  the files were written, or would be.
    2  an unknown flavour, a folder that holds more than docs/, a file
       that already exists, or a source file that does not.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import sys

from tools.agent_tools import common

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TEMPLATES = HERE / "templates"
SKELETON = HERE / "skeleton.json"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_USAGE = 2
DOCS = "docs"
SKELETON_STAGE = "skeleton"
RELEASE_STAGE = "release"
FOLDER = "folder"
TITLE = "title"
SUFFIXES = "sample_suffixes"
RENAMED = (
    "package", "plugin", "test_workflow", "release_workflow", "tag_prefix",
    "rule_prefix",
)

def _records(path: Path | None = None) -> dict[str, dict[str, object]]:
    found = path or ROOT / "tools" / "agent_tools" / "flavours.json"
    return json.loads(found.read_text(encoding=ENCODING))


def _joins(character: str) -> bool:
    return character.isalnum() or character == "_"


def _whole(text: str, start: int, end: int) -> bool:
    # Whether text[start:end] is not the middle of a longer word. A name
    # that ends in punctuation, as a rule prefix does, ends itself.
    before = text[start - 1:start]
    open_end = not text[end - 1].isalnum()
    after = "" if open_end else text[end:end + 1]
    return not (before and _joins(before)) and not after.isalpha()


def _replace(text: str, old: str, new: str) -> str:
    parts = []
    done = 0
    found = text.find(old)
    while found >= 0:
        end = found + len(old)
        if _whole(text, found, end):
            parts += [text[done:found], new]
            done = end
        found = text.find(old, end)
    return "".join(parts) + text[done:]


def _renames(
    source: dict[str, object], new: dict[str, object]
) -> list[tuple[str, str]]:
    pairs = [(str(source[key]), str(new[key])) for key in RENAMED]
    folder, to = str(source[FOLDER]), str(new[FOLDER])
    pairs.insert(1, (f"{folder}/", f"{to}/"))
    pairs.insert(2, (f"--flavour {folder}", f"--flavour {to}"))
    return pairs


def _renamed(text: str, pairs: list[tuple[str, str]]) -> str:
    for old, new in pairs:
        text = _replace(text, old, new)
    return text


def _filled(text: str, record: dict[str, object]) -> str:
    values = {key: str(record[key]) for key in (*RENAMED, FOLDER, TITLE)}
    values["prefix"] = values["rule_prefix"]
    values["suffix"] = str(record[SUFFIXES][0])
    for key, value in values.items():
        text = text.replace(f"@@{key}@@", value)
    return text


def _path(pattern: str, record: dict[str, object]) -> str:
    return pattern.format(
        folder=record[FOLDER], package=record["package"],
        test_workflow=record["test_workflow"],
        release_workflow=record["release_workflow"],
    )


def _copies(
    listed: list[str], source: dict[str, object], new: dict[str, object]
) -> dict[str, str]:
    pairs = _renames(source, new)
    files = {}
    for pattern in listed:
        origin = ROOT / _path(pattern, source)
        if not origin.is_file():
            name = _path(pattern, source)
            message = f"skeleton.json names {name}, which does not exist"
            raise common.UsageError(message)
        text = origin.read_text(encoding=ENCODING)
        files[_path(pattern, new)] = _renamed(text, pairs)
    return files


def _from_templates(
    listed: dict[str, str], new: dict[str, object]
) -> dict[str, str]:
    files = {}
    for pattern, template in listed.items():
        text = (TEMPLATES / template).read_text(encoding=ENCODING)
        files[_path(pattern, new)] = _filled(text, new)
    return files


def _appends(
    listed: dict[str, str], new: dict[str, object], out: Path
) -> dict[str, str]:
    found = {}
    for pattern, template in listed.items():
        name = _path(pattern, new)
        text = (TEMPLATES / template).read_text(encoding=ENCODING)
        added = _filled(text, new)
        marker = added.strip().splitlines()[0]
        if not (out / name).is_file():
            message = f"{name} does not exist, so nothing can be added to it"
            raise common.UsageError(message)
        if marker in (out / name).read_text(encoding=ENCODING):
            message = f"{name} already has what the release stage adds"
            raise common.UsageError(message)
        found[name] = added
    return found


def _check_target(
    new: dict[str, object], files: dict[str, str], out: Path,
    *, skeleton: bool = True,
) -> None:
    for name in sorted(files):
        if (out / name).exists():
            message = f"{name} already exists, and nothing is overwritten"
            raise common.UsageError(message)
    folder = common.inside(out, str(new[FOLDER]))
    if not skeleton:
        return
    held = sorted(folder.iterdir()) if folder.is_dir() else []
    others = [path.name for path in held if path.name != DOCS]
    if others:
        message = (f"{new[FOLDER]}/ holds {others[0]}: the folder may hold "
                   "only docs/ before its skeleton is made")
        raise common.UsageError(message)


def _leftovers(
    listed: list[str],
    files: dict[str, str],
    source: dict[str, object],
    new: dict[str, object],
) -> list[dict[str, object]]:
    words = (str(source[TITLE]), str(source[FOLDER]))
    found = []
    for name in sorted(_path(pattern, new) for pattern in listed):
        lines = [
            number
            for number, line in enumerate(files[name].splitlines(), 1)
            if any(word in line for word in words)
        ]
        if lines:
            found.append({"file": name, "lines": lines})
    return found


def _plan(
    name: str, like: str, out: Path, records_file: Path | None = None,
    stage: str = SKELETON_STAGE,
) -> tuple[dict[str, str], dict[str, str], list[dict[str, object]]]:
    records = _records(records_file)
    sources = json.loads(SKELETON.read_text(encoding=ENCODING))
    if name not in records:
        message = f"{name} has no record in flavours.json: add it first"
        raise common.UsageError(message)
    if like not in sources or like not in records:
        message = f"skeleton.json has no list of files for {like}"
        raise common.UsageError(message)
    source, new = records[like], records[name]
    skeleton = stage == SKELETON_STAGE
    listed = sources[like] if skeleton else sources[like][stage]
    files = _copies(listed["copy"], source, new)
    files.update(_from_templates(listed["template"], new))
    _check_target(new, files, out, skeleton=skeleton)
    added = _appends(listed.get("append", {}), new, out)
    return files, added, _leftovers(listed["copy"], files, source, new)


def _write(
    files: dict[str, str], added: dict[str, str], out: Path
) -> None:
    for name, text in added.items():
        with (out / name).open("a", encoding=ENCODING) as handle:
            handle.write(text)
    for name, text in files.items():
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding=ENCODING) as handle:
            handle.write(text)


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="new_flavour", description="Create a flavour's skeleton."
    )
    parser.add_argument("new", metavar="NEW")
    parser.add_argument(
        "--from", dest="like", default="python", metavar="FLAVOUR"
    )
    parser.add_argument("--apply", action="store_true")
    parser.add_argument(
        "--stage", choices=(SKELETON_STAGE, RELEASE_STAGE),
        default=SKELETON_STAGE,
    )
    parser.add_argument("--out", type=Path, default=ROOT, metavar="DIR")
    parser.add_argument("--records", type=Path, metavar="FILE")
    return parser.parse_args(argv)


def _report(
    arguments: argparse.Namespace, files: dict[str, str],
    added: dict[str, str], leftovers: list[dict[str, object]],
) -> dict[str, object]:
    return {
        "applied": arguments.apply,
        "stage": arguments.stage,
        "files": sorted(files),
        "added_to": sorted(added),
        "leftovers": leftovers,
        "next": (
            "python3 -B -m tools.agent_tools.touchpoints "
            f"--like {arguments.like} --new {arguments.new}"
        ),
        "then": (
            "python3 -B -m unittest tools.test_drift "
            "tools.agent_tools.tests.test_flavours"
        ),
    }


def main(argv: Sequence[str] | None = None) -> int:
    """Plan the skeleton, and write it if asked to.

    Every check is made before the first file is written, so a refusal
    leaves nothing behind.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    arguments = _parse(sys.argv[1:] if argv is None else argv)
    try:
        files, added, leftovers = _plan(
            arguments.new, arguments.like, arguments.out, arguments.records,
            arguments.stage,
        )
    except common.UsageError as error:
        print(f"new_flavour: {error}", file=sys.stderr)
        return EXIT_USAGE
    if arguments.apply:
        _write(files, added, arguments.out)
    sys.stdout.write(common.render(_report(arguments, files, added,
                                           leftovers)))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
