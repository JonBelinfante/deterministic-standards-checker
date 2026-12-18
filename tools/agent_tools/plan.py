# python-kind: library
"""Read the task tables of a delivery plan.

A task table is a table with the columns ID, Depends on and Done when.
What a task is called is in the column Task, or in Commit in the older
plans. A task is finished when a table with the columns ID and Done has
a row for it.
"""

from __future__ import annotations

__all__ = [
    "Plan", "Task", "add_status", "batches", "overlaps", "paths_of", "read",
    "ready", "warnings",
]

from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
import heapq
import re

BAR = "|"
RULER_CHARACTERS = set("|-: ")
ID = "ID"
DEPENDS = "Depends on"
DONE_WHEN = "Done when"
DONE = "Done"
TASK_COLUMNS = {ID, DEPENDS, DONE_WHEN}
NAMES = ("Task", "Commit")
NONE = "none"
JON = "Jon"
NOT_DONE = ("", "no")
CELL_BREAK = re.compile(r"(?<!\\)\|")
RANGE = re.compile(r"(\S+) to (\S+)")
NUMBERED = re.compile(r"(.*?)(\d+)")
DIGITS = re.compile(r"(\d+)")
PATH = re.compile(r"`([^`\s]+/[^`\s]*)`")
MAKE_TARGET = re.compile(r"\btargets?\s+`make\s+[\w-]+`")
COMMAND_ONLY = re.compile(r"^`[^`]+`\.?$")
MIN_WORDS = 8
SLASH = "/"


@dataclass(frozen=True)
class Task:
    """One row of a task table.

    Attributes:
        name: The task ID.
        line: The line of the plan the row is on.
        text: What the task is.
        done_when: How to tell that it is finished.
        depends: The tasks it waits for, ranges written out, sorted.
        jon: Whether it also waits for Jon.
    """

    name: str
    line: int
    text: str
    done_when: str
    depends: tuple[str, ...]
    jon: bool


@dataclass(frozen=True)
class Plan:
    """What a delivery plan says about its tasks.

    Attributes:
        tasks: The tasks, in the order of the document.
        done: The IDs that a status table marks as finished.
        problems: What stops the plan from being run, sorted.
        order: The IDs in dependency order, ties broken by ID with
            numbers compared as numbers. A task in a cycle is left out.
    """

    tasks: tuple[Task, ...]
    done: frozenset[str]
    problems: tuple[str, ...]
    order: tuple[str, ...]


def _cells(line: str) -> list[str]:
    parts = CELL_BREAK.split(line.strip())[1:]
    if parts and not parts[-1].strip():
        parts.pop()
    return [part.replace("\\|", BAR).strip() for part in parts]


def _blocks(markdown: str) -> Iterator[list[tuple[int, str]]]:
    block: list[tuple[int, str]] = []
    for number, line in enumerate(markdown.splitlines(), 1):
        if line.lstrip().startswith(BAR):
            block.append((number, line))
        elif block:
            yield block
            block = []
    if block:
        yield block


def _is_table(block: list[tuple[int, str]]) -> bool:
    return len(block) > 1 and set(block[1][1].strip()) <= RULER_CHARACTERS


def _row(
    header: list[str], number: int, line: str, problems: list[str]
) -> Iterator[tuple[int, dict[str, str]]]:
    values = _cells(line)
    if len(values) == len(header):
        yield number, {name: values[at] for at, name in enumerate(header)}
    else:
        problems.append(
            f"line {number}: the row has {len(values)} cells, not "
            f"{len(header)} (write a bar inside a cell as \\|)"
        )


def _rows(
    markdown: str, problems: list[str]
) -> Iterator[tuple[int, dict[str, str]]]:
    # Every row of every table that names tasks by ID.
    for block in filter(_is_table, _blocks(markdown)):
        header = _cells(block[0][1])
        rows = block[2:] if ID in header else []
        for number, line in rows:
            yield from _row(header, number, line, problems)


def _natural(name: str) -> list[tuple[int, str]]:
    return [
        (int(part), "") if part.isdigit() else (-1, part)
        for part in DIGITS.split(name)
    ]


def _ends(first: str, last: str) -> tuple[str, range]:
    # The prefix the two IDs share, and the numbers from first to last.
    low, high = NUMBERED.fullmatch(first), NUMBERED.fullmatch(last)
    if not low or not high or low[1] != high[1]:
        return "", range(0)
    return low[1], range(int(low[2]), int(high[2]) + 1)


def _between(first: str, last: str, known: set[str]) -> list[str] | None:
    # The IDs from first to last, or nothing if that is not a range.
    prefix, numbers = _ends(first, last)
    names = [f"{prefix}{number}" for number in numbers]
    return names if names and set(names) <= known else None


def _one_dependency(item: str, known: set[str]) -> list[str] | None:
    if item in known:
        return [item]
    found = RANGE.fullmatch(item)
    return _between(found[1], found[2], known) if found else None


def _depends(
    number: int, row: dict[str, str], known: set[str], problems: list[str]
) -> tuple[str, ...]:
    depends: set[str] = set()
    for item in row[DEPENDS].split(","):
        word = item.strip()
        found = [] if word in (NONE, JON) else _one_dependency(word, known)
        if found is None:
            problems.append(
                f"line {number}: {row[ID]} depends on \"{word}\", which is "
                "not a task ID, a range of task IDs, none or Jon"
            )
        depends.update(found or [])
    return tuple(sorted(depends))


def _task(
    number: int, row: dict[str, str], known: set[str], problems: list[str]
) -> Task:
    depends = _depends(number, row, known, problems)
    if not row[DONE_WHEN]:
        problems.append(f"line {number}: {row[ID]} has no \"Done when\"")
    text = "".join(row.get(name, "") for name in NAMES)
    items = [item.strip() for item in row[DEPENDS].split(",")]
    return Task(row[ID], number, text, row[DONE_WHEN], depends, JON in items)


def _release(
    name: str, waiting: dict[str, set[str]]
) -> Iterator[tuple[list[tuple[int, str]], str]]:
    # The tasks that were waiting for this one and now wait for nothing.
    for other, deps in waiting.items():
        freed = deps == {name}
        deps.discard(name)
        if freed:
            yield _natural(other), other


def _order(tasks: Sequence[Task], problems: list[str]) -> tuple[str, ...]:
    waiting = {task.name: set(task.depends) for task in tasks}
    ready = [
        (_natural(name), name) for name, deps in waiting.items() if not deps
    ]
    heapq.heapify(ready)
    order: list[str] = []
    while ready:
        name = heapq.heappop(ready)[1]
        order.append(name)
        for item in _release(name, waiting):
            heapq.heappush(ready, item)
    stuck = sorted(set(waiting) - set(order), key=_natural)
    if stuck:
        names = ", ".join(stuck)
        problems.append(f"in a dependency cycle, or waiting on one: {names}")
    return tuple(order)


def _unique(
    rows: Sequence[tuple[int, dict[str, str]]], problems: list[str]
) -> list[tuple[int, dict[str, str]]]:
    first: dict[str, tuple[int, dict[str, str]]] = {}
    for number, row in rows:
        kept = first.setdefault(row[ID], (number, row))
        if kept[0] != number:
            problems.append(
                f"line {number}: {row[ID]} is already on line {kept[0]}"
            )
    return list(first.values())


def _done(rows: Sequence[tuple[int, dict[str, str]]]) -> frozenset[str]:
    return frozenset(
        row[ID] for _, row in rows
        if row.get(DONE, "").casefold() not in NOT_DONE
    )


def read(markdown: str) -> Plan:
    """Read the tasks of a delivery plan and check them.

    Args:
        markdown: The text of the plan.

    Returns:
        The tasks, what is finished, the problems and the order.
    """
    problems: list[str] = []
    rows = list(_rows(markdown, problems))
    found = _unique(
        [pair for pair in rows if set(pair[1]) >= TASK_COLUMNS], problems
    )
    known = {row[ID] for _, row in found}
    tasks = tuple(_task(number, row, known, problems) for number, row in found)
    if not tasks and not problems:
        problems.append(
            "no task table: a task table has the columns ID, Task, "
            "Depends on and Done when"
        )
    order = _order(tasks, problems)
    return Plan(tasks, _done(rows), tuple(sorted(problems)), order)


def add_status(markdown: str, task: str, when: str) -> str:
    """Add the row that marks a task done.

    The row goes at the end of the status table, the table with the
    columns ID and Done and no others.

    Args:
        markdown: The text of the plan.
        task: The task ID.
        when: What to write in the Done column, such as a date.

    Returns:
        The text of the plan with the row added.

    Raises:
        ValueError: If there is no status table, or the task already has
            a row in it.
    """
    lines = markdown.split("\n")
    for block in filter(_is_table, _blocks(markdown)):
        if _cells(block[0][1]) != [ID, DONE]:
            continue
        if any(_cells(line)[0] == task for _, line in block[2:]):
            message = f"{task} already has a row in the status table"
            raise ValueError(message)
        lines.insert(block[-1][0], f"| {task} | {when} |")
        return "\n".join(lines)
    message = "the plan has no status table (the columns ID and Done)"
    raise ValueError(message)


def paths_of(task: Task) -> frozenset[str]:
    """List the paths that a task's text names.

    A task that adds a Makefile target ("the target `make py-docs`")
    names the Makefile of the folder its other paths are mostly in.

    Args:
        task: The task.

    Returns:
        The paths written in backticks in the Task column, which is
        what the task does, and an implied Makefile. Where it only
        reads is not told apart, so the answer is more than the files
        the task writes.
    """
    found = set(PATH.findall(task.text))
    folders = Counter(name.split(SLASH)[0] for name in found)
    if MAKE_TARGET.search(task.text) and folders:
        found.add(f"{folders.most_common(1)[0][0]}{SLASH}Makefile")
    return frozenset(found)


def _same_place(first: str, second: str) -> bool:
    # A folder holds the files in it.
    return (
        first == second
        or (first.endswith(SLASH) and second.startswith(first))
        or (second.endswith(SLASH) and first.startswith(second))
    )


def overlaps(first: Task, second: Task) -> list[str]:
    """List the paths that two tasks both name.

    Args:
        first: One task.
        second: Another.

    Returns:
        The paths of the first that are the same as, or inside, or
        hold, a path of the second; sorted.
    """
    others = paths_of(second)
    return sorted(
        name for name in paths_of(first)
        if any(_same_place(name, other) for other in others)
    )


def ready(found: Plan, *, jon: bool = False) -> list[Task]:
    """List the tasks that can start now.

    Args:
        found: The plan.
        jon: Whether to include tasks that wait for Jon.

    Returns:
        The tasks that are not done, whose dependencies are all done,
        in the order of the plan's dependency order.
    """
    by_name = {task.name: task for task in found.tasks}
    return [
        by_name[name] for name in found.order
        if name not in found.done
        and all(other in found.done for other in by_name[name].depends)
        and (jon or not by_name[name].jon)
    ]


def batches(tasks: Sequence[Task]) -> list[list[str]]:
    """Group tasks so that no two in a group name the same path.

    Args:
        tasks: The tasks, in the order to start them.

    Returns:
        The groups of task IDs. Each task goes in the first group that
        it does not overlap, so a group can run in parallel.
    """
    groups: list[list[Task]] = []
    for task in tasks:
        fits = [
            group for group in groups
            if not any(overlaps(task, other) for other in group)
        ]
        if fits:
            fits[0].append(task)
        else:
            groups.append([task])
    return [[task.name for task in group] for group in groups]


def warnings(found: Plan) -> list[str]:
    """List what makes a task a poor unit of work.

    Args:
        found: The plan.

    Returns:
        A line for each task that is only a command, or whose text is
        under eight words. Such a task is better merged into one next
        to it, or done by the orchestrator, than given to an agent.
    """
    lines = []
    for task in found.tasks:
        if COMMAND_ONLY.match(task.text.strip()):
            lines.append(f"{task.name}: only a command: merge it into a task "
                         "next to it, or run it without an agent")
        elif len(task.text.split()) < MIN_WORDS:
            lines.append(f"{task.name}: under {MIN_WORDS} words: merge it "
                         "into a task next to it")
    return lines
