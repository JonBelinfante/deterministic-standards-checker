#!/usr/bin/env python3
# python-kind: script
"""Bring a worktree agent's work back, or save what it had done.

Usage:
    python3 -B -m tools.agent_tools.takeback TASK --role ROLE
        --flavour FLAVOUR (--agent ID | --worktree DIR)
        [--plan PLAN] [--gate GATE]... [--report FILE] [--tokens N]
        [--rework N] [--skip-tool-check] [--commit --trailer TEXT]
    python3 -B -m tools.agent_tools.takeback TASK --salvage
        (--agent ID | --worktree DIR) [--commit --trailer TEXT]

Taking back checks the agent's report (.agent/reports/TASK.json in its
worktree) against the form of its role, checks that every tool the role
must run appears in the worktree's tool log with success, checks that
the files changed are the files reported, runs the gates in the
worktree, merges any file that changed in this checkout since the
worktree was made (a conflict stops everything), copies the files, runs
the gates here, adds the status row to --plan, appends the run to
.agent/metrics.jsonl and, with --commit, makes the checkpoint commit.
--skip-tool-check is for a worktree made before the tool log existed.

--salvage copies the progress file, the tool log and the changed files
of an agent that did not finish, and with --commit commits the files as
"wip: TASK". `brief --resume TASK` then writes the brief for the agent
that carries on.

Exit codes:
    0  the work was taken back, or salvaged.
    1  it was refused, with the problems listed in the answer.
    2  the arguments are wrong or the worktree cannot be found.
    3  a command could not run.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import contextlib
import datetime
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile

from tools.agent_tools import common, events, gate, plan, progress
from tools.agent_tools import report_check, roles

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2
EXIT_CANNOT = 3
SECONDS = 600
AGENT = Path(".agent")
AGENT_FOLDER = Path(".claude") / "worktrees"
LOG = AGENT / "progress" / "tools.log"
REPORTS = AGENT / "reports"
METRICS = AGENT / "metrics.jsonl"
MONTHS = (
    "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December",
)
TOOL = "tools.agent_tools."
RENAMES = "RC"
TASK_ARGUMENT = "task"
COMMIT = "--commit"
STORE = "store_true"
PREFIX = 3  # the two status letters and a space


def _git(cwd: Path, *arguments: str) -> common.Done:
    return common.run(["git", "-C", str(cwd), *arguments], cwd, SECONDS)


def _git_ok(cwd: Path, *arguments: str) -> str:
    done = _git(cwd, *arguments)
    if done.code != 0:
        message = f"git {arguments[0]} failed: {done.output.strip()[:200]}"
        raise common.CannotRunError(message)
    return done.output


def worktree(root: Path, task: str, agent: str, folder: str) -> Path:
    """Find the worktree of an agent.

    Args:
        root: The main checkout.
        task: The task, used to find the worktree if there is no ID.
        agent: The agent's ID, or an empty string.
        folder: The worktree's folder, or an empty string.

    Returns:
        The worktree.

    Raises:
        UsageError: If it cannot be found, or more than one has the
            task's progress file.
    """
    if folder:
        found = [Path(folder).resolve()]
    elif agent:
        found = [(root / AGENT_FOLDER / f"agent-{agent}").resolve()]
    else:
        found = _with_progress(root, task)
    if len(found) != 1 or not (found[0] / ".git").exists():
        message = (f"cannot find one worktree for {task}: "
                   "give --agent or --worktree")
        raise common.UsageError(message)
    return found[0]


def _with_progress(root: Path, task: str) -> list[Path]:
    listing = _git_ok(root, "worktree", "list", "--porcelain")
    trees = [Path(line[9:]) for line in listing.splitlines()
             if line.startswith("worktree ")]
    name = progress.path_of(Path(), task)
    return [tree for tree in trees
            if tree != root and (tree / name).is_file()]


def _changed(tree: Path) -> list[str]:
    fields = _git_ok(tree, "status", "--porcelain=v1", "-z", "-uall")
    names: list[str] = []
    renamed = False
    for field in fields.split("\0"):
        if renamed:
            # The field after a rename is the path it came from.
            names.append(field)
            renamed = False
        elif len(field) > PREFIX:
            names.append(field[PREFIX:])
            renamed = field[0] in RENAMES
    return sorted(names)


def _merge(root: Path, tree: Path, base: str, name: str) -> bytes | None:
    # What the file should be here: the agent's file, or a three-way
    # merge if it changed here too. Nothing means a conflict.
    moved = _git_ok(root, "log", "--format=%h", f"{base}..HEAD", "--", name)
    theirs = tree / name
    if not moved.strip():
        return theirs.read_bytes() if theirs.is_file() else b""
    ours = root / name
    if not (theirs.is_file() and ours.is_file()):
        return None
    shown = _git(root, "show", f"{base}:{name}")
    with tempfile.TemporaryDirectory() as folder:
        files = []
        for label, data in (("ours", ours.read_bytes()),
                            ("base", shown.output.encode(ENCODING)
                             if shown.code == 0 else b""),
                            ("theirs", theirs.read_bytes())):
            files.append(Path(folder) / label)
            files[-1].write_bytes(data)
        done = _git(root, "merge-file", "-p", *map(str, files))
    return None if done.code != 0 else done.output.encode(ENCODING)


def _plan_files(root: Path, tree: Path, names: Sequence[str]) -> tuple[
    dict[str, bytes | None], list[str]
]:
    base = _git_ok(tree, "rev-parse", "HEAD").strip()
    merged = {name: _merge(root, tree, base, name) for name in names}
    conflicts = sorted(name for name, data in merged.items() if data is None)
    return merged, conflicts


def _apply(root: Path, tree: Path, merged: dict[str, bytes | None]) -> None:
    for name, data in merged.items():
        target = root / name
        if (tree / name).is_file() and data is not None:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        else:
            target.unlink(missing_ok=True)


def _logged(tree: Path) -> list[dict[str, object]]:
    path = tree / LOG
    if not path.is_file():
        return []
    lines = path.read_text(encoding=ENCODING).splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def _ran(tool: str, entries: Sequence[dict[str, object]]) -> bool:
    first, *rest = tool.split()
    wanted = rest[:1] if first == "make" else []
    name = first if first == "make" else TOOL + first
    return any(
        entry["ok"] and _has_words(str(entry["command"]), name, wanted)
        for entry in entries
    )


def _has_words(command: str, name: str, wanted: Sequence[str]) -> bool:
    words = command.replace(";", " ").replace("&", " ").split()
    return name in words and all(word in words for word in wanted)


def _tool_problems(role: roles.Role, tree: Path) -> list[str]:
    entries = _logged(tree)
    return [
        f"required tool not run, or it failed: {tool}"
        for tool in dict.fromkeys(role.required_tools())
        if not _ran(tool, entries)
    ]


def _report_problems(
    role: str, task: str, text: str, tree: Path, names: Sequence[str]
) -> list[str]:
    found = report_check.check(role, text)
    if found:
        return found
    report = json.loads(text)
    listed = {name.replace(f"{tree}/", "") for name in report["files_changed"]}
    found = [] if report["task"] == task else [
        f"the report is for {report['task']}, not {task}"
    ]
    return found + [
        f"changed but not in the report: {name}"
        for name in names if name not in listed
    ]


def run_gates(
    flavour: str, names: Sequence[str], where: Path | None
) -> tuple[int, list[dict[str, object]]]:
    """Run gates and read their answer.

    Args:
        flavour: The flavour.
        names: The gates.
        where: A worktree to run them in, or nothing for this checkout.

    Returns:
        The exit code and each gate's result.

    Raises:
        CannotRunError: If gate printed no answer.
    """
    argv = [flavour, *names] + (["--root", str(where)] if where else [])
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = gate.main(argv)
    if not out.getvalue():
        message = err.getvalue().strip() or "gate gave no answer"
        raise common.CannotRunError(message)
    return code, json.loads(out.getvalue())["gates"]


def _today() -> str:
    day = datetime.date.today()
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def _commit(root: Path, names: Sequence[str], message: str) -> None:
    _git_ok(root, "add", "--all", "--", *names)
    _git_ok(root, "commit", "-m", message)


def _metrics(root: Path, record: dict[str, object]) -> None:
    path = root / METRICS
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding=ENCODING) as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")


def _answer(code: int, **fields: object) -> int:
    sys.stdout.write(common.render({"ok": code == EXIT_OK, **fields}))
    return code


def _message(arguments: argparse.Namespace, first: str) -> str:
    if arguments.commit and not arguments.trailer:
        message = f"{COMMIT} needs --trailer"
        raise common.UsageError(message)
    return f"{first}\n\n{arguments.trailer}\n"


def salvage(root: Path, arguments: argparse.Namespace) -> int:
    """Save what an unfinished agent had done.

    Args:
        root: The main checkout.
        arguments: The command line.

    Returns:
        The exit code.
    """
    task = arguments.task
    tree = worktree(root, task, arguments.agent, arguments.worktree)
    message = _message(arguments, f"wip: {task}")
    names = _changed(tree)
    merged, conflicts = _plan_files(root, tree, names)
    if conflicts:
        return _answer(EXIT_REFUSED, task=task, conflicts=conflicts)
    _apply(root, tree, merged)
    saved = []
    for source, target in ((progress.path_of(Path(), task),) * 2,
                           (LOG, LOG.with_name(f"{task}.log"))):
        if (tree / source).is_file():
            (root / target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(tree / source, root / target)
            saved.append(str(target))
    if arguments.commit and names:
        _commit(root, names, message)
    return _answer(EXIT_OK, task=task, files=names, saved=saved,
                   committed=bool(arguments.commit and names))


def _refuse(task: str, **fields: object) -> int:
    return _answer(EXIT_REFUSED, task=task, **fields)


def take(root: Path, arguments: argparse.Namespace) -> int:
    """Bring a finished agent's work back.

    Args:
        root: The main checkout.
        arguments: The command line.

    Returns:
        The exit code.
    """
    task = arguments.task
    role = roles.get(arguments.role)
    tree = worktree(root, task, arguments.agent, arguments.worktree)
    message = _message(arguments, f"{arguments.flavour}: {task}")
    path = Path(arguments.report) if arguments.report else (
        tree / REPORTS / f"{task}.json"
    )
    names = _changed(tree)
    problems = _report_problems(
        arguments.role, task, _text(path), tree, names
    ) + ([] if arguments.skip_tool_check else _tool_problems(role, tree))
    merged, conflicts = _plan_files(root, tree, names)
    if problems or conflicts:
        return _refuse(task, problems=problems, conflicts=conflicts)
    gates = arguments.gate or list(role.gates)
    code, there = run_gates(arguments.flavour, gates, tree)
    if code != 0:
        return _refuse(task, gates=there,
                       problems=["gates failed in the worktree"])
    _apply(root, tree, merged)
    code, here = run_gates(arguments.flavour, gates, None)
    if code != 0:
        return _refuse(task, gates=here, problems=[
            "gates failed here, after the files were copied"
        ])
    return _finish(root, arguments, names, here, message)


def _text(path: Path) -> str:
    try:
        return path.read_text(encoding=ENCODING)
    except (OSError, UnicodeDecodeError) as error:
        message = f"cannot read the report: {path.name}"
        raise common.CannotRunError(message) from error


def _finish(
    root: Path, arguments: argparse.Namespace, names: list[str],
    gates: list[dict[str, object]], message: str,
) -> int:
    task = arguments.task
    touched = list(names)
    if arguments.plan:
        path = common.inside(root, arguments.plan)
        text = plan.add_status(path.read_text(encoding=ENCODING), task,
                               _today())
        path.write_text(text, encoding=ENCODING)
        touched.append(arguments.plan)
    _metrics(root, {
        TASK_ARGUMENT: task, "role": arguments.role,
        "flavour": arguments.flavour,
        "tokens": arguments.tokens, "rework": arguments.rework,
        "files": len(names),
        "gates": [{"gate": one["gate"], "passed": one["passed"]}
                  for one in gates],
    })
    if arguments.commit:
        _commit(root, touched, message)
    return _answer(EXIT_OK, task=task, files=names, gates=gates,
                   committed=bool(arguments.commit))


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="takeback", description=__doc__)
    parser.add_argument(TASK_ARGUMENT)
    parser.add_argument("--role")
    parser.add_argument("--flavour")
    parser.add_argument("--agent", default="")
    parser.add_argument("--worktree", default="")
    parser.add_argument("--plan")
    parser.add_argument("--gate", action="append", default=[])
    parser.add_argument("--report")
    parser.add_argument("--tokens", type=int)
    parser.add_argument("--rework", type=int, default=0)
    parser.add_argument("--skip-tool-check", action=STORE)
    parser.add_argument("--salvage", action=STORE)
    parser.add_argument(COMMIT, action=STORE)
    parser.add_argument("--trailer", default="")
    arguments = parser.parse_args(argv)
    if not arguments.salvage and not (arguments.role and arguments.flavour):
        parser.error("--role and --flavour are needed to take work back")
    return arguments


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """Run the command line.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The main checkout.

    Returns:
        The exit code.
    """
    arguments = _parse(sys.argv[1:] if argv is None else argv)
    try:
        run = salvage if arguments.salvage else take
        with events.timed(root, "takeback", task=arguments.task,
                          salvage=bool(arguments.salvage)):
            return run(root, arguments)
    except common.UsageError as error:
        print(f"takeback: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"takeback: {error}", file=sys.stderr)
        return EXIT_CANNOT


if __name__ == "__main__":
    sys.exit(main())
