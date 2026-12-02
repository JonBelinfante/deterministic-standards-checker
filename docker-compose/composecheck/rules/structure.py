# python-kind: library
"""STRUCT rules: the form of the file and its shape as a Compose file.

STRUCT-004 (encoding and line endings) and STRUCT-005 (the kind
declaration) read the bytes. STRUCT-001 and STRUCT-002 need the parser
and the schema; STRUCT-003, STRUCT-006 and STRUCT-007 read the tree and
the marks.
"""

from __future__ import annotations

__all__ = [
    "Struct001",
    "Struct002",
    "Struct003",
    "Struct004",
    "Struct005",
    "Struct006",
    "Struct007",
]

from composecheck.rules.base import Finding, Outcome, Rule, TreeRule
from composecheck.schema.validator import tree_problems
from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.yaml.marks import Mark
from composecheck.yaml.tree import Mapping, Node

BOM = b"\xef\xbb\xbf"
NEWLINE = b"\n"
CARRIAGE_RETURN = 0x0D
SERVICES = "services"
# What to say about each construct, with the name from the mark.
MARK_WORDS = {
    "anchor": "the anchor `&{}` is not allowed",
    "alias": "the alias `*{}` is not allowed",
    "merge": "the merge key `<<` is not allowed",
}


def _at(raw: bytes, offset: int, detail: str) -> Finding:
    # The finding at a byte offset: its line and its column in bytes,
    # both from 1.
    line = raw.count(NEWLINE, 0, offset) + 1
    line_start = raw.rfind(NEWLINE, 0, offset) + 1
    return Finding(line, offset - line_start + 1, detail)


def _encoding_problems(raw: bytes) -> list[Finding]:
    # A byte-order mark, and bytes that are not UTF-8.
    found = []
    if raw.startswith(BOM):
        found.append(Finding(1, 1, "the file starts with a byte-order mark"))
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as error:
        found.append(_at(raw, error.start, "these bytes are not valid UTF-8"))
    return found


def _carriage_returns(raw: bytes) -> list[Finding]:
    # CRLF line endings and lone carriage returns.
    found = []
    for index, byte in enumerate(raw):
        if byte != CARRIAGE_RETURN:
            continue
        if raw[index + 1:index + 2] == NEWLINE:
            detail = "CRLF line ending: use LF"
        else:
            detail = "carriage return without a line feed"
        found.append(_at(raw, index, detail))
    return found


def _byte_problems(raw: bytes) -> list[Finding]:
    # Every place the bytes break STRUCT-004.
    found = _encoding_problems(raw) + _carriage_returns(raw)
    if raw and not raw.endswith(NEWLINE):
        detail = "the file does not end with a newline"
        found.append(_at(raw, len(raw), detail))
    return found


class Struct004(Rule):
    """UTF-8, no byte-order mark, LF line endings, a final newline."""

    rule_id = "CMP-STRUCT-004"

    def check_source(self, source: SourceFile) -> Outcome:
        """Judge the bytes.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, _byte_problems(source.raw))


class Struct001(Rule):
    """The file is well-formed YAML in the supported subset.

    A file that does not parse fails here, and the tree rules are not
    applicable to it.
    """

    rule_id = "CMP-STRUCT-001"

    def check_source(self, source: SourceFile) -> Outcome:
        """Report why the file does not parse.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        error = source.parse_error
        if error is None:
            return Outcome(True)
        finding = Finding(error.line, error.column, error.message)
        return Outcome(True, [finding])


class Struct002(TreeRule):
    """The file matches the pinned Compose schema (decision 002).

    Every problem is reported at its own place.
    """

    rule_id = "CMP-STRUCT-002"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Validate the tree.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, [
            Finding(
                problem.line,
                problem.column,
                f"{problem.path or 'the file'}: {problem.message}",
            )
            for problem in tree_problems(tree)
        ])


class Struct005(Rule):
    """The first line declares the compose kind.

    The declaration is `# compose-kind: complete` or
    `# compose-kind: component`.
    """

    rule_id = "CMP-STRUCT-005"

    def check_source(self, source: SourceFile) -> Outcome:
        """Require the declaration.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        if source.kind is not None:
            return Outcome(True)
        detail = (
            "the first line does not declare `# compose-kind: complete` or "
            "`component`"
        )
        return Outcome(True, [Finding(1, 1, detail)])


class Struct003(TreeRule):
    """A complete file defines at least one service in `services:`."""

    rule_id = "CMP-STRUCT-003"
    complete_only = True

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Require a service.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        services = tree.get(SERVICES) if isinstance(tree, Mapping) else None
        if services is None:
            detail = "there is no top-level `services:`"
            return Outcome(True, [Finding(1, 1, detail)])
        if isinstance(services, Mapping) and services.entries:
            return Outcome(True)
        detail = "`services:` defines no service"
        finding = Finding(services.line, services.column, detail)
        return Outcome(True, [finding])


class Struct006(TreeRule):
    """No file uses `include:`, and no service uses `extends:`.

    The named files are never read.
    """

    rule_id = "CMP-STRUCT-006"

    def check_tree(self, tree: Node, source: SourceFile) -> Outcome:
        """Find the keys that pull in other files.

        Args:
            tree: The parsed file.
            source: The file.

        Returns:
            What the rule found.
        """
        if not isinstance(tree, Mapping):
            return Outcome(True)
        findings = [
            Finding(key.line, key.column, "`include:` is not allowed")
            for key, _ in tree.entries
            if key.value == "include"
        ]
        for _, service in service_entries(tree):
            findings += [
                Finding(
                    key.line,
                    key.column,
                    "`extends:` in a service is not allowed",
                )
                for key, _ in service.entries
                if key.value == "extends"
            ]
        return Outcome(True, findings)


def _mark_detail(mark: Mark) -> str:
    # What to say about one construct; a second document says it itself.
    words = MARK_WORDS.get(mark.kind)
    return mark.detail if words is None else words.format(mark.detail)


class Struct007(Rule):
    """No anchor, alias, merge key or second document.

    Each is recorded by the parser and never resolved.
    """

    rule_id = "CMP-STRUCT-007"

    def check_source(self, source: SourceFile) -> Outcome:
        """Report the constructs the parser recorded.

        Args:
            source: The file.

        Returns:
            What the rule found.
        """
        return Outcome(True, [
            Finding(mark.line, mark.column, _mark_detail(mark))
            for mark in source.marks
        ])
