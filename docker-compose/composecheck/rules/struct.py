# python-kind: library
"""STRUCT rules for the file as bytes: STRUCT-004 (encoding and line endings) and STRUCT-005 (the kind declaration).

STRUCT-001 and STRUCT-002 need the parser and the schema; STRUCT-003, STRUCT-006 and STRUCT-007 read the tree and the marks.
"""

from __future__ import annotations

from composecheck.rules.base import Finding, Outcome, Rule, TreeRule
from composecheck.schema.validator import tree_problems
from composecheck.services import service_entries
from composecheck.sources import SourceFile
from composecheck.yaml.tree import Mapping

BOM = b"\xef\xbb\xbf"


def _at(raw: bytes, offset: int, detail: str) -> Finding:
    """The finding at a byte offset: its line and its column in bytes (both 1-based)."""
    line = raw.count(b"\n", 0, offset) + 1
    line_start = raw.rfind(b"\n", 0, offset) + 1
    return Finding(line, offset - line_start + 1, detail)


def byte_problems(raw: bytes) -> list[Finding]:
    """Every place the bytes break STRUCT-004: a byte-order mark, invalid UTF-8, CRLF, a lone CR, no final newline."""
    found = []
    if raw.startswith(BOM):
        found.append(Finding(1, 1, "the file starts with a byte-order mark"))
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as error:
        found.append(_at(raw, error.start, "these bytes are not valid UTF-8"))
    for index, byte in enumerate(raw):
        if byte != 0x0D:
            continue
        if raw[index + 1:index + 2] == b"\n":
            found.append(_at(raw, index, "CRLF line ending: use LF"))
        else:
            found.append(
                _at(raw, index, "carriage return without a line feed")
            )
    if raw and not raw.endswith(b"\n"):
        found.append(
            _at(raw, len(raw), "the file does not end with a newline")
        )
    return found


class Struct004(Rule):
    """UTF-8, no byte-order mark, LF line endings, and a final newline."""

    id = "CMP-STRUCT-004"

    def check_source(self, source: SourceFile) -> Outcome:
        return Outcome(True, byte_problems(source.raw))


class Struct001(Rule):
    """The file is well-formed YAML in the supported subset. A file that does not parse fails here, and the tree
    rules are not applicable to it."""

    id = "CMP-STRUCT-001"

    def check_source(self, source: SourceFile) -> Outcome:
        error = source.parse_error
        if error is None:
            return Outcome(True)
        return Outcome(
            True, [Finding(error.line, error.column, error.message)]
        )


class Struct002(TreeRule):
    """The file matches the pinned Compose schema (decision 002). Every problem is reported at its own place."""

    id = "CMP-STRUCT-002"

    def check_tree(self, tree, source: SourceFile) -> Outcome:
        return Outcome(
            True, [
                Finding(
                    p.line, p.column, f"{p.path or 'the file'}: {p.message}"
                )
                              for p in tree_problems(tree)])


class Struct005(Rule):
    """The first line declares `# compose-kind: complete` or `# compose-kind: component`."""

    id = "CMP-STRUCT-005"

    def check_source(self, source: SourceFile) -> Outcome:
        if source.kind is not None:
            return Outcome(True)
        return Outcome(
            True,
            [
                Finding(
                    1,
                    1,
                    "the first line does not declare `# compose-kind: "
                    "complete` or `component`"
                )
            ]
        )


class Struct003(TreeRule):
    """A complete file has a `services:` section that defines at least one service."""

    id = "CMP-STRUCT-003"
    complete_only = True

    def check_tree(self, tree, source: SourceFile) -> Outcome:
        services = tree.get("services") if isinstance(tree, Mapping) else None
        if services is None:
            return Outcome(
                True, [Finding(1, 1, "there is no top-level `services:`")]
            )
        if not isinstance(services, Mapping) or len(services) == 0:
            return Outcome(
                True,
                [
                    Finding(
                        services.line,
                        services.column,
                        "`services:` defines no service"
                    )
                ]
            )
        return Outcome(True)


class Struct006(TreeRule):
    """No file uses `include:` at the top level or `extends:` in a service. The named files are never read."""

    id = "CMP-STRUCT-006"

    def check_tree(self, tree, source: SourceFile) -> Outcome:
        if not isinstance(tree, Mapping):
            return Outcome(True)
        findings = []
        for key, _ in tree.entries:
            if key.value == "include":
                findings.append(
                    Finding(key.line, key.column, "`include:` is not allowed")
                )
        for _, service in service_entries(tree):
            for key, _ in service.entries:
                if key.value == "extends":
                    findings.append(
                        Finding(
                            key.line,
                            key.column,
                            "`extends:` in a service is not allowed"
                        )
                    )
        return Outcome(True, findings)


class Struct007(Rule):
    """No anchor, alias, merge key or second document. Each is recorded by the parser and never resolved."""

    id = "CMP-STRUCT-007"

    def check_source(self, source: SourceFile) -> Outcome:
        found = []
        for mark in source.marks:
            if mark.kind == "anchor":
                detail = f"the anchor `&{mark.detail}` is not allowed"
            elif mark.kind == "alias":
                detail = f"the alias `*{mark.detail}` is not allowed"
            elif mark.kind == "merge":
                detail = "the merge key `<<` is not allowed"
            else:
                detail = mark.detail
            found.append(Finding(mark.line, mark.column, detail))
        return Outcome(True, found)
