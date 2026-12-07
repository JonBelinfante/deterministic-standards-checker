# python-kind: library
"""Find runs of statements that repeat, in one file or across files.

Each list of statements (a body, an `else` or a `finally`) is a
sequence of per-statement fingerprints at the `ALL` level. Two places
that start with the same pair of statements, or with the same large
statement, are seeds. Each seed is grown forwards while the statements
stay alike, from a start where the statements before them differ, so
each repeated run is found once at its longest.

A run is kept when it spans at least `min_lines` lines and `min_nodes`
syntax nodes. Places with the same fingerprint for the whole run form a
group. A group whose every place lies inside a place of a larger group
is left out, so a repeated function is not reported again for each part
of its body.
"""

__all__ = ["MIN_LINES", "MIN_NODES", "Group", "Place", "Thresholds", "find"]

import ast
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
import itertools

from survey.files import Module
from survey.fingerprint import (
    ALL,
    EXACT,
    NAMES,
    VALUES,
    fingerprint,
    statement_lists,
)

MIN_LINES = 6
MIN_NODES = 40
KINDS = {
    EXACT: "identical",
    VALUES: "values differ",
    NAMES: "names differ",
    ALL: "calls differ",
}


@dataclass(frozen=True)
class Thresholds:
    """The smallest run that counts as repeated.

    Attributes:
        min_lines: The fewest lines a run spans.
        min_nodes: The fewest syntax nodes in a run.
    """

    min_lines: int = MIN_LINES
    min_nodes: int = MIN_NODES


@dataclass(frozen=True)
class Run:
    """One list of statements and the fingerprint of each statement.

    Attributes:
        module: The file the list is in.
        statements: The statements, without docstrings.
        keys: The digest of each statement at the `ALL` level.
        nodes: The number of nodes of each statement.
    """

    module: Module
    statements: list[ast.stmt]
    keys: tuple[str, ...]
    nodes: tuple[int, ...]


@dataclass(frozen=True, order=True)
class Place:
    """A run of statements in one list.

    Attributes:
        run: The index of the list.
        start: The index of the first statement.
        count: The number of statements.
    """

    run: int
    start: int
    count: int


@dataclass(frozen=True)
class Span:
    """Where a place is in its file.

    Attributes:
        path: The path relative to the root.
        group: The path argument the file was found under.
        first: The first line, counted from 1.
        last: The last line.
    """

    path: str
    group: str
    first: int
    last: int


@dataclass(frozen=True)
class Group:
    """Places whose statements have the same shape.

    Attributes:
        kind: How the places differ: `identical`, `values differ`,
            `names differ` or `calls differ`.
        scope: `file`, `package` or `across`.
        lines: The lines spanned by the first place.
        nodes: The syntax nodes of the first place.
        spans: Where each place is, in order.
    """

    kind: str
    scope: str
    lines: int
    nodes: int
    spans: tuple[Span, ...]


def runs_of(modules: Sequence[Module]) -> list[Run]:
    """Fingerprint every statement of every measured file.

    Args:
        modules: The files of the survey.

    Returns:
        One run for each list of statements, in file order.
    """
    found = []
    for module in modules:
        if module.measured and module.tree is not None:
            for statements in statement_lists(module.tree):
                prints = [fingerprint([item], ALL) for item in statements]
                found.append(Run(
                    module,
                    statements,
                    tuple(item.digest for item in prints),
                    tuple(item.nodes for item in prints),
                ))
    return found


def statement_lines(statement: ast.stmt) -> int:
    """Count the lines a statement spans.

    Args:
        statement: The statement.

    Returns:
        The number of lines from its first to its last.
    """
    return (statement.end_lineno or statement.lineno) - statement.lineno + 1


def seeds(
    runs: list[Run], limits: Thresholds
) -> dict[tuple[str, ...], list[tuple[int, int]]]:
    """Index the starts of every pair of statements and large statement.

    Args:
        runs: The lists of statements.
        limits: The smallest run that counts.

    Returns:
        The places that start with each pair or large statement.
    """
    found: dict[tuple[str, ...], list[tuple[int, int]]] = defaultdict(list)
    for index, run in enumerate(runs):
        for start, key in enumerate(run.keys):
            if start + 1 < len(run.keys):
                found[(key, run.keys[start + 1])].append((index, start))
            if statement_lines(run.statements[start]) >= limits.min_lines:
                found[(key,)].append((index, start))
    return found


def grow(
    runs: list[Run], first: tuple[int, int], second: tuple[int, int]
) -> int:
    """Measure the longest run alike from two starts.

    Args:
        runs: The lists of statements.
        first: The list and start of the first place.
        second: The list and start of the second, after the first.

    Returns:
        The number of statements alike, or 0 when the statements before
        both starts are alike too, so a longer run holds this one.
    """
    (left, here), (right, there) = first, second
    keys, others = runs[left].keys, runs[right].keys
    if here > 0 and there > 0 and keys[here - 1] == others[there - 1]:
        return 0
    count = 0
    while (
        here + count < len(keys)
        and there + count < len(others)
        and keys[here + count] == others[there + count]
    ):
        count += 1
    if left == right:
        count = min(count, there - here)
    return count


def span(runs: list[Run], place: Place) -> Span:
    """Give where a place is in its file.

    Args:
        runs: The lists of statements.
        place: The place.

    Returns:
        Its path, group and lines.
    """
    run = runs[place.run]
    head = run.statements[place.start]
    tail = run.statements[place.start + place.count - 1]
    last = tail.end_lineno or tail.lineno
    return Span(run.module.path, run.module.group, head.lineno, last)


def large_enough(runs: list[Run], place: Place, limits: Thresholds) -> bool:
    """Say whether a place is at least the smallest run that counts.

    Args:
        runs: The lists of statements.
        place: The place.
        limits: The smallest run that counts.

    Returns:
        True when the place spans enough lines and nodes.
    """
    where = span(runs, place)
    end = place.start + place.count
    nodes = sum(runs[place.run].nodes[place.start:end])
    lines = where.last - where.first + 1
    return lines >= limits.min_lines and nodes >= limits.min_nodes


def places(runs: list[Run], limits: Thresholds) -> set[Place]:
    """Find every longest run that repeats and is large enough.

    Args:
        runs: The lists of statements.
        limits: The smallest run that counts.

    Returns:
        The places of every repeated run.
    """
    found: set[Place] = set()
    for starts in seeds(runs, limits).values():
        for first, second in itertools.combinations(starts, 2):
            count = grow(runs, first, second)
            pair = (Place(*first, count), Place(*second, count))
            if count and all(
                large_enough(runs, item, limits) for item in pair
            ):
                found.update(pair)
    return found


def statements_of(runs: list[Run], place: Place) -> list[ast.stmt]:
    """Give the statements of a place.

    Args:
        runs: The lists of statements.
        place: The place.

    Returns:
        The statements, in order.
    """
    end = place.start + place.count
    return runs[place.run].statements[place.start:end]


def apart(found: list[Place]) -> list[Place]:
    """Drop each place that overlaps an earlier one in the same list.

    Args:
        found: The places, sorted.

    Returns:
        The places that do not overlap.
    """
    kept: list[Place] = []
    for place in found:
        overlaps = kept and kept[-1].run == place.run and (
            kept[-1].start + kept[-1].count > place.start
        )
        if not overlaps:
            kept.append(place)
    return kept


def kind_of(runs: list[Run], members: list[Place]) -> str:
    """Say how the places of a group differ.

    Args:
        runs: The lists of statements.
        members: The places of the group.

    Returns:
        The kind of the finest level at which every place is alike.
    """
    for level in (EXACT, VALUES, NAMES):
        digests = {
            fingerprint(statements_of(runs, item), level).digest
            for item in members
        }
        if len(digests) == 1:
            return KINDS[level]
    return KINDS[ALL]


def scope_of(spans: tuple[Span, ...]) -> str:
    """Say how far apart the places of a group are.

    Args:
        spans: Where each place is.

    Returns:
        `file` when all are in one file, `package` when all are under
        one path argument, else `across`.
    """
    if len({item.path for item in spans}) == 1:
        return "file"
    if len({item.group for item in spans}) == 1:
        return "package"
    return "across"


def make_group(runs: list[Run], members: list[Place]) -> Group:
    """Describe a group of places.

    Args:
        runs: The lists of statements.
        members: The places, sorted, at least two.

    Returns:
        The group.
    """
    spans = tuple(sorted(
        (span(runs, item) for item in members),
        key=lambda item: (item.path.encode("utf-8"), item.first),
    ))
    head = members[0]
    end = head.start + head.count
    nodes = sum(runs[head.run].nodes[head.start:end])
    lines = spans[0].last - spans[0].first + 1
    return Group(kind_of(runs, members), scope_of(spans), lines, nodes, spans)


def inside(item: Span, kept: list[Span]) -> bool:
    """Say whether a span lies within any span already kept.

    Args:
        item: The span.
        kept: The spans of the groups already kept.

    Returns:
        True when one kept span holds it.
    """
    return any(
        other.path == item.path
        and other.first <= item.first
        and item.last <= other.last
        for other in kept
    )


def outermost(groups: list[Group]) -> list[Group]:
    """Leave out each group that lies wholly inside larger groups.

    Args:
        groups: The groups, largest first.

    Returns:
        The groups kept, in the same order.
    """
    kept: list[Group] = []
    spans: list[Span] = []
    for group in groups:
        if not all(inside(item, spans) for item in group.spans):
            kept.append(group)
            spans.extend(group.spans)
    return kept


def group_order(group: Group) -> tuple[object, ...]:
    """Give the sort key of a group: largest first, then by place.

    Args:
        group: The group.

    Returns:
        The key.
    """
    head = group.spans[0]
    return (-group.lines, -group.nodes), head.path.encode("utf-8"), head.first


def find(modules: Sequence[Module], limits: Thresholds) -> list[Group]:
    """Find the groups of repeated runs in the measured files.

    Args:
        modules: The files of the survey.
        limits: The smallest run that counts.

    Returns:
        The groups, largest first.
    """
    runs = runs_of(modules)
    by_shape: dict[str, list[Place]] = defaultdict(list)
    for place in places(runs, limits):
        digest = fingerprint(statements_of(runs, place), ALL).digest
        by_shape[digest].append(place)
    return outermost(sorted(make_groups(runs, by_shape), key=group_order))


def make_groups(
    runs: list[Run], by_shape: dict[str, list[Place]]
) -> list[Group]:
    """Make a group of the places of each shape that do not overlap.

    Args:
        runs: The lists of statements.
        by_shape: The places with each fingerprint.

    Returns:
        A group for each shape with two places or more apart.
    """
    groups = []
    for members in by_shape.values():
        separate = apart(sorted(members))
        if len(separate) > 1:
            groups.append(make_group(runs, separate))
    return groups
