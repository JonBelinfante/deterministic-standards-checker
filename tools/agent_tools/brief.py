#!/usr/bin/env python3
# python-kind: script
"""Write an agent's brief from one task of a delivery plan.

Usage:
    python3 -B -m tools.agent_tools.brief PLAN TASK-ID --agent NAME
        [--gate GATE]... [--extra LINE]... [--resume] [--jon]
        [--out FILE]

PLAN and FILE are paths from the root of the repository. The brief is
Markdown, on standard output or in FILE. Each --gate is added to the
command that checks the task, run for the flavour whose folder holds
the plan. With no --gate, the gates of the role in roles.json are used.
Each --extra is a line for the section "From the orchestrator", which
also names the flavour, folder, package, rule prefix, interpreter and
sample suffix from flavours.json. --jon says that Jon has given what
the task waits for.

With --out, standard output is the one line to start the agent with:
the task, the flavour, and the absolute path of the brief.

With --resume, the brief has a section "Progress so far", read from the
progress file that `takeback --salvage` saved in .agent/progress/, so
that the new agent carries on at the first step not done.

Exit codes:
    0  the brief was written.
    2  the plan does not pass plan_lint, the task is not in it, a task
       it depends on is not marked done, it waits for Jon and --jon was
       not given, the plan has no "Rules for every task", or the agent
       has no report schema.
    3  the plan could not be read.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path
import re
import sys

from tools.agent_tools import common, plan, progress, roles

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = Path(__file__).resolve().parent / "schemas"
ENCODING = "utf-8"
NEWLINE = "\n"
SHARED = "docs/agents/shared-rules.md"
EXIT_OK = 0
EXIT_USAGE = 2
EXIT_CANNOT = 3
RULES = re.compile(
    r"""
    ^\#\#\ (?:[\d.]+\ )?Rules\ for\ every\ task\n  # the heading
    (.*?)                                          # its section
    (?=^\#\#?\ |\Z)                                # to the next one
    """,
    re.VERBOSE | re.MULTILINE | re.DOTALL,
)
NAMED = re.compile(r"`([^`\s]+/[^`\s]*)`")
def _read(root: Path, name: str) -> str:
    path = common.inside(root, name)
    try:
        return path.read_text(encoding=ENCODING)
    except (OSError, UnicodeDecodeError) as error:
        message = f"cannot read the plan: {name}"
        raise common.CannotRunError(message) from error


def _named(found: plan.Plan, name: str) -> plan.Task:
    if found.problems:
        first = found.problems[0]
        message = f"the plan does not pass plan_lint: {first}"
        raise common.UsageError(message)
    matches = [task for task in found.tasks if task.name == name]
    if not matches:
        message = f"the task is not in the plan: {name}"
        raise common.UsageError(message)
    return matches[0]


def _task(found: plan.Plan, name: str, *, jon: bool) -> plan.Task:
    task = _named(found, name)
    unmet = [other for other in task.depends if other not in found.done]
    if unmet:
        names = ", ".join(unmet)
        message = f"{name} depends on tasks not marked done: {names}"
        raise common.UsageError(message)
    if task.jon and not jon:
        message = f"{name} waits for Jon. Give --jon once Jon has answered"
        raise common.UsageError(message)
    return task


def _rules(text: str) -> str:
    found = RULES.search(text)
    if not found or not found[1].strip():
        message = 'the plan has no section "Rules for every task"'
        raise common.UsageError(message)
    return found[1].strip()


def _owner(name: str) -> tuple[str, common.Flavour] | None:
    # The flavour whose folder holds the plan, if there is one.
    folder = Path(name).parts[0]
    flavours = common.load_flavours()
    owners = [key for key, one in flavours.items() if one.folder == folder]
    return (owners[0], flavours[owners[0]]) if owners else None


def _gate_line(name: str, gates: Sequence[str]) -> str:
    if not gates:
        return ""
    owner = _owner(name)
    if owner is None:
        message = f"no flavour in flavours.json has the folder {name}"
        raise common.UsageError(message)
    words = " ".join([owner[0], *gates])
    return f"\n\nCheck it with `python3 -B -m tools.agent_tools.gate {words}`."


def _facts(name: str, task: str, extra: Sequence[str]) -> str:
    owner = _owner(name)
    lines = [f"Task: {task}."]
    if owner:
        key, one = owner
        lines.append(
            f"Flavour: {key}. Folder: `{one.folder}/`. Package: "
            f"`{one.package}`. Rule prefix: `{one.rule_prefix}`. "
            f"Interpreter: `{one.interpreter}`. Samples end in "
            f"`{one.suffix}`."
        )
    return NEWLINE.join(f"- {line}" for line in [*lines, *extra])


def _resumed(root: Path, task: str) -> str:
    state = progress.load(root, task)
    done = [text for text, flag in state.steps if flag]
    files = "\n".join(f"- `{name}`" for name in state.files) or "- none"
    return (
        f"An earlier agent started {task} and stopped. Its files are "
        f"committed on this branch as `wip: {task}`. Do not start again.\n\n"
        f"Steps done: {', '.join(done) or 'none'}.\n\n"
        f"Files it wrote:\n\n{files}\n\nLast gate: {state.gate}\n\n"
        f"Read the files named and check them. Then carry on at the first "
        f"step not done: {state.next_step() or 'none, so report'}."
    )


def launch_line(name: str, task: str, path: Path) -> str:
    """Write the line that starts an agent on a task.

    Args:
        name: The plan, from the root of the repository.
        task: The task.
        path: The brief, as a full path.

    Returns:
        The line.
    """
    owner = _owner(name)
    flavour = f" Flavour: {owner[0]}." if owner else ""
    return f"Task: {task}.{flavour} Brief: {path}. Read it first."


def _report(agent: str, task: str) -> str:
    text = (
        "Your final message is only a JSON object, with no code fence and "
        "no other text, in the form of "
        f"`tools/agent_tools/schemas/{agent}.json`. Its `task` is `{task}`."
    )
    if not roles.get(agent).worktree:
        return text
    return (
        f"{text} First write it with `python3 -B -m "
        f"tools.agent_tools.report_check {agent} --write {task}`, giving "
        "the JSON on standard input, and fix what it lists."
    )


def _brief(root: Path, arguments: argparse.Namespace) -> str:
    text = _read(root, arguments.plan)
    task = _task(plan.read(text), arguments.task, jon=arguments.jon)
    agent = arguments.agent
    if not (SCHEMAS / f"{agent}.json").is_file():
        message = f"the agent has no report schema: {agent}"
        raise common.UsageError(message)
    row = f"{task.text} {task.done_when}"
    reads = dict.fromkeys(["CLAUDE.md", arguments.plan, *NAMED.findall(row)])
    gates = arguments.gate or roles.get(agent).gates
    check = _gate_line(arguments.plan, gates)
    facts = _facts(arguments.plan, task.name, arguments.extra)
    before = (
        (("Progress so far", _resumed(root, task.name)),)
        if arguments.resume else ()
    )
    sections = (
        ("Role", f"You are the {agent} agent. Your task is {task.name} of "
                 f"`{arguments.plan}`, and nothing else. Read "
                 f"`{SHARED}` first: it applies to every task."),
        ("From the orchestrator", facts),
        *before,
        ("Read first", NEWLINE.join(f"- `{path}`" for path in reads)),
        ("Do", task.text),
        ("Never", _rules(text)),
        ("Done when", task.done_when + check),
        ("Report", _report(agent, task.name)),
    )
    return NEWLINE.join(f"## {head}\n\n{body}\n" for head, body in sections)


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="brief", description="Write an agent's brief from a task."
    )
    parser.add_argument("plan")
    parser.add_argument("task")
    parser.add_argument("--agent", required=True)
    parser.add_argument("--gate", action="append", default=[])
    parser.add_argument("--extra", action="append", default=[])
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--jon", action="store_true")
    parser.add_argument("--out")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """Write the brief that the command line asks for.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The root of the repository.

    Returns:
        The exit code.
    """
    arguments = _parse(sys.argv[1:] if argv is None else argv)
    try:
        text = _brief(root, arguments)
        out = common.inside(root, arguments.out) if arguments.out else None
    except common.UsageError as error:
        print(f"brief: {error}", file=sys.stderr)
        return EXIT_USAGE
    except common.CannotRunError as error:
        print(f"brief: {error}", file=sys.stderr)
        return EXIT_CANNOT
    if out is None:
        sys.stdout.write(text)
    else:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding=ENCODING)
        print(launch_line(arguments.plan, arguments.task, out))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
