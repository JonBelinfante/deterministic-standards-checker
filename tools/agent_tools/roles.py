#!/usr/bin/env python3
# python-kind: script
"""Read roles.json, the one place that says what each agent role needs.

Usage:
    python3 -B -m tools.agent_tools.roles [ROLE]

Prints the record of ROLE, or the names of every role. The tools that
use a role (brief, gate, report_check, takeback and the agent
definitions) read it here, so they cannot disagree. Nothing in it names
a flavour: a command has placeholders such as {flavour}, filled by the
caller from flavours.json.

Exit codes:
    0  the answer was printed.
    2  an unknown role, or a roles.json that is not valid.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from tools.agent_tools import common

HERE = Path(__file__).resolve().parent
ROLES_FILE = HERE / "roles.json"
SCHEMAS = HERE / "schemas"
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_USAGE = 2
AFTER = "after"
TOOLS = "tools"
FIELDS = ("gates", "report_schema", "tools", "progress_steps", "size")


@dataclass(frozen=True)
class Role:
    """What one agent role needs.

    Attributes:
        name: The role, as in .claude/agents/.
        gates: The gates to run for the role's work, in order.
        report_schema: The name of the file in schemas/, without .json.
        tools: Each tool step, as a dict of step, command and required.
        progress_steps: The steps of the role, in order.
        size: The expected number of tokens for one run.
        shared_rules: Whether the role reads the shared rules. The
            authors that work from the standard alone cannot.
        worktree: Whether the role works in its own git worktree, so
            that takeback brings its work back.
    """

    name: str
    gates: tuple[str, ...]
    report_schema: str
    tools: tuple[dict[str, object], ...]
    progress_steps: tuple[str, ...]
    size: int
    shared_rules: bool = True
    worktree: bool = False

    def waves(self) -> list[list[str]]:
        """Group the tool steps by when they can start.

        A step with no `after` can start at once. A step with `after`
        starts when every step it names is done. Steps in one wave do
        not depend on each other, so the orchestrator may run them
        together.

        Returns:
            The waves in order, each a list of step names.
        """
        level: dict[str, int] = {}
        for step in self.tools:
            needs = [level[name] for name in step.get(AFTER, [])]
            level[str(step["step"])] = 1 + max(needs, default=-1)
        return [
            [name for name, at in level.items() if at == wave]
            for wave in range(1 + max(level.values(), default=-1))
        ]

    def required_tools(self) -> list[str]:
        """The tool names the role must have run.

        Returns:
            The first word or two of each required command.
        """
        return [
            _tool_name(str(step["command"]))
            for step in self.tools if step["required"]
        ]


def _tool_name(command: str) -> str:
    words = command.split()
    return " ".join(words[:2]) if words[0] == "make" else words[0]


def _check_after(name: str, tools: list[dict[str, object]]) -> None:
    # Each `after` names an earlier step, so no step waits in a loop.
    seen: set[str] = set()
    for step in tools:
        for earlier in step.get(AFTER, []):
            if earlier not in seen:
                message = (f"roles.json: {name}: {step['step']} comes "
                           f"after {earlier}, which is not listed before it")
                raise common.UsageError(message)
        seen.add(str(step["step"]))


def _role(name: str, record: dict[str, object]) -> Role:
    missing = [field for field in FIELDS if field not in record]
    if missing:
        message = f"roles.json: {name} has no {missing[0]}"
        raise common.UsageError(message)
    schema = str(record["report_schema"])
    if not (SCHEMAS / f"{schema}.json").is_file():
        message = f"roles.json: {name} names a missing schema: {schema}"
        raise common.UsageError(message)
    _check_after(name, record[TOOLS])
    return Role(
        name, tuple(record["gates"]), schema, tuple(record[TOOLS]),
        tuple(record["progress_steps"]), int(record["size"]),
        bool(record.get("shared_rules", True)),
        bool(record.get("worktree", False)),
    )


def load(path: Path = ROLES_FILE) -> dict[str, Role]:
    """Read every role.

    Args:
        path: The roles file.

    Returns:
        Each role, by name.

    Raises:
        UsageError: If the file cannot be read or a role is incomplete.
    """
    try:
        records = json.loads(path.read_text(encoding=ENCODING))
    except (OSError, ValueError) as error:
        message = f"cannot read {path.name}"
        raise common.UsageError(message) from error
    return {name: _role(name, record) for name, record in records.items()}


def get(name: str, path: Path = ROLES_FILE) -> Role:
    """Read one role.

    Args:
        name: The role.
        path: The roles file.

    Returns:
        The role.

    Raises:
        UsageError: If there is no such role.
    """
    roles = load(path)
    if name not in roles:
        message = f"unknown role: {name}. Roles: {', '.join(sorted(roles))}"
        raise common.UsageError(message)
    return roles[name]


def main(argv: Sequence[str] | None = None) -> int:
    """Print a role, or the names of the roles.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="roles", description=__doc__)
    parser.add_argument("role", nargs="?")
    parser.add_argument("--waves", action="store_true",
                        help="print the tool steps of the role by wave")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        roles = load()
        if arguments.role:
            roles = {arguments.role: get(arguments.role)}
    except common.UsageError as error:
        print(f"roles: {error}", file=sys.stderr)
        return EXIT_USAGE
    if arguments.waves and arguments.role:
        sys.stdout.write(common.render(roles[arguments.role].waves()))
        return EXIT_OK
    sys.stdout.write(common.render(
        {name: role.__dict__ for name, role in roles.items()}
        if arguments.role else sorted(roles)
    ))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
