# python-kind: library
"""LIB: library imports (LIB-001 to LIB-005)."""
from __future__ import annotations

__all__ = ["FORM", "Lib001", "Lib002", "Lib003", "Lib004", "Lib005"]

from bashcheck.blocks import canonical_lines, numbered_code_lines
from bashcheck.config import Thresholds
from bashcheck.header import executable_tree, header_of
from bashcheck.libraries import (
    RUNTIME_FUNCTIONS,
    RUNTIME_IMPORT,
    SCRIPT_DIR_DECLARATION,
    STEM,
    declares_script_dir,
    foreign_stem_calls,
    import_attempts,
    import_directory_variable,
    imported_directory_variables,
    is_import,
    is_library_tree,
    is_runtime_path,
    runtime_imports,
    uses_script_dir,
)
from bashcheck.outline import Node
from bashcheck.outline import Outline
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile
from bashcheck.statements import assigned_name, assignment_words, words_of

FORM = (
    'a library is imported with `source "PATH"`: one argument, no '
    'redirect, and PATH is `"./dir/name.sh"` (or `"../..."`), '
    '`"${SCRIPT_DIR}dir/name.sh"` or `"${NAME_DIR}/dir/name.sh"`, made '
    "of `.`, `..` and lower-case folder names, then a `name.sh` file"
)


def _finding(node: Node, top: set[int], imported: set[str]):
    """What is wrong with one import attempt.

    It may not be at the top level, not one of the forms, or its
    variable not imported.

    Args:
        node: The syntax node.
        top: The identities of the top-level statements.
        imported: The imported variable names.

    Returns:
        The finding, or None.
    """
    variable = import_directory_variable(node)
    if id(node) not in top:
        return Finding(
            node.line,
            node.col,
            "a library is imported only by a top-level line, not "
            "inside a function or a block",
        )
    if not is_import(node):
        return Finding(node.line, node.col, FORM)
    if variable is not None and variable not in imported:
        return Finding(
            node.line,
            node.col,
            f"`{variable}` is not imported as `readonly "
            f'{variable}="${{{variable}:-}}"` in the environment '
            "block",
        )
    return None


class Lib001(Rule):
    """A library is imported only in one of the three permitted forms.

    The import is a top-level `source "PATH"` line.
    """

    id = "BSH-LIB-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LIB-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        attempts = import_attempts(tree)
        if not attempts:
            return Outcome()
        top = {id(member) for member in tree.script.body}
        imported = imported_directory_variables(tree)
        findings = [_finding(node, top, imported) for node in attempts]
        return Outcome(
            True, [finding for finding in findings if finding is not None]
        )


def _users(tree: Outline) -> list[Node]:
    return [node for node in import_attempts(tree) if uses_script_dir(node)]


def _declarations(tree: Outline) -> list[Node]:
    return [node for node in tree.script.body if declares_script_dir(node)]


def _before_script_name(tree, declaration) -> bool:
    names = [
        node
        for node in tree.script.body
        if node.kind == "simple"
        and words_of(node)[:1] == ["readonly"]
        and any(word.startswith("SCRIPT_NAME=") for word in words_of(node)[1:])
    ]
    return bool(names) and declaration.line < names[0].line


def _at(node: Node, message: str) -> Finding:
    """A finding at the start of a node.

    Args:
        node: The syntax node.
        message: The finding message.

    Returns:
        The finding.
    """
    return Finding(node.line, node.col, message)


class Lib002(Rule):
    """`SCRIPT_DIR` is declared once, as the standard writes it.

    It follows `SCRIPT_NAME`, in a script that uses it to import.
    """

    id = "BSH-LIB-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LIB-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        users = _users(tree)
        declarations = _declarations(tree)
        if not users and not declarations:
            return Outcome()
        findings = []
        if users and not declarations:
            findings.append(
                Finding(
                    users[0].line,
                    users[0].col,
                    "a library is imported from SCRIPT_DIR but "
                    "SCRIPT_DIR is not declared",
                )
            )
        for position, node in enumerate(declarations):
            findings += self._declaration_findings(tree, position, node)
        return Outcome(True, findings)

    def _declaration_findings(
        self, tree, position: int, node
    ) -> list[Finding]:
        """What is wrong with one `SCRIPT_DIR` declaration.

        Its form, that it is the only one, and that it follows
        `SCRIPT_NAME`.

        Args:
            tree: The parsed file.
            position: The place of the statement in the file.
            node: The syntax node.

        Returns:
            The findings.
        """
        found = []
        if words_of(node) != SCRIPT_DIR_DECLARATION or node.assigns:
            found.append(
                _at(
                    node,
                    "SCRIPT_DIR is not declared as `readonly "
                    'SCRIPT_DIR="${0%"${SCRIPT_NAME}"}"`',
                )
            )
        elif position > 0:
            found.append(_at(node, "SCRIPT_DIR is declared more than once"))
        if _before_script_name(tree, node):
            found.append(
                _at(node, "SCRIPT_DIR is declared before SCRIPT_NAME")
            )
        return found


def _call_findings(
    calls: list[tuple[Node, str]], listed: list[str]
) -> tuple[list[Finding], list[str]]:
    """Compare the stems a library calls with the stems it lists.

    Args:
        calls: The foreign calls.
        listed: The stems listed.

    Returns:
        A finding for each stem called but not listed, and the stems
        called, each once.
    """
    found, called = [], []
    for node, stem in calls:
        if stem not in called:
            called.append(stem)
            if stem not in listed:
                found.append(
                    Finding(
                        node.line,
                        node.col,
                        f"`{stem}::` is called but `{stem}` is not "
                        "listed in `# Depends:`",
                    )
                )
    return found, called


def _own_stems(path: str) -> tuple[str, str]:
    name = path.rsplit("/", 1)[-1]
    stem = (
        name[: -len(".sh")] if name.endswith(".sh") else name.rsplit(".", 1)[0]
    )
    return (stem, stem.replace("-", "_"))


def _form_findings(
    listed: list[str], own: tuple[str, str], line: int
) -> list[Finding]:
    findings = []
    if not listed:
        findings.append(Finding(line, 1, "`# Depends:` lists no library"))
    for stem in listed:
        if not STEM.match(stem):
            findings.append(
                Finding(
                    line,
                    1,
                    f"`{stem}` is not a library stem: lower-case "
                    "letters, digits and `_`",
                )
            )
        elif stem in own:
            findings.append(
                Finding(line, 1, f"`{stem}` is the library's own stem")
            )
    if listed != sorted(set(listed)):
        findings.append(
            Finding(
                line,
                1,
                "`# Depends:` is not in alphabetical order without repeats",
            )
        )
    return findings


def _executable_outcome(field) -> Outcome:
    """Judge an executable, which has no `# Depends:` line.

    Args:
        field: The `# Depends:` field, or None.

    Returns:
        What the rule found.
    """
    if field is None:
        return Outcome()
    return Outcome(
        True,
        [
            Finding(
                field.line,
                1,
                "`# Depends:` is for libraries; an "
                "executable imports with `source`",
            )
        ],
    )


class Lib003(Rule):
    """A library declares the libraries it calls in `# Depends:`.

    An executable has no such line.
    """

    id = "BSH-LIB-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the `# Depends:` line against the libraries called.

        The line lists well-formed stems, alphabetically, each once and
        not the library's own; every foreign stem the library calls is
        listed and every stem listed is called. A library that calls no
        other library has no line.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        field = header_of(source).field("Depends")
        if tree is None:
            return Outcome()
        if not is_library_tree(tree):
            return _executable_outcome(field)
        own = _own_stems(source.path)
        calls = foreign_stem_calls(tree, own)
        if field is None and not calls:
            return Outcome()
        return Outcome(True, self._library_findings(source, field, calls, own))

    def _library_findings(
        self,
        source: SourceFile,
        field,
        calls: list[tuple[Node, str]],
        own: tuple[str, str],
    ) -> list[Finding]:
        listed = header_of(source).depends or []
        line = field.line if field is not None else 1
        findings = (
            _form_findings(listed, own, line) if field is not None else []
        )
        more, called = _call_findings(calls, listed)
        findings += more
        findings += [
            Finding(
                line, 1, f"`{stem}` is listed in `# Depends:` but never called"
            )
            for stem in listed
            if stem not in called
        ]
        return findings


def _difference(source: SourceFile):
    have = numbered_code_lines(source, 1, len(source.lines))
    want = canonical_lines("runtime")
    for index, expected in enumerate(want):
        if index >= len(have) or have[index][1] != expected:
            line = have[index][0] if index < len(have) else len(source.lines)
            return Finding(
                line,
                1,
                "`runtime.sh` differs from the standard's text; "
                f"expected: {expected}",
            )
    if len(have) > len(want):
        return Finding(
            have[len(want)][0],
            1,
            "`runtime.sh` has code the standard's text does not have",
        )
    return None


class Lib004(Rule):
    """`runtime.sh` is the standard's runtime library, word for word."""

    id = "BSH-LIB-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge `runtime.sh` against the standard's text.

        Comments and blank lines are ignored; the first line of code
        that differs is reported.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not is_runtime_path(source.path) or source.outline is None:
            return Outcome()
        if header_of(source).kind != "library":
            return Outcome(
                True,
                [
                    Finding(
                        1,
                        1,
                        "`runtime.sh` is a library: its header "
                        "says `# script-kind: library`",
                    )
                ],
            )
        finding = _difference(source)
        return Outcome(True, [finding] if finding is not None else [])


def _import_findings(runtime: list[Node]) -> list[Finding]:
    """Each import of runtime.sh must be the one canonical line, once.

    Args:
        runtime: The imports of runtime.sh.

    Returns:
        The findings.
    """
    findings = []
    for position, node in enumerate(runtime):
        if (
            [word.text for word in node.words_] != RUNTIME_IMPORT
            or node.redirs
            or node.assigns
        ):
            findings.append(
                Finding(
                    node.line,
                    node.col,
                    "runtime.sh is imported only as `source "
                    '"${SCRIPT_DIR}runtime.sh"`',
                )
            )
        elif position > 0:
            findings.append(
                Finding(node.line, node.col, "runtime.sh is imported once")
            )
    return findings


def _redeclarations(node: Node) -> list[Finding]:
    """A declaration of a name that `runtime.sh` makes read-only.

    Args:
        node: The syntax node.

    Returns:
        The findings.
    """
    return [
        _at(
            node,
            f"`{assigned_name(word)}` is set by "
            "runtime.sh; do not declare it again",
        )
        for word in assignment_words(node)
        if assigned_name(word) in ("RUN_LOG_DIR", "INTEGER_PATTERN")
    ]


def _carried(tree: Outline) -> list[Finding]:
    """What the import supplies must not be defined again.

    That is a function, or `RUN_LOG_DIR` and `INTEGER_PATTERN`, which
    `runtime.sh` makes read-only (a second `readonly` would stop the
    script). OBS-002 and ERR-007 judge the rest.

    Args:
        tree: The parsed file.

    Returns:
        The findings.
    """
    findings = []
    for node in tree.script.body:
        if node.kind == "function" and node.name in RUNTIME_FUNCTIONS:
            findings.append(
                _at(
                    node,
                    f"`{node.name}` comes from runtime.sh; do not "
                    "define it again",
                )
            )
        elif node.kind == "simple":
            findings += _redeclarations(node)
    return findings


class Lib005(Rule):
    """`runtime.sh` is imported only in one way, once and first.

    The line is `source "${SCRIPT_DIR}runtime.sh"`.
    """

    id = "BSH-LIB-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LIB-005.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        runtime = runtime_imports(tree)
        if not runtime:
            return Outcome()
        findings = _import_findings(runtime)
        first = import_attempts(tree)[0]
        if first is not runtime[0]:
            findings.append(
                Finding(
                    first.line,
                    first.col,
                    "runtime.sh is the first library imported",
                )
            )
        findings += _carried(tree)
        return Outcome(True, findings)
