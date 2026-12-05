# python-kind: library
"""Run the checker with a trail, for the trail tests."""
from __future__ import annotations

__all__ = [
    "GOLDEN",
    "COMFORT",
    "RULE_IDS",
    "CATALOGUE",
    "SMALL",
    "BAD",
    "BROKEN",
    "LIBRARY",
    "go",
    "inputs",
    "whole_token",
]

import contextlib
import glob
import io
import json
from pathlib import Path
import string
from unittest import mock

from bashcheck import cli
from bashcheck.catalogue import Catalogue
from bashcheck.rules.base import Rule
from bashcheck.rules.registry import RULE_CLASSES
from tests.helpers import TESTDATA, read_bytes

_NAME_CHARACTERS = frozenset(string.ascii_letters + string.digits + "_.-")


DISK_FULL = 28  # the error number of a full disk

GOLDEN = str(Path(TESTDATA, "golden"))

COMFORT = sorted(glob.glob(str(Path(TESTDATA, "comfort", "*.sh"))))

RULE_IDS = sorted(cls.rule_id for cls in RULE_CLASSES)

CATALOGUE = Catalogue.load()

SMALL = read_bytes(TESTDATA, "comfort", "hello.sh")

BAD = b"f() {\n    echo $x \n}\nif true ;then\n  :\nfi\n"

BROKEN = b"#!/usr/bin/env bash\nif then\n"

LIBRARY = b"# script-kind: library\necho a\n"


class Ran:
    """The result of one run of the command line.

    Attributes:
        code: The exit status.
        out: Standard output.
        err: Standard error.
        written: The files written.
        removed: The files removed.
    """

    def __init__(
        self,
        code: int,
        out: str,
        err: str,
        written: dict[str, bytes],
        removed: list[str],
    ) -> None:
        self.code, self.out, self.err, self.written, self.removed = (
            code,
            out,
            err,
            written,
            removed,
        )

    @property
    def trail(self) -> str:
        """Give the trail as text.

        Returns:
            The trail.
        """
        return self.written["/t/out.trail"].decode("utf-8")

    @property
    def records(self) -> list[dict[str, object]]:
        """Give the records of the trail.

        Returns:
            The records.
        """
        return [json.loads(line) for line in self.trail.splitlines()]


@contextlib.contextmanager
def _patched(rules):
    """Let the folder /r exist, and run the given rules if any.

    Args:
        rules: The rules to run, or None for all of them.

    Yields:
        Nothing.
    """
    patches = [
        mock.patch("bashcheck.sources.os.path.isdir", return_value=True)
    ]
    if rules is not None:
        patches.append(mock.patch.object(cli, "all_rules", return_value=rules))
    for patch in patches:
        patch.start()
    try:
        yield
    finally:
        for patch in patches:
            patch.stop()


def _memory(files, fail_write, written):
    """Give a reader and a writer that work on files held in memory.

    Args:
        files: The bytes of each file, by path.
        fail_write: The message of a failing write, or none.
        written: Receives what is written, by path.

    Returns:
        The reader and the writer.
    """

    def reader(path):
        if path not in files:
            raise FileNotFoundError(2, "No such file or directory", path)
        return files[path]

    def writer(path, data):
        if fail_write:
            raise OSError(DISK_FULL, fail_write)
        written[path] = data

    return reader, writer


def _arguments(files, trail, form, extra):
    """Give the arguments of one run in memory.

    Args:
        files: The bytes of each file, by path.
        trail: The trail file, or none.
        form: The output form.
        extra: More arguments.

    Returns:
        The arguments.
    """
    return (
        ["check", "--root", "/r", "--format", form]
        + (["--trail", trail] if trail else [])
        + list(extra)
        + sorted(files)
    )


def go(
    files: dict[str, bytes],
    *,
    trail: str | None = "/t/out.trail",
    form: str = "text",
    extra: tuple[str, ...] = (),
    fail_write: str | None = None,
    rules: list[type[Rule]] | None = None,
) -> Ran:
    """Run the command line in memory, capturing the trail.

    Args:
        files: The bytes of each file, by path.
        trail: The trail file.
        form: The output form.
        extra: More arguments.
        fail_write: Whether writing fails.
        rules: The rules to run.

    Returns:
        The result of the run.
    """
    written, removed = {}, []

    reader, writer = _memory(files, fail_write, written)
    argv = _arguments(files, trail, form, extra)
    out, err = io.StringIO(), io.StringIO()
    with _patched(rules):
        code = cli.main(
            argv,
            out,
            err,
            reader=reader,
            writer=writer,
            remover=removed.append,
        )
    return Ran(code, out.getvalue(), err.getvalue(), written, removed)


def inputs(**named: bytes) -> dict[str, bytes]:
    """Give named files under the root /r.

    Args:
        **named: The bytes of each file, by name.

    Returns:
        The files by path.
    """
    return {
        "/r/" + name.replace("_", "."): data for name, data in named.items()
    }


def whole_token(text: str, name: str) -> int | None:
    """Find a name that has a name character on neither side.

    Args:
        text: The text to search.
        name: The name, any characters.

    Returns:
        Where it first stands so, or None.
    """
    at = text.find(name)
    while at >= 0:
        beside = (text[:at][-1:], text[at + len(name) :][:1])
        if _NAME_CHARACTERS.isdisjoint(beside):
            return at
        at = text.find(name, at + 1) if at < len(text) else -1
    return None
