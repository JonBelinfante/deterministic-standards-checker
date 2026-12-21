#!/usr/bin/env python3
# python-kind: script
"""Generate the tool map of each agent definition, and lint them.

Usage:
    python3 -B -m tools.agent_tools.agent_defs [--apply] [--root DIR]

Each definition in .claude/agents/ holds a generated block, "Tool map",
made from roles.json: for each step, the command. The check fails if a
block is missing or differs from what roles.json gives, if a definition
leaves out a tool its role must run, if it tells the agent to run a test
or coverage command by hand that a gate runs, if its report example has
other keys than its schema requires, or if it does not send the agent to
docs/agents/shared-rules.md. With --apply the blocks are rewritten and
the other problems are listed.

Exit codes:
    0  every definition is in order.
    1  there are problems, listed one to a line on standard output.
    2  roles.json or a definition cannot be read.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import re
import sys

from tools.agent_tools import common, roles

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_PROBLEMS = 1
EXIT_USAGE = 2
AGENTS = ".claude/agents"
DOCS = "docs/agents"
SHARED = "docs/agents/shared-rules.md"
LOG_HOOK = "hooks/log_tools.py"
NOTE = (
    "Generated from `tools/agent_tools/roles.json`: do not edit this "
    "section. Run `python3 -B -m tools.agent_tools.agent_defs --apply`."
)
# The section runs from its heading to the next heading of its level.
BLOCK = re.compile(r"^## Tool map\n.*?(?=^## |\Z)", re.DOTALL | re.MULTILINE)
# The form before 19 December 2026, which wrapped the section in two
# comments that the Markdown standard does not allow.
MARKED = re.compile(
    r"<!--\ tool-map:start\ .*?<!--\ tool-map:end\ -->",
    re.DOTALL | re.VERBOSE,
)
PLACEHOLDER = re.compile(r"\{(\w+)\}")
BY_HAND = re.compile(
    r"""
    \b(pytest
    | make\ py-(?:test|branch|run|complexity)
    | python3(?:\.\d+)?\ -B\ -m\ unittest
      (?!\ tools\.test_drift)
      (?!\ tools\.agent_tools\.tests\.test_flavours))
    """,
    re.VERBOSE,
)
KEY = re.compile(r'"(\w+)"\s*:')
NOT_ROLES = ("converter",)


def block(role: roles.Role) -> str:
    """Write the generated tool map of a role.

    Args:
        role: The role.

    Returns:
        The block, from its first marker to its last.
    """
    rows = [
        f"| {step['step']} | `{_plain(str(step['command']))}` | "
        f"{'yes' if step['required'] else 'if the task needs it'} |"
        for step in role.tools
    ]
    body = (
        ["| Step | Command | Required |", "| --- | --- | --- |", *rows]
        if rows else ["No repository tool is required for this role."]
    )
    parts = ["## Tool map", "", NOTE, "", *body, "", _progress(role)]
    return "\n".join(parts)


def _progress(role: roles.Role) -> str:
    steps = "\n".join(
        f"{number}. {text}"
        for number, text in enumerate(role.progress_steps, 1)
    )
    start = _plain(f"progress init TASK {role.name}")
    mark = _plain('progress done TASK STEP --file PATH --gate "RESULT"')
    return (
        f"Progress. Your steps are below. Start with `{start}`, which "
        f"shows the next step: if an earlier agent did some, carry on "
        f"there. After each step run `{mark}`.\n\n{steps}"
    )


def _plain(command: str) -> str:
    shown = PLACEHOLDER.sub(
        lambda found: found[1].upper().replace("_", "-"), command
    )
    first = shown.split()[0]
    prefix = "" if first == "make" else "python3 -B -m tools.agent_tools."
    return prefix + shown


def _top_keys(text: str) -> set[str]:
    # The keys at the first level of the first {...} in the text.
    found: set[str] = set()
    depth = 0
    for index, char in enumerate(text):
        depth += (char in "{[") - (char in "}]")
        match = KEY.match(text, index) if char == '"' else None
        if match and depth == 1:
            found.add(match[1])
        if depth == 0 and index:
            break
    return found


def _example(text: str) -> str:
    start = text.find('{"task"')
    return text[start:] if start >= 0 else ""


def _forms(schema: Path) -> tuple[set[str], set[str]]:
    # The keys a report must have, and every key it may have.
    record = json.loads(schema.read_text(encoding=ENCODING))
    return set(record.get("required", [])), set(record.get("properties", []))


def _wiring(role: roles.Role, shown: str) -> list[str]:
    name = role.name
    found = []
    if role.worktree and LOG_HOOK not in shown:
        found.append(f"{name}: a worktree role must log its tools")
    if role.shared_rules and SHARED not in shown:
        found.append(f"{name}: does not send the agent to {SHARED}")
    return found


def _use_of_tools(role: roles.Role, shown: str) -> list[str]:
    name = role.name
    found = [
        f"{name}: does not name the tool {tool}"
        for tool in dict.fromkeys(role.required_tools())
        if tool not in shown
    ]
    return found + [
        f"{name}: runs {hand[1]} by hand, which a gate does"
        for hand in BY_HAND.finditer(shown)
    ]


def _problems(role: roles.Role, text: str, root: Path) -> list[str]:
    shown = BLOCK.sub("", text)
    found = []
    if block(role) not in text:
        found.append(f"{role.name}: the tool map is missing or out of date")
    found += _use_of_tools(role, shown) + _wiring(role, shown)
    schema = root / "tools/agent_tools/schemas" / f"{role.report_schema}.json"
    needed, allowed = _forms(schema)
    keys = _top_keys(_example(shown))
    if not needed <= keys <= allowed:
        found.append(
            f"{role.name}: the report example does not match its schema"
        )
    return found


def _with_block(role: roles.Role, text: str) -> str:
    text = MARKED.sub(lambda _: block(role), text)
    if BLOCK.search(text):
        return BLOCK.sub(lambda _: block(role) + "\n\n", text)
    marker = "\n## Your report"
    return text.replace(marker, f"\n{block(role)}\n{marker}", 1)


def _doc_problems(root: Path) -> list[str]:
    # The design document of each role names the tools it must run.
    found = []
    for name, role in roles.load().items():
        docs = sorted((root / DOCS).glob(f"[0-9][0-9]-{name}.md"))
        if not docs:
            found.append(f"{name}: no design document in {DOCS}/")
            continue
        text = docs[0].read_text(encoding=ENCODING)
        found += [
            f"{name}: its design document does not name the tool {tool}"
            for tool in dict.fromkeys(role.required_tools())
            if tool not in text
        ]
    return found


def run(root: Path, *, apply: bool) -> list[str]:
    """Check, or rewrite, every definition.

    Args:
        root: The root of the repository.
        apply: Rewrite the generated blocks first.

    Returns:
        The problems that remain, one to a line.

    Raises:
        UsageError: If a definition cannot be read.
    """
    found = []
    for name, role in roles.load().items():
        path = root / AGENTS / f"{name}.md"
        try:
            text = path.read_text(encoding=ENCODING)
        except (OSError, UnicodeDecodeError) as error:
            message = f"cannot read {AGENTS}/{name}.md"
            raise common.UsageError(message) from error
        if apply:
            text = _with_block(role, text)
            path.write_text(text, encoding=ENCODING)
        found += _problems(role, text, root)
    extra = {path.stem for path in (root / AGENTS).glob("*.md")}
    unknown = sorted(extra - set(roles.load()) - set(NOT_ROLES))
    found += [f"{name}: a definition with no role" for name in unknown]
    return found + _doc_problems(root)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(prog="agent_defs", description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        found = run(arguments.root, apply=arguments.apply)
    except common.UsageError as error:
        print(f"agent_defs: {error}", file=sys.stderr)
        return EXIT_USAGE
    sys.stdout.write("".join(f"{line}\n" for line in found))
    return EXIT_PROBLEMS if found else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
