# python-kind: library
"""The verdict: the results of one run, as text or JSON (design 6).

It holds no rule logic and does not know how a finding was found. The
shape is the one shared by every checker (PRD section 11, AC9 to AC11).
The words say that a file conforms to a standard, and never that it is
good.
"""

__all__ = [
    "CHECKER",
    "FileResult",
    "NOTHING_TO_CHECK",
    "NO_TREE",
    "OUTSIDE_TIER",
    "Report",
    "Verdict",
    "build",
    "render_json",
    "render_text",
]

from dataclasses import dataclass
import json

from javacheck import catalogue, config, version

NEWLINE = "\n"
RESULT = "result"

CHECKER = "javacheck"

# Why a rule did not apply to a file. They are for the optional trail
# only (Java decision 016); the verdict does not print them.
OUTSIDE_TIER = "outside-tier"
NO_TREE = "no-tree"
NOTHING_TO_CHECK = "nothing-to-check"


@dataclass(frozen=True)
class Report:
    """One finding, with the catalogue's reason and fix joined to it.

    Attributes:
        rule: The full identifier, such as `JAV-DOC-001`.
        principles: The principles the rule serves.
        line: The line, counted from 1.
        column: The character column, counted from 1.
        detail: What is wrong here.
        reason: Why the rule exists.
        fix: How to meet it.
    """

    rule: str
    principles: tuple[str, ...]
    line: int
    column: int
    detail: str
    reason: str
    fix: str


@dataclass(frozen=True)
class FileResult:
    """What the rules found in one file.

    Attributes:
        path: The path relative to the root.
        kind: `application`, `library` or `test`, or None when the file
            has no valid declaration.
        reports: The findings, in report order.
        applied: The rules that were judged on the file.
        not_applicable: The rules that had nothing to judge.
        state: The state of the file (Java decision 005): `parsed`,
            `newer`, `not-parsed` or `not-utf8`. For the optional trail
            only.
        reasons: For each rule of `not_applicable`, in the same order,
            why it did not apply. For the optional trail only.
    """

    path: str
    kind: str | None
    reports: tuple[Report, ...]
    applied: tuple[str, ...]
    not_applicable: tuple[str, ...]
    state: str = "parsed"
    reasons: tuple[str, ...] = ()

    @property
    def conforms(self) -> bool:
        """True when no rule found anything.

        Returns:
            True when it is, and False when it is not.
        """
        return not self.reports


@dataclass(frozen=True)
class Verdict:
    """The result of one run.

    Attributes:
        header: The checker, versions, counts and inputs.
        files: The result for each file, in path order.
    """

    header: dict[str, object]
    files: tuple[FileResult, ...]

    @property
    def conforms(self) -> bool:
        """True when every file conforms.

        Returns:
            True when it is, and False when it is not.
        """
        return all(result.conforms for result in self.files)


def build(
    data: catalogue.Catalogue,
    results: tuple[FileResult, ...],
    rules_checked: int,
    inputs: tuple[str, ...],
    thresholds: config.Thresholds | None = None,
) -> Verdict:
    """Make the verdict of a run.

    Args:
        data: The catalogue, for the standard and its version.
        results: The result for each file.
        rules_checked: How many rules the checker ran on each file.
        inputs: The paths of the files, relative to the root.
        thresholds: The three limits in force; the defaults when None.

    Returns:
        The verdict.
    """
    limits = thresholds if thresholds is not None else config.Thresholds()
    header = {
        "checker": CHECKER,
        "checkerVersion": version.__version__,
        "constitutionVersion": data.constitution_version,
        "standard": data.standard_name,
        "standardVersion": data.standard_version,
        "rulesInStandard": len(data.rules),
        "rulesChecked": rules_checked,
        "thresholds": limits.as_dict(),
        "inputs": list(inputs),
    }
    return Verdict(header, results)


def wording(result: FileResult, header: dict[str, object]) -> str:
    """Say in one line whether a file conforms to the standard.

    Args:
        result: The result.
        header: The header.

    Returns:
        The line, such as `A.java (library): conforms to the Java
        standard, version 1`.
    """
    verb = "conforms to" if result.conforms else "does not conform to"
    kind = result.kind if result.kind is not None else "no kind"
    return (
        f"{result.path} ({kind}): {verb} the {header['standard']}, "
        f"version {header['standardVersion']}"
    )


def thresholds_line(header: dict[str, object]) -> str:
    """Name the limits in force, so a verdict names the law it applied.

    Args:
        header: The header.

    Returns:
        The line, such as `thresholds: max_class_fields 10, ...`.
    """
    limits = header["thresholds"]
    pairs = limits.items() if isinstance(limits, dict) else ()
    return "thresholds: " + ", ".join(
        f"{name} {value}" for name, value in pairs
    )


def render_text(verdict: Verdict) -> str:
    """Write the verdict for a person.

    Args:
        verdict: The result of a run.

    Returns:
        Each finding in four lines, a line for each file, and a last
        line with the checker, the constitution and the rules checked.
    """
    header = verdict.header
    lines = []
    for result in verdict.files:
        for report in result.reports:
            where = f"{result.path}:{report.line}:{report.column}"
            principles = ", ".join(report.principles)
            lines.append(f"{where}  {report.rule}  ({principles})")
            lines.append(f"  Found: {report.detail}")
            lines.append(f"  Why: {report.reason}")
            lines.append(f"  Fix: {report.fix}")
    lines += [wording(result, header) for result in verdict.files]
    lines.append(
        f"{header['checker']} {header['checkerVersion']}; "
        f"constitution {header['constitutionVersion']}; "
        f"{header['rulesChecked']} of {header['rulesInStandard']} "
        "rules checked"
    )
    lines.append(thresholds_line(header))
    return NEWLINE.join(lines) + NEWLINE


def file_data(result: FileResult) -> dict[str, object]:
    """Make the JSON object for one file.

    Args:
        result: The result.

    Returns:
        The JSON object for one file.
    """
    return {
        "path": result.path,
        "kind": result.kind,
        RESULT: "conforms" if result.conforms else "does-not-conform",
        "rulesApplied": list(result.applied),
        "rulesNotApplicable": list(result.not_applicable),
        "findings": [
            {
                "rule": report.rule,
                "principles": list(report.principles),
                "location": {"line": report.line, "column": report.column},
                "detail": report.detail,
                "reason": report.reason,
                "fix": report.fix,
                RESULT: "fail",
            }
            for report in result.reports
        ],
    }


def render_json(verdict: Verdict) -> str:
    """Write the verdict for a program.

    Args:
        verdict: The result of a run.

    Returns:
        JSON with a header, each file and the overall result, in one
        fixed order.
    """
    data = {
        "header": verdict.header,
        "files": [file_data(result) for result in verdict.files],
        RESULT: "conforms" if verdict.conforms else "does-not-conform",
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + NEWLINE
