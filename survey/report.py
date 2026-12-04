# python-kind: library
"""Turn what the survey found into numbers, JSON and Markdown.

Rates are per 1,000 lines of code, and shares are per cent of them, each
with one decimal place. They are worked out with whole numbers and
written as text, so the output holds no floating-point value and is the
same on every machine.
"""

__all__ = [
    "PER_THOUSAND",
    "TOTAL",
    "Survey",
    "as_json",
    "as_markdown",
    "decimal",
    "document",
    "summary",
    "tenths",
]

from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import asdict, dataclass
import itertools
import json

from survey import __version__
from survey.candidates import Candidate
from survey.duplicates import Group, Thresholds
from survey.existing import CATEGORIES, Finding
from survey.files import Module
from survey.unused import Unused

EXAMPLES = 10
TOTAL = "(all)"
PER_CENT = 100
PER_THOUSAND = 1000
TENTHS = 10
LINES = "lines"
FILES = "files"
TEXT_LINES = "text_lines"
UNUSED = "unused_definitions"
TEST_ONLY = "test_only"
PARAMETERS = "unused_parameters"
UNREACHABLE = "unreachable"
CANDIDATES = "candidates"
WITHIN = "repeated_within"
ACROSS = "repeated_across"
FINDINGS = "findings"
RATE = "_per_kloc"
SHARE = "_percent"
RATED = (
    UNUSED,
    TEST_ONLY,
    PARAMETERS,
    UNREACHABLE,
    CANDIDATES,
    FINDINGS,
    *(f"{FINDINGS}_{name}" for name in CATEGORIES),
)
SIZE_COLUMNS = (
    (FILES, "Files"),
    (TEXT_LINES, "Lines"),
    (LINES, "Code lines"),
    (WITHIN + SHARE, "Repeated in package %"),
    (ACROSS + SHARE, "Repeated only across packages %"),
    (UNUSED, "Unused definitions"),
    (TEST_ONLY, "Used only by tests"),
    (PARAMETERS, "Unused parameters"),
    (UNREACHABLE, "Unreachable"),
)
RATE_COLUMNS = (
    (FINDINGS + RATE, "All findings"),
    (f"{FINDINGS}_unused{RATE}", "Unused"),
    (f"{FINDINGS}_performance{RATE}", "Performance"),
    (f"{FINDINGS}_idiom{RATE}", "Idiom"),
    (CANDIDATES + RATE, "Candidates"),
)

type Lines = set[tuple[str, int]]


@dataclass(frozen=True)
class Survey:
    """Everything one survey found.

    Attributes:
        modules: The files read.
        limits: The smallest run that counts as repeated.
        groups: The groups of repeated runs.
        unused: The unused definitions, parameters and statements.
        findings: The findings of the standard.
        candidates: The places that match a candidate pattern.
    """

    modules: tuple[Module, ...]
    limits: Thresholds
    groups: list[Group]
    unused: Unused
    findings: list[Finding]
    candidates: list[Candidate]


def document(lines: Sequence[str]) -> str:
    """Join the lines of a document, with a final newline.

    Args:
        lines: The lines.

    Returns:
        The text.
    """
    return "".join(f"{line}\n" for line in lines)


def decimal(value: int) -> str:
    """Write a whole number of tenths with one decimal place.

    Args:
        value: The number of tenths, at least 0.

    Returns:
        The text, such as `12.5` for 125.
    """
    whole, tenth = divmod(value, TENTHS)
    return f"{whole}.{tenth}"


def tenths(count: int, whole: int, scale: int) -> str:
    """Give `count / whole * scale` with one decimal place.

    Args:
        count: The count.
        whole: What it is out of.
        scale: 100 for per cent, 1000 for per 1,000.

    Returns:
        The rate as text, rounded half up, or `0.0` when `whole` is 0.
    """
    if whole == 0:
        return decimal(0)
    return decimal((count * scale * TENTHS * 2 + whole) // (whole * 2))


def place_lines(
    group: Group, code: dict[str, frozenset[int]]
) -> Iterator[tuple[bool, Lines]]:
    """Give the lines of code of each place of a group.

    Args:
        group: The group.
        code: The lines of code of each file.

    Yields:
        True when another place of the group is in the same package,
        and the path and line of each line of code of the place.
    """
    counts = Counter(item.group for item in group.spans)
    for item in group.spans:
        numbers = range(item.first, item.last + 1)
        yield counts[item.group] > 1, {
            (item.path, number) for number in numbers
            if number in code[item.path]
        }


def duplicated_lines(survey: Survey) -> tuple[Lines, Lines]:
    """Give the lines repeated within a package and only across them.

    A place counts as repeated within its package when another place of
    its group is under the same path argument.

    Args:
        survey: What the survey found.

    Returns:
        The path and line of each repeated line of code: those repeated
        within a package, and those repeated only in another package.
    """
    code = {module.path: module.code for module in survey.modules}
    within: Lines = set()
    across: Lines = set()
    for group in survey.groups:
        for same_package, lines in place_lines(group, code):
            (within if same_package else across).update(lines)
    return within, across - within


def count_in(paths: frozenset[str], items: Iterable[object]) -> int:
    """Count the items whose file is one of the given paths.

    Args:
        paths: The paths.
        items: Things with a `path`.

    Returns:
        The count.
    """
    return sum(1 for item in items if item.path in paths)


def lines_in(paths: frozenset[str], lines: Lines) -> int:
    """Count the lines whose file is one of the given paths.

    Args:
        paths: The paths.
        lines: Pairs of path and line.

    Returns:
        The count.
    """
    return sum(1 for path, _ in lines if path in paths)


def finding_counts(
    paths: frozenset[str], findings: list[Finding]
) -> dict[str, int]:
    """Count the findings of the standard by category.

    Args:
        paths: The files counted.
        findings: Every finding.

    Returns:
        The count of every finding, and of each category.
    """
    rules = [item.rule for item in findings if item.path in paths]
    counts = {FINDINGS: len(rules)}
    for name, members in CATEGORIES.items():
        counts[f"{FINDINGS}_{name}"] = sum(
            1 for rule in rules if rule in members
        )
    return counts


def metrics(
    survey: Survey, modules: Sequence[Module], repeated: tuple[Lines, Lines]
) -> dict[str, object]:
    """Measure a set of files.

    Args:
        survey: What the survey found.
        modules: The measured files to count.
        repeated: The lines repeated within and only across packages.

    Returns:
        The counts and the rates.
    """
    paths = frozenset(module.path for module in modules)
    size = sum(len(module.code) for module in modules)
    unused = survey.unused
    counts: dict[str, int] = {
        FILES: len(modules),
        TEXT_LINES: sum(module.text_lines for module in modules),
        LINES: size,
        WITHIN: lines_in(paths, repeated[0]),
        ACROSS: lines_in(paths, repeated[1]),
        UNUSED: count_in(paths, unused.definitions),
        TEST_ONLY: count_in(paths, unused.test_only),
        PARAMETERS: count_in(paths, unused.parameters),
        UNREACHABLE: count_in(paths, unused.unreachable),
        CANDIDATES: count_in(paths, survey.candidates),
        **finding_counts(paths, survey.findings),
    }
    rates = {
        name + SHARE: tenths(counts[name], size, PER_CENT)
        for name in (WITHIN, ACROSS)
    }
    rates.update(
        (name + RATE, tenths(counts[name], size, PER_THOUSAND))
        for name in RATED
    )
    return {**counts, **rates}


def packages(survey: Survey) -> dict[str, list[Module]]:
    """Group the measured files by the path argument they came from.

    Args:
        survey: What the survey found.

    Returns:
        The files of each path argument, and of all of them last.
    """
    measured = [module for module in survey.modules if module.measured]
    groups = dict.fromkeys(module.group for module in measured)
    found = {
        name: [module for module in measured if module.group == name]
        for name in groups
    }
    return {**found, TOTAL: measured}


def summary(survey: Survey) -> dict[str, dict[str, object]]:
    """Measure each package and all of them.

    Args:
        survey: What the survey found.

    Returns:
        The metrics of each path argument, and of all under `(all)`.
    """
    repeated = duplicated_lines(survey)
    return {
        name: metrics(survey, modules, repeated)
        for name, modules in packages(survey).items()
    }


def as_json(survey: Survey) -> str:
    """Give the whole survey as JSON.

    Args:
        survey: What the survey found.

    Returns:
        The JSON text, with sorted keys and a final newline.
    """
    unused = survey.unused
    rules = Counter(item.rule for item in survey.findings)
    document = {
        "tool": "survey",
        "version": __version__,
        "thresholds": asdict(survey.limits),
        "summary": summary(survey),
        "repeated": [asdict(group) for group in survey.groups],
        "unused": asdict(unused),
        FINDINGS: dict(sorted(rules.items())),
        CANDIDATES: [asdict(item) for item in survey.candidates],
    }
    return json.dumps(document, indent=2, sort_keys=True) + "\n"


def table(
    rows: dict[str, dict[str, object]], columns: Sequence[tuple[str, str]]
) -> list[str]:
    """Write a Markdown table with one row for each package.

    Args:
        rows: The metrics of each package.
        columns: The key and heading of each column.

    Returns:
        The lines of the table.
    """
    heads = " | ".join(head for _, head in columns)
    lines = [f"| Package | {heads} |", "|---" * (len(columns) + 1) + "|"]
    lines.extend(
        f"| `{name}` | "
        + " | ".join(str(values[key]) for key, _ in columns)
        + " |"
        for name, values in rows.items()
    )
    return lines


def examples(title: str, items: Sequence[str]) -> list[str]:
    """Write a heading, a count and up to ten examples.

    Args:
        title: The heading.
        items: One line of text for each item.

    Returns:
        The lines of the section.
    """
    lines = ["", f"## {title}", "", f"{len(items)} in all."]
    if items:
        lines.append("")
        lines.extend(f"- {item}" for item in items[:EXAMPLES])
    return lines


def where(path: str, line: int) -> str:
    """Write a place as `path:line` in code style.

    Args:
        path: The path of the file.
        line: The line.

    Returns:
        The text.
    """
    return f"`{path}:{line}`"


def repeated_lines(groups: Sequence[Group]) -> list[str]:
    """Describe each group of repeated runs on one line.

    Args:
        groups: The groups, largest first.

    Returns:
        The lines.
    """
    return [
        f"{group.lines} lines, {group.kind}, {group.scope}: "
        + ", ".join(
            f"`{item.path}:{item.first}-{item.last}`" for item in group.spans
        )
        for group in groups
    ]


def unused_sections(unused: Unused) -> list[str]:
    """Write the sections on unused and unreachable code.

    Args:
        unused: What was found unused.

    Returns:
        The lines of the sections.
    """
    lines = examples("Definitions nothing uses", [
        f"{item.kind} `{item.name}` at {where(item.path, item.line)}"
        for item in unused.definitions
    ])
    lines += examples("Definitions only tests use", [
        f"{item.kind} `{item.name}` at {where(item.path, item.line)}"
        for item in unused.test_only
    ])
    lines += examples("Parameters their function never reads", [
        f"`{item.name}` of `{item.function}` at {where(item.path, item.line)}"
        for item in unused.parameters
    ])
    lines += examples(
        "Statements after a return, raise, break or continue",
        [where(item.path, item.line) for item in unused.unreachable],
    )
    return lines


def standard_sections(survey: Survey) -> list[str]:
    """Write the sections on the standard's findings and candidates.

    Args:
        survey: What the survey found.

    Returns:
        The lines of the sections.
    """
    counts = Counter(item.rule for item in survey.findings)
    patterns = Counter(item.pattern for item in survey.candidates)
    chosen = itertools.chain.from_iterable(CATEGORIES.values())
    lines = examples("Findings of the standard in the three categories", [
        f"{rule}: {counts[rule]}" for rule in chosen if counts[rule]
    ])
    lines += examples("Candidate patterns", [
        f"{item.pattern} at {where(item.path, item.line)}"
        for item in survey.candidates
    ])
    lines.extend(
        f"- {pattern}: {count} in all"
        for pattern, count in sorted(patterns.items())
    )
    return lines


def as_markdown(survey: Survey, title: str) -> str:
    """Give a short summary of the survey in Markdown.

    Args:
        survey: What the survey found.
        title: The heading of the document.

    Returns:
        The Markdown text, with a final newline.
    """
    rows = summary(survey)
    limits = survey.limits
    lines = [
        f"# {title}",
        "",
        f"Survey version {__version__}. A repeated run spans at least "
        f"{limits.min_lines} lines and {limits.min_nodes} syntax nodes. "
        "Lines are those that are not blank; code lines also leave out "
        "comments and docstrings. Shares and rates are of code lines.",
        "",
        "## Repeated and unused code",
        "",
        *table(rows, SIZE_COLUMNS),
        "",
        "## Findings per 1,000 code lines",
        "",
        *table(rows, RATE_COLUMNS),
        *examples(
            "Repeated runs, largest first", repeated_lines(survey.groups)
        ),
        *unused_sections(survey.unused),
        *standard_sections(survey),
    ]
    return document(lines)
