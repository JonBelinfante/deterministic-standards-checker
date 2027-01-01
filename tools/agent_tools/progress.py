#!/usr/bin/env python3
# python-kind: script
"""Keep an agent's progress file, so that a restarted agent resumes.

Usage:
    python3 -B -m tools.agent_tools.progress init TASK ROLE
    python3 -B -m tools.agent_tools.progress done TASK STEP
        [--file PATH]... [--gate TEXT]
    python3 -B -m tools.agent_tools.progress show TASK

The file is .agent/progress/TASK.md in the checkout the command runs
in. It lists the steps of the role from roles.json, each marked done or
not, the files written and the last gate result. `init` creates it if
there is none and never overwrites one, then prints it with the next
step. `done` marks a step, given by its number or its exact text, and
adds files and the gate result. Marking a step done also marks every
step before it. `show` prints the file and the next step.

Exit codes:
    0  the file was written or shown.
    2  an unknown role, step or task, or a file that cannot be read.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
import re
import sys

from tools.agent_tools import common, events, roles

ENCODING = "utf-8"
EXIT_OK = 0
EXIT_USAGE = 2
FOLDER = Path(".agent") / "progress"
TOOL = "progress"
STEP = re.compile(r"^- \[([ x])\] (.+)$", re.MULTILINE)
ROLE_LINE = re.compile(r"^Role: (\S+)$", re.MULTILINE)
FILE_LINE = re.compile(r"^- `([^`]+)`$", re.MULTILINE)
GATE_LINE = re.compile(r"^## Last gate\n\n(.*?)(?=\n## |\Z)", re.DOTALL | re.M)
NEWLINE = "\n"
TASK = "task"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
NONE_YET = "none yet"


@dataclass(frozen=True)
class State:
    """What a progress file says.

    Attributes:
        task: The task.
        role: The role.
        steps: Each step and whether it is done, in order.
        files: The files written, in the order they were added.
        gate: The last gate result, or "none yet".
    """

    task: str
    role: str
    steps: tuple[tuple[str, bool], ...]
    files: tuple[str, ...]
    gate: str

    def next_step(self) -> str:
        """Find the first step that is not done.

        Returns:
            Its text, or an empty string if every step is done.
        """
        return next((text for text, done in self.steps if not done), "")


def path_of(root: Path, task: str) -> Path:
    """Name the progress file of a task.

    Args:
        root: The checkout.
        task: The task.

    Returns:
        The path.

    Raises:
        UsageError: If the task name is not a plain name.
    """
    if not NAME.fullmatch(task):
        message = f"not a task name: {task}"
        raise common.UsageError(message)
    return root / FOLDER / f"{task}.md"


def render(state: State) -> str:
    """Write the file for a state.

    Args:
        state: The state.

    Returns:
        The Markdown.
    """
    steps = NEWLINE.join(
        f"- [{'x' if done else ' '}] {text}" for text, done in state.steps
    )
    files = NEWLINE.join(f"- `{name}`" for name in state.files) or NONE_YET
    return (
        f"# Progress: {state.task}\n\nRole: {state.role}\n\n"
        f"## Steps\n\n{steps}\n\n## Files written\n\n{files}\n\n"
        f"## Last gate\n\n{state.gate}\n"
    )


def read(text: str, task: str) -> State:
    """Read a progress file.

    Args:
        text: The file's text.
        task: The task it is for.

    Returns:
        The state.

    Raises:
        UsageError: If it has no role or no steps.
    """
    role = ROLE_LINE.search(text)
    steps = tuple((found[2], found[1] == "x") for found in STEP.finditer(text))
    if not role or not steps:
        message = f"the progress file of {task} has no role or no steps"
        raise common.UsageError(message)
    gate = GATE_LINE.search(text)
    return State(
        task, role[1], steps, tuple(FILE_LINE.findall(text)),
        gate[1].strip() if gate else NONE_YET,
    )


def load(root: Path, task: str) -> State:
    """Read the progress file of a task.

    Args:
        root: The checkout.
        task: The task.

    Returns:
        The state.

    Raises:
        UsageError: If there is no file, or it cannot be read.
    """
    path = path_of(root, task)
    try:
        return read(path.read_text(encoding=ENCODING), task)
    except (OSError, UnicodeDecodeError) as error:
        message = f"no progress file for {task}"
        raise common.UsageError(message) from error


def _save(root: Path, state: State) -> None:
    path = path_of(root, state.task)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(state), encoding=ENCODING)


def init(root: Path, task: str, role: str) -> State:
    """Create the progress file if there is none.

    Args:
        root: The checkout.
        task: The task.
        role: The role, which must be in roles.json.

    Returns:
        The state, new or as it was.

    Raises:
        UsageError: If the role is unknown, or the file is for another
            role.
    """
    path = path_of(root, task)
    steps = roles.get(role).progress_steps
    if path.is_file():
        state = load(root, task)
        if state.role != role:
            message = f"{task} is the progress of {state.role}, not {role}"
            raise common.UsageError(message)
        return state
    state = State(task, role, tuple((text, False) for text in steps), (),
                  NONE_YET)
    _save(root, state)
    return state


def _index(state: State, step: str) -> int:
    texts = [text for text, _ in state.steps]
    if step.isdigit() and 1 <= int(step) <= len(texts):
        return int(step) - 1
    if step in texts:
        return texts.index(step)
    message = f"no such step: {step}. Steps: {'; '.join(texts)}"
    raise common.UsageError(message)


def done(
    root: Path, task: str, step: str, files: Sequence[str] = (),
    gate: str = "",
) -> State:
    """Mark a step done, and every step before it.

    Args:
        root: The checkout.
        task: The task.
        step: The step's number, from 1, or its exact text.
        files: Files written, to add to the list.
        gate: The last gate result, if there is a new one.

    Returns:
        The new state.

    Raises:
        UsageError: If there is no such step or no progress file.
    """
    state = load(root, task)
    upto = _index(state, step)
    steps = tuple(
        (text, flag or index <= upto)
        for index, (text, flag) in enumerate(state.steps)
    )
    names = tuple(dict.fromkeys([*state.files, *files]))
    new = State(task, state.role, steps, names, gate or state.gate)
    _save(root, new)
    events.log(root, TOOL, events.STEP, task=task, step=step)
    return new


def describe(state: State) -> str:
    """Say where a task stands.

    Args:
        state: The state.

    Returns:
        The file's text, then the next step.
    """
    following = state.next_step()
    line = f"Next step: {following}" if following else "Every step is done."
    return f"{render(state)}\n{line}\n"


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog=TOOL, description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("init")
    start.add_argument(TASK)
    start.add_argument("role")
    mark = commands.add_parser("done")
    mark.add_argument(TASK)
    mark.add_argument("step")
    mark.add_argument("--file", action="append", default=[])
    mark.add_argument("--gate", default="")
    commands.add_parser("show").add_argument(TASK)
    return parser.parse_args(argv)


def checkout_of(folder: Path) -> Path:
    """Find the root of the checkout that holds a folder.

    Args:
        folder: Where the command ran, perhaps below the root.

    Returns:
        The nearest folder above it, or it, that has a .git; or the
        folder itself if there is none.
    """
    for parent in (folder, *folder.parents):
        if (parent / ".git").exists():
            return parent
    return folder


def main(
    argv: Sequence[str] | None = None, root: Path | None = None
) -> int:
    """Run the command line.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The checkout. The default is the one that holds the
            current folder.

    Returns:
        The exit code.
    """
    arguments = _parse(sys.argv[1:] if argv is None else argv)
    here = checkout_of(Path.cwd()) if root is None else root
    try:
        if arguments.command == "init":
            state = init(here, arguments.task, arguments.role)
        elif arguments.command == "done":
            state = done(here, arguments.task, arguments.step,
                         arguments.file, arguments.gate)
        else:
            state = load(here, arguments.task)
    except common.UsageError as error:
        print(f"progress: {error}", file=sys.stderr)
        return EXIT_USAGE
    sys.stdout.write(describe(state))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
