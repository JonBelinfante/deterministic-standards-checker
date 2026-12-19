#!/usr/bin/env python3
# python-kind: script
"""Refuse a tool call that a flavour-building agent may not make.

Usage:
    python3 -B .claude/hooks/guard.py POLICY < call.json

This is a Claude Code PreToolUse hook. The call arrives as JSON on
standard input. What each policy refuses is tabled in
docs/agents/README.md. In short:

    clause-author     rule texts, golden samples and clause lists.
    corpus-author     the standard, its corpus plan and corpora.
    golden-protected  no writes to samples, rule texts or agent tools.
    rule-implementer  as golden-protected, and fenced into the checkout.
    verifier          fenced into the repository, and no writes.
    researcher        writes docs/design/, runs source_register.
    standard-drafter  writes docs/, runs rules_lint and source_register.
    proxy-tester      writes docs/design/, runs proxy_run, and reads
                      nothing held back.
    architect         writes docs/ but not the standard, runs plan_lint
                      and touchpoints.
    release-engineer  never tags, pushes, releases or installs.
    dod-auditor       writes only a flavour's definition of done.

The fence on Bash reads the command's text. It stops an agent that goes
looking for an answer, and would not stop one determined to get round
it.

Claude Code blocks a call only when a hook exits with 2. Any other
code lets the call go ahead (https://code.claude.com/docs/en/hooks,
read 16 December 2026). So everything this script does not positively
allow ends in 2, including its own failures, and it imports nothing
but the standard library.

Exit codes:
    0  the call is allowed.
    2  the call is refused, with the reason on standard error.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import importlib.util
import json
from pathlib import Path
import re
import sys
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_ALLOW = 0
EXIT_BLOCK = 2
FLAVOURS = "tools/agent_tools/flavours.json"
WRITES = ("Write", "Edit")
SEARCHES = ("Grep", "Glob")
READ = "Read"
BASH = "Bash"
COMMAND = "command"
READS = (READ, *SEARCHES)
GLOB = "Glob"
DOCS = "docs"
DESIGN = "design"
TOOLS = "tools"
APPROVED = "rules-approved.json"
STANDARD_END = "-standard.md"
SHARED_FOLDERS = (("testdata", "golden"), (TOOLS, "clauses"))
PROTECTED = (*SHARED_FOLDERS, (TOOLS, "agent_tools"))
SLASH = "/"
CLAUDE = ".claude/"
FREEZES = ".agent/"
# .claude/ itself, but not a checkout inside .claude/worktrees/.
CLAUDE_FILES = re.compile(r"/\.claude/(?!worktrees/)")
ESCAPES = ("..", "{")
ROOTED = ("/", "~")
CLAUSE_AUTHOR = "clause-author"
CORPUS_AUTHOR = "corpus-author"
CORPUS_FOLDERS = (("corpus",), ("testdata", "comfort"))
CORPUS_PLAN_END = "corpus-plan.md"
RELEASER = "release-engineer"
AUDITOR = "dod-auditor"
DONE_FILE = "definition-of-done.md"
GOLDEN_PROTECTED = "golden-protected"
IMPLEMENTER = "rule-implementer"
VERIFIER = "verifier"
RESEARCHER = "researcher"
DRAFTER = "standard-drafter"
PROXY = "proxy-tester"
ARCHITECT = "architect"
# Where each agent that works before there is code may write, under a
# flavour's folder, and the tools it may run. A new flavour is not in
# flavours.json yet, so a flavour's folder is any top folder that is
# not one of the repository's own.
STANDARD_PHASE = {
    RESEARCHER: ((DOCS, DESIGN), ("source_register",)),
    DRAFTER: ((DOCS,), ("rules_lint", "source_register check")),
    PROXY: ((DOCS, DESIGN), ("proxy_run",)),
    ARCHITECT: ((DOCS,), ("plan_lint", "touchpoints")),
}
NOT_FLAVOURS = (DOCS, TOOLS, "vendor", "survey")
HIDDEN = "."
HELD_BACK = "held-back"
PROXY_SET = (".agent", "real-files", "proxy")
# One run of one agent tool, with nothing the shell would act on.
TOOL_RUN = re.compile(
    r"""
    python3\ -B\ -m\ tools\.agent_tools\.
    ([^;&|`$<>\n\r()\\]+)  # the tool and its arguments
    """,
    re.VERBOSE,
)
POLICIES = (
    CLAUSE_AUTHOR, CORPUS_AUTHOR, GOLDEN_PROTECTED, IMPLEMENTER, VERIFIER,
    RELEASER, AUDITOR, *STANDARD_PHASE,
)
# A source's address is recorded, never fetched. It may be quoted.
URL_ARGUMENT = re.compile(
    r"""
    (--url[ =])
    (?: 'https?://[^'\s]*' | "https?://[^"\s]*" | https?://[^'"\s]+ )
    (?=\s|$)
    """,
    re.VERBOSE,
)
PATH_PATTERNS = 2
NULL = "/dev/null"
INPUT = "tool_input"
CWD = "cwd"
PATH = "path"
FILE_PATH = "file_path"
HERE = "."
# A path that starts at the root of the disk, where a word can begin.
ABSOLUTE = re.compile(r"""(?:^|[\s"'=(:;|&<>])(/[^\s"'):;|&<>]*)""")
FORBIDDEN = (
    (re.compile(r"\.\."), ".. could leave the repository"),
    (re.compile(r"~|\$\{?HOME"), "the home folder is outside the repository"),
    (re.compile(r"\b(curl|wget|gh|pip3?)\b|https?://"),
     "you may not use the network"),
    (re.compile(r"\bgit\s+(clone|fetch|pull|remote)\b"),
     "you may not fetch another copy of the repository"),
    (re.compile(r"\.pyz\b|\bunzip\b"),
     "you may not run or open a built checker"),
)


def _folders(root: Path) -> list[Path]:
    text = (root / FLAVOURS).read_text(encoding=ENCODING)
    return [root / record["folder"] for record in json.loads(text).values()]


def _within(path: Path, folder: Path) -> bool:
    return path == folder or folder in path.parents


def _in_shared_folder(path: Path, root: Path) -> bool:
    shared: list[Path] = []
    for folder in _folders(root):
        shared += [folder.joinpath(*parts) for parts in SHARED_FOLDERS]
    return any(_within(path, folder) for folder in shared)


def _is_rule_text(path: Path, root: Path) -> bool:
    docs = [folder / DOCS for folder in _folders(root)]
    named = path.name == APPROVED or path.name.endswith(STANDARD_END)
    return named and path.parent in docs


def _pattern_problem(pattern: object) -> str:
    text = str(pattern or "")
    escapes = any(part in text for part in ESCAPES)
    if escapes or text.startswith(ROOTED):
        return (f"the pattern {text} could reach outside the folder: use "
                "a plain relative pattern, without .. or braces")
    return ""


def _filter_of(tool: str, given: dict[str, object]) -> object:
    # The part of a search that chooses file names.
    return given.get("pattern") if tool == GLOB else given.get("glob")


def _clause_write(path: Path, root: Path) -> str:
    if _in_shared_folder(path, root):
        return ""
    return ("you may write only under a flavour's testdata/golden/ "
            "and tools/clauses/")


def _clause_read(path: Path, root: Path) -> str:
    if _in_shared_folder(path, root) or _is_rule_text(path, root):
        return ""
    return ("you may read only a flavour's standard, its "
            "rules-approved.json, testdata/golden/ and tools/clauses/")


def _clause_author(
    tool: str, given: dict[str, object], path: Path, root: Path
) -> str:
    if tool in WRITES:
        return _clause_write(path, root)
    if tool not in (READ, *SEARCHES):
        return f"{tool} is not a tool this agent may use"
    searching = tool in SEARCHES
    problem = _pattern_problem(_filter_of(tool, given)) if searching else ""
    return problem or _clause_read(path, root)


def _in_corpus(path: Path, root: Path) -> bool:
    allowed: list[Path] = []
    for folder in _folders(root):
        allowed += [folder.joinpath(*parts) for parts in CORPUS_FOLDERS]
    return any(_within(path, folder) for folder in allowed)


def _corpus_read(path: Path, root: Path) -> bool:
    folders = _folders(root)
    standard = path.name.endswith(STANDARD_END) and path.parent in [
        folder / DOCS for folder in folders
    ]
    plan = path.name.endswith(CORPUS_PLAN_END) and path.parent in [
        folder / DOCS / DESIGN for folder in folders
    ]
    return standard or plan or _in_corpus(path, root)


def _corpus_author(
    tool: str, given: dict[str, object], path: Path, root: Path
) -> str:
    if tool in WRITES:
        inside = _in_corpus(path, root)
        return "" if inside else ("you may write only under a flavour's "
                                  "corpus/ and testdata/comfort/")
    if tool not in READS:
        return f"{tool} is not a tool this agent may use"
    searching = tool in SEARCHES
    problem = _pattern_problem(_filter_of(tool, given)) if searching else ""
    if problem or _corpus_read(path, root):
        return problem
    return ("you may read only a flavour's standard, its corpus plan, "
            "corpus/ and testdata/comfort/")


def _sibling(name: str) -> ModuleType:
    # Loaded when it is needed, so that a failure to load it is caught
    # by main and refuses the call.
    path = Path(__file__).with_name(f"{name}.py")
    spec = importlib.util.spec_from_file_location(f"guard_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _releaser(tool: str, call: dict[str, object]) -> str:
    given = call[INPUT]
    command = given.get(COMMAND) if isinstance(given, dict) else None
    if tool != BASH or not isinstance(command, str):
        return f"{tool} is not a tool this policy covers"
    if _sibling("verbs").outward(command):
        return ("you prepare a release and never make one: tagging, "
                "pushing, merging, releasing and installing are Jon's")
    return ""


def _auditor(tool: str, path: Path, root: Path) -> str:
    done = [folder / DOCS / DONE_FILE for folder in _folders(root)]
    if tool in WRITES and path in done:
        return ""
    return f"you may write only a flavour's docs/{DONE_FILE}"


def _protected_part(path: Path) -> str:
    # Compared without case: macOS opens TestData/ as testdata/. The
    # match is anywhere in the path, so another checkout's samples are
    # protected too.
    text = f"{path.as_posix()}/".casefold()
    names = [SLASH.join(parts) + SLASH for parts in PROTECTED]
    names += [f"{DOCS}/{APPROVED}/", FREEZES]
    found = [name for name in names if f"/{name}" in text]
    if CLAUDE_FILES.search(text):
        found.append(CLAUDE)
    return "".join(found[:1]).rstrip(SLASH)


def _golden_protected(tool: str, path: Path, checkout: Path) -> str:
    if tool not in WRITES:
        return f"{tool} is not a tool this policy covers"
    if not _within(path, checkout):
        return f"you may write only inside your own checkout, {checkout}"
    found = _protected_part(path)
    if found:
        return (f"you may not change {found}. If you believe a sample or "
                "a rule text is wrong, report it as a reading")
    return ""


def _command_problem(
    command: str, root: Path, checks: int | None = None
) -> str:
    for pattern, reason in FORBIDDEN[:checks]:
        if pattern.search(command):
            return reason
    for found in ABSOLUTE.finditer(command):
        name = found[1]
        if name != NULL and not _within(Path(name).resolve(), root):
            return f"{name} is outside the repository"
    return ""


def _read_target(tool: str, given: dict[str, object]) -> str:
    # What the call reads. A search with no path runs in the working
    # folder, and a read that names no file is treated as outside.
    searching = tool in SEARCHES
    name = given.get(PATH if searching else FILE_PATH)
    return str(name or (HERE if searching else SLASH))


def _fenced_read(tool: str, call: dict[str, object], root: Path) -> str:
    given = call[INPUT]
    if not isinstance(given, dict):
        return f"{tool} has no input"
    searching = tool in SEARCHES
    problem = _pattern_problem(_filter_of(tool, given)) if searching else ""
    path = (Path(str(call[CWD])) / _read_target(tool, given)).resolve()
    inside = _within(path, root) or (
        tool == READ and _sibling("briefs").is_brief(path, root)
    )
    if not (problem or inside):
        problem = f"{path} is outside the repository"
    return problem


def _fenced(tool: str, call: dict[str, object], root: Path) -> str:
    if tool in READS:
        return _fenced_read(tool, call, root)
    given = call[INPUT]
    command = given.get(COMMAND) if isinstance(given, dict) else None
    if tool != BASH or not isinstance(command, str):
        return f"{tool} is not a tool this agent may use"
    if not _within(Path(str(call[CWD])).resolve(), root):
        return "your working folder is outside the repository"
    return _command_problem(command, root)


def _flavour_parts(path: Path, root: Path) -> tuple[str, ...]:
    # The path below a flavour's folder, or nothing if it is not in one.
    if root not in path.parents:
        return ()
    top, *rest = path.relative_to(root).parts
    own = top in NOT_FLAVOURS or top.startswith(HIDDEN)
    return () if own else tuple(rest)


def _phase_write(policy: str, path: Path, root: Path) -> str:
    name = path.name.casefold()
    approved = name == APPROVED or name.endswith(STANDARD_END)
    if policy == ARCHITECT and approved:
        return "the standard is approved, and you may not change it"
    allowed = STANDARD_PHASE[policy][0]
    parts = _flavour_parts(path, root)
    if parts[:len(allowed)] == allowed and len(parts) > len(allowed):
        return ""
    return f"you may write only in a flavour's {SLASH.join(allowed)}/"


def _phase_bash(policy: str, command: str, root: Path) -> str:
    found = TOOL_RUN.fullmatch(command.strip())
    tools = STANDARD_PHASE[policy][1]
    words = found[1].split() if found else []
    named = any(
        words[:len(tool.split())] == tool.split() for tool in tools
    )
    if not named:
        allowed = " or ".join(tools)
        return (f"the only command you may run is {allowed}, on its own, "
                "as python3 -B -m tools.agent_tools.NAME")
    paths = URL_ARGUMENT.sub(r"\1URL", command)
    return _command_problem(paths, root, PATH_PATTERNS)


def _proxy_read(tool: str, call: dict[str, object], root: Path) -> str:
    given = call[INPUT]
    name = _read_target(tool, given if isinstance(given, dict) else {})
    path = (Path(str(call[CWD])) / name).resolve()
    if HELD_BACK in f"{path} {given}".casefold():
        return "the held-back files are kept for validating the checker"
    if tool == READ:
        return ""
    searchable = _within(path, root.joinpath(*PROXY_SET))
    if searchable or _flavour_parts(path, root)[:1] == (DOCS,):
        return ""
    return "search only in a flavour's docs/ or in .agent/real-files/proxy/"


def _phase_read(
    policy: str, tool: str, call: dict[str, object], root: Path
) -> str:
    problem = _fenced_read(tool, call, root)
    if problem or policy != PROXY:
        return problem
    return _proxy_read(tool, call, root)


def _phase(policy: str, tool: str, call: dict[str, object], root: Path) -> str:
    given = call[INPUT]
    command = given.get(COMMAND) if isinstance(given, dict) else None
    path = _path_of(tool, call) if tool in WRITES else None
    if path is not None:
        problem = _phase_write(policy, path, root)
    elif tool in READS:
        problem = _phase_read(policy, tool, call, root)
    elif tool == BASH and isinstance(command, str):
        problem = _phase_bash(policy, command, root)
    else:
        problem = f"{tool} is not a tool this agent may use, or names no path"
    return problem


def _path_of(tool: str, call: dict[str, object]) -> Path | None:
    given = call[INPUT]
    if not isinstance(given, dict):
        return None
    name = given.get(PATH if tool in SEARCHES else FILE_PATH)
    if not isinstance(name, str) or not name:
        return None
    return (Path(str(call[CWD])) / name).resolve()


def _by_path(
    policy: str, tool: str, call: dict[str, object], root: Path
) -> str:
    path = _path_of(tool, call)
    if path is None:
        problem = f"{tool} must name a path"
    elif policy == CLAUSE_AUTHOR:
        problem = _clause_author(tool, call[INPUT], path, root)
    elif policy == CORPUS_AUTHOR:
        problem = _corpus_author(tool, call[INPUT], path, root)
    elif policy == AUDITOR:
        problem = _auditor(tool, path, root)
    else:
        checkout = Path(str(call[CWD])).resolve()
        problem = _golden_protected(tool, path, checkout)
    return problem


def _decide(policy: str, text: str, root: Path) -> str:
    # The reason to refuse the call, or nothing to allow it.
    call = json.loads(text)
    root = _sibling("briefs").worktree_of(Path(str(call[CWD])), root)
    tool = str(call["tool_name"])
    fenced = policy == VERIFIER or (
        policy == IMPLEMENTER and tool not in WRITES
    )
    if policy in STANDARD_PHASE:
        problem = _phase(policy, tool, call, root)
    elif policy == RELEASER:
        problem = _releaser(tool, call)
    elif fenced:
        problem = _fenced(tool, call, root)
    else:
        problem = _by_path(policy, tool, call, root)
    return problem


def main(argv: Sequence[str] | None = None, root: Path = ROOT) -> int:
    """Allow or refuse the tool call on standard input.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.
        root: The root of the repository.

    Returns:
        The exit code.

    Raises:
        SystemExit: With the blocking code, if the call could not be
            judged.
    """
    parser = argparse.ArgumentParser(
        prog="guard", description="Allow or refuse one tool call."
    )
    parser.add_argument("policy", choices=POLICIES)
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        reason = _decide(arguments.policy, sys.stdin.read(), root.resolve())
    except Exception as error:
        print(f"Refused: the call could not be checked ({error!r}).",
              file=sys.stderr)
        raise SystemExit(EXIT_BLOCK) from error
    if reason:
        print(f"Refused: {reason}.", file=sys.stderr)
        return EXIT_BLOCK
    return EXIT_ALLOW


if __name__ == "__main__":
    sys.exit(main())
