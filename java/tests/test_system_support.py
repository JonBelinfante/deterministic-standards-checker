# python-kind: test
"""What the system tests share (A-3): a folder of files and a whole run.

The three system tests (determinism, safety and the suppression markers)
run the whole checker, with all 135 rules, through the command line
function or through a process of their own. Nothing here runs a Java
tool, and no test needs a Java installation (Java decision 007).
"""

import builtins
from collections.abc import Callable, Sequence
import contextlib
import hashlib
import io
import os
from pathlib import Path
import shutil
import tempfile
from typing import Self
import unittest
from unittest import mock

from javacheck import catalogue, cli
from javacheck.rules import base, registry

JAVA_FOLDER = Path(__file__).resolve().parent.parent
COMFORT = JAVA_FOLDER / "testdata" / "comfort"
COMFORT_NAME = "com/example/comfort/Currency.java"

# A file that conforms to every rule of a library.
CLEAN_NAME = COMFORT_NAME
# A file that parses and breaks several rules.
FAULTY = b"// java-kind: library\npackage a;\n\nclass A { void f() {} }\n"
# A file that does not parse: only STRUCT-001 judges it.
BROKEN = b"// java-kind: library\nclass A { void ( }\n"
# A file with no kind line: only the rules for every kind judge it.
NO_KIND = b"package a;\n\nclass B {}\n"
# A file that is not UTF-8: only LAY-001 and LAY-002 judge it.
NOT_TEXT = b"// java-kind: library\nclass C {} // \xff\xfe\n"

NAMES = [
    "a/Faulty.java",
    "b/Broken.java",
    "c/NoKind.java",
    "d/NotText.java",
    CLEAN_NAME,
]

_DATA = catalogue.Catalogue.load()


def rules() -> list[base.Rule]:
    """Build the rules of the registry.

    Returns:
        Every rule of the registry, with the default thresholds.
    """
    return registry.all_rules()


def _spy(
    real: Callable[..., object], into: list[str]
) -> Callable[..., object]:
    # Make a function that notes its path, then calls `real`.
    #
    # Args:
    #     real: The function to call.
    #     into: The list that the paths are added to.
    #
    # Returns:
    #     The function that notes the path and calls `real`.

    def spy(path, *args, **kwargs):
        if isinstance(path, (str, bytes, os.PathLike)):
            into.append(os.fsdecode(path))
        return real(path, *args, **kwargs)

    return spy


class Touched:
    """What a run does to the file system, seen through Python calls.

    The paths that were opened (to read or write) and the paths that
    were looked at (status, listing) are kept apart. Only the calls that
    Python code makes are seen.

    Attributes:
        opened: The paths that were opened, in order.
        looked: The paths that were given to a status or a listing.
    """

    OPENERS = (
        (builtins, "open", builtins.open),
        (io, "open", io.open),
        (os, "open", os.open),
    )
    LOOKERS = (
        (os, "stat", os.stat),
        (os, "lstat", os.lstat),
        (os, "scandir", os.scandir),
        (os, "listdir", os.listdir),
    )

    def __init__(self) -> None:
        self.opened: list[str] = []
        self.looked: list[str] = []
        self._stack = contextlib.ExitStack()

    def __enter__(self) -> Self:
        for table, into in (
            (self.OPENERS, self.opened),
            (self.LOOKERS, self.looked),
        ):
            for owner, name, real in table:
                spy = _spy(real, into)
                self._stack.enter_context(mock.patch.object(owner, name, spy))
        return self

    def __exit__(self, *unused) -> None:
        self._stack.close()


class WithFolder(unittest.TestCase):
    """A temporary root, with the five named files in it.

    Attributes:
        populate: Whether `setUp` writes the five files.
        root: The temporary root, set by `setUp`.
    """

    populate = True

    def setUp(self):
        """Make the root, and write the files if `populate` is set."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        if self.populate:
            self.write("a/Faulty.java", FAULTY)
            self.write("b/Broken.java", BROKEN)
            self.write("c/NoKind.java", NO_KIND)
            self.write("d/NotText.java", NOT_TEXT)
            target = self.root / CLEAN_NAME
            target.parent.mkdir(parents=True)
            shutil.copyfile(COMFORT / CLEAN_NAME, target)
        here = os.getcwd()
        self.addCleanup(os.chdir, here)

    def write(self, name: str, data: bytes | str) -> Path:
        """Write a file under the root, with its folders.

        Args:
            name: The path under the root, with `/` separators.
            data: The bytes, or the text to write as UTF-8.

        Returns:
            The location of the file.
        """
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, str):
            data = data.encode("utf-8")
        target.write_bytes(data)
        return target

    def run_check(
        self,
        names: Sequence[str],
        form: str = "json",
        root: Path | str | None = None,
        extra: Sequence[str] = (),
    ) -> tuple[int, str, str]:
        """Run the whole checker through the command line function.

        Args:
            names: The file names, relative to the root.
            form: `json` or `text`.
            root: The root as given on the command line, by default the
                temporary root.
            extra: More options, put before the names.

        Returns:
            The exit code, the standard output and the standard error.
        """
        out, err = io.StringIO(), io.StringIO()
        argv = [
            "check",
            "--root",
            str(root or self.root),
            "--format",
            form,
            *extra,
            *names,
        ]
        code = cli.main(argv, data=_DATA, rules=rules(), out=out, err=err)
        return code, out.getvalue(), err.getvalue()

    def snapshot(self) -> dict[str, tuple[str, int]]:
        """Give each file under the root, with its digest and its time.

        Returns:
            A dictionary from path to the digest and the change time.
        """
        found = {}
        for path in sorted(self.root.rglob("*")):
            name = path.relative_to(self.root).as_posix()
            if path.is_file():
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                found[name] = (digest, path.stat().st_mtime_ns)
            else:
                found[name] = ("folder", 0)
        return found
