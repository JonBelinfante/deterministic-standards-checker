# python-kind: library
"""Watch what a run of the checker does, by the audit events it raises.

The tests of `test_safety.py` and `test_safety_waivers.py` share this.
While an action is observed, every event that the interpreter raises
for a file, a socket, a process, a change to the file system, a listing
of a folder or the evaluation of code is recorded. `judge` sorts the
events that a checker must never raise. A run may open for reading the
files it was named and the data packed with the checker, and nothing
else.
"""

__all__ = [
    "KINDS", "PACKAGE_DATA", "PACKAGE_PARENT", "Space", "findings", "judge",
    "observe", "opened_paths", "problems", "run_here", "snapshot", "watched",
]

from collections.abc import Callable
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

import markdowncheck
from markdowncheck import cli

PACKAGE_PARENT = Path(__file__).resolve().parent.parent
PACKAGE_DATA = Path(markdowncheck.__file__).resolve().parent / "data"

type Event = tuple[str, tuple[object, ...]]
type Run = tuple[int, str, str]


class Watch:
    """The state of the audit hook.

    A hook cannot be removed, so it is added once, and it does nothing
    until an action is observed.

    Attributes:
        installed: Whether the hook has been added.
        recording: Whether events are recorded.
        events: The events of the action that is observed.
    """

    installed: bool = False
    recording: bool = False
    events: list[Event] | None = None


def listen(event: str, args: tuple[object, ...]) -> None:
    """Record an audit event while an action is observed.

    Args:
        event: The name of the event.
        args: The arguments of the event.
    """
    if Watch.recording:
        Watch.events.append((event, args))


def observe[T](action: Callable[[], T]) -> tuple[T, tuple[Event, ...]]:
    """Run an action and record its audit events.

    Args:
        action: What to run.

    Returns:
        What the action gave, and the events it raised.
    """
    if not Watch.installed:
        sys.addaudithook(listen)
        Watch.installed = True
    Watch.events = []
    Watch.recording = True
    try:
        result = action()
    finally:
        Watch.recording = False
    return result, tuple(Watch.events)


# Events by kind: the start of the name of each event that is a fault.
CATEGORIES = {
    "network": (
        "socket.", "urllib.", "http.client.", "ftplib.", "smtplib.",
        "poplib.", "imaplib.", "nntplib.", "telnetlib.", "ssl.",
        "webbrowser.",
    ),
    "process": (
        "subprocess.", "os.system", "os.exec", "os.posix_spawn", "os.spawn",
        "os.fork", "os.kill", "pty.", "ctypes.",
    ),
    "change": (
        "os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.chmod",
        "os.chown", "os.truncate", "os.link", "os.symlink", "os.mkfifo",
        "os.mknod", "os.chdir", "os.chroot", "os.putenv", "os.unsetenv",
        "os.utime", "shutil.", "tempfile.",
    ),
    "list": ("os.listdir", "os.scandir", "glob."),
    "evaluate": (
        "exec", "compile", "import", "pickle.", "marshal.", "code.__new__",
    ),
}
WRITE_MODE = set("wax+")
WRITE_FLAGS = (
    os.O_WRONLY, os.O_RDWR, os.O_CREAT, os.O_APPEND, os.O_TRUNC,
)
KINDS = ("read", "write", *CATEGORIES)


def writes(mode: object, flags: object) -> bool:
    """Say whether an `open` event is for writing.

    Args:
        mode: The mode, as a string, or None.
        flags: The flags, as an integer, or None.

    Returns:
        True when the mode or the flags allow a write.
    """
    if isinstance(mode, str) and WRITE_MODE & set(mode):
        return True
    return isinstance(flags, int) and any(flags & flag for flag in WRITE_FLAGS)


def open_kind(
    args: tuple[object, ...], allowed: set[str]
) -> tuple[str, str] | None:
    """Judge one `open` event.

    Args:
        args: The path, the mode and the flags of the event.
        allowed: The real paths that may be read.

    Returns:
        `read` or `write` and the path when it is a fault, else None.
    """
    path, mode, flags = args
    if isinstance(path, int):
        return None
    name = os.fsdecode(path)
    if writes(mode, flags):
        return "write", name
    real = Path(name).resolve()
    if str(real) in allowed or PACKAGE_DATA in real.parents:
        return None
    return "read", name


def fault_of(
    event: str, args: tuple[object, ...], allowed: set[str]
) -> tuple[str, str] | None:
    """Judge one event.

    Args:
        event: The name of the event.
        args: The arguments of the event.
        allowed: The real paths that may be read.

    Returns:
        The kind of fault and what it was, or None.
    """
    if event == "open":
        return open_kind(args, allowed)
    for kind, starts in CATEGORIES.items():
        if event.startswith(starts):
            return kind, event
    return None


def judge(
    events: tuple[Event, ...], allowed: set[str]
) -> dict[str, list[str]]:
    """Sort the events that are faults, by kind.

    Args:
        events: The events of an observed action.
        allowed: The real paths that may be read.

    Returns:
        The faults, by kind. Every kind is a key.
    """
    found: dict[str, list[str]] = {kind: [] for kind in KINDS}
    for event, args in events:
        fault = fault_of(event, args, allowed)
        if fault:
            found[fault[0]].append(fault[1])
    return found


def opened_paths(events: tuple[Event, ...]) -> list[str]:
    """List the real path of each file that was opened.

    Args:
        events: The events of an observed action.

    Returns:
        The real paths, in the order of the events.
    """
    return [
        str(Path(os.fsdecode(args[0])).resolve())
        for event, args in events
        if event == "open" and not isinstance(args[0], int)
    ]


def run_here(
    root: Path, names: list[str], extra: tuple[str, ...] = ()
) -> Run:
    """Run the checker in this process, with the JSON format.

    Args:
        root: The folder that the names are relative to.
        names: The file names.
        extra: Arguments to add before the names.

    Returns:
        The exit code, standard output and standard error.
    """
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(
        ["check", "--root", str(root), "--format", "json", *extra, *names],
        out=out, err=err,
    )
    return code, out.getvalue(), err.getvalue()


def snapshot(folder: Path) -> dict[str, tuple[int, int, str]]:
    """Describe every file under a folder, so a change shows.

    Args:
        folder: The folder.

    Returns:
        The mode, the time of change and a digest of the bytes, by path.
    """
    seen = {}
    for path in sorted(folder.rglob("*")):
        info = path.lstat()
        digest = ""
        if stat.S_ISREG(info.st_mode):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        seen[path.relative_to(folder).as_posix()] = (
            info.st_mode, info.st_mtime_ns, digest,
        )
    return seen


def findings(text: str) -> list[tuple[str, int, int]]:
    """List the findings of a JSON verdict on one file.

    Args:
        text: The verdict.

    Returns:
        The rule, the line and the column of each finding, in order.
    """
    (item,) = json.loads(text)["files"]
    return [
        (found["rule"], found["location"]["line"], found["location"]["column"])
        for found in item["findings"]
    ]


class Space:
    """A root folder inside a folder of its own.

    Attributes:
        folder: The temporary folder, which `close` removes.
        holder: The folder that holds the root and anything beside it.
        root: The root.
    """

    def __init__(self) -> None:
        """Make the folders."""
        self.folder = tempfile.TemporaryDirectory()
        self.holder = Path(self.folder.name).resolve()
        self.root = self.holder / "root"
        self.root.mkdir()

    def close(self) -> None:
        """Remove the folders."""
        self.folder.cleanup()

    def write(self, name: str, text: str | bytes) -> None:
        """Write a file under the root.

        Args:
            name: The path under the root.
            text: The text or bytes.
        """
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        data = text if isinstance(text, bytes) else text.encode("utf-8")
        target.write_bytes(data)

    def allowed(self, names: list[str]) -> set[str]:
        """Give the real paths of named files.

        Args:
            names: The names, relative to the root.

        Returns:
            The real paths.
        """
        return {str((self.root / name).resolve()) for name in names}


def watched(
    space: Space, names: list[str]
) -> tuple[Run, tuple[Event, ...]]:
    """Run the checker on files and record the events of the run.

    The first run is not observed, so that the modules that the checker
    loads on first use are already loaded.

    Args:
        space: The workspace that holds the files.
        names: The file names.

    Returns:
        The result of the run, and the events.
    """
    run_here(space.root, names)
    return observe(lambda: run_here(space.root, names))


def problems(space: Space, names: list[str]) -> list[str]:
    """List what a run did besides reading the files it was named.

    It reads each named file and should do nothing else. No file under
    the holder should change, and the run should judge the files.

    Args:
        space: The workspace that holds the files.
        names: The file names.

    Returns:
        A line for each problem. None when the run was quiet.
    """
    before = snapshot(space.holder)
    done, events = watched(space, names)
    found = []
    if done[0] not in (0, 1):
        found.append(f"the exit code was {done[0]}")
    if done[2]:
        found.append("the run wrote to standard error")
    for kind, items in judge(events, space.allowed(names)).items():
        found += [f"{kind}: {item}" for item in items]
    if snapshot(space.holder) != before:
        found.append("a file or folder changed")
    return found
