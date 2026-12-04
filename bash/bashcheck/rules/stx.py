# python-kind: library
"""STX: structure (STX-001 to STX-005, STX-101 to STX-103)."""
from __future__ import annotations

__all__ = [
    "EXACT_WORDS",
    "FIRST_WORDS",
    "SORT_SENSITIVE",
    "STAGES",
    "Stx001",
    "Stx002",
    "Stx003",
    "Stx004",
    "Stx005",
    "Stx101",
    "Stx102",
    "Stx103",
    "stage_of",
]


from bashcheck.blocks import functions, is_config_load, is_version_guard
from bashcheck.calls import call_graph
from bashcheck.commands import effective_command
from bashcheck.config import Thresholds
from bashcheck.environment import imports
from bashcheck.externals import external_commands
from bashcheck.header import executable_tree, header_of
from bashcheck.libraries import is_import, is_runtime_path
from bashcheck.outline import Node
from bashcheck.rules.base import Finding, Outcome, Rule
from bashcheck.sources import SourceFile
from bashcheck.statements import assigned_name, assignment_words, words_of
from bashcheck.tier import missing_functions, tier_of

# Places in STAGES.
_LOCALE_STAGE = 3
_ENVIRONMENT_STAGE = 4
_CONSTANT_STAGE = 5
_IMPORT_STAGE = 6
_STATE_STAGE = 7
_FUNCTION_STAGE = 8

_MAIN = "main"
_SIMPLE = "simple"
_FUNCTION = "function"

STAGES = (
    "strict mode",
    "version guard",
    "shopt",
    "locale pin",
    "environment block",
    "other constants",
    "library imports",
    "state declarations",
    "functions",
    "traps",
    "entry point",
)
SORT_SENSITIVE = ("awk", "comm", "grep", "join", "sed", "sort", "uniq")


def stage_of(
    source: SourceFile, node: Node, import_ids: set[int]
) -> int | None:
    """Where a top-level statement belongs in the standard's order.

    Args:
        source: The file being judged.
        node: The syntax node.
        import_ids: The identities of the environment imports.

    Returns:
        An index into STAGES, or None if it belongs nowhere.
    """
    if node.kind == "if":
        return 1 if is_version_guard(node) else None
    if node.kind == "andor":
        return _ENVIRONMENT_STAGE if is_config_load(source, node) else None
    if node.kind == _SIMPLE:
        return _simple_stage(node, words_of(node), import_ids)
    return _FUNCTION_STAGE if node.kind == _FUNCTION else None


# A top-level command that is exactly these words, or that starts with
# this word, and the stage it belongs to.
EXACT_WORDS = {
    ("set", "-Eeuo", "pipefail"): 0,
    ("export", "LC_COLLATE=C"): 3,
    ("trap_signals",): 9,
    (_MAIN, '"$@"'): 10,
}
FIRST_WORDS = {"shopt": 2, "trap": 9}


def _simple_stage(
    node: Node, words: list[str], import_ids: set[int]
) -> int | None:
    """The stage of a simple top-level command, from its words.

    Args:
        node: The syntax node.
        words: The words of the command.
        import_ids: The identities of the environment imports.

    Returns:
        An index into STAGES, or None.
    """
    fixed = EXACT_WORDS.get(
        tuple(words), FIRST_WORDS.get(words[0]) if words else None
    )
    if fixed is not None:
        return fixed
    if is_import(node):
        return _IMPORT_STAGE
    return _declaration_stage(node, words, import_ids)


def _declaration_stage(
    node: Node, words: list[str], import_ids: set[int]
) -> int | None:
    """The stage of a `readonly` or `declare` statement.

    These are constants and imported values, or the state declarations.

    Args:
        node: The syntax node.
        words: The words of the command.
        import_ids: The identities of the environment imports.

    Returns:
        An index into STAGES, or None.
    """
    if words[:1] == ["readonly"]:
        return (
            _ENVIRONMENT_STAGE
            if id(node) in import_ids
            or words[1:2] == ['CONFIG_FILE="${CONFIG_FILE:-}"']
            else _CONSTANT_STAGE
        )
    if words[:1] == ["declare"] and any(
        assigned_name(word) in ("RUN_LOG", "CLEANUP_PATHS")
        for word in assignment_words(node)
    ):
        return _STATE_STAGE
    return None


def _sort_sensitive(tree) -> bool:
    """Whether any command depends on sort order.

    Args:
        tree: The parsed file.

    Returns:
        True if one does.
    """
    return any(
        name in SORT_SENSITIVE for _, name, _ in external_commands(tree)
    )


def _too_early(node: Node, stage: int, highest: int) -> Finding:
    """A statement that comes after one of a later stage.

    Args:
        node: The syntax node.
        stage: The stage of the statement.
        highest: The latest stage seen before it.

    Returns:
        The finding.
    """
    return Finding(
        node.line,
        node.col,
        f"the {STAGES[stage]} comes before the {STAGES[highest]}",
    )


def _needless_pin(node: Node) -> Finding:
    """A locale pin that nothing in the file needs.

    Args:
        node: The syntax node.

    Returns:
        The finding.
    """
    return Finding(
        node.line,
        node.col,
        "the locale pin is left out when no command depends on sort order",
    )


class Stx001(Rule):
    """The top level of a script follows the order of the standard.

    Strict mode, version guard, shopt, locale pin, environment,
    constants, state, functions, traps, entry point.
    """

    rule_id = "BSH-STX-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        import_ids = {id(imported) for imported, _, _ in imports(source)}
        findings = []
        highest = -1
        for node in tree.script.body:
            stage = stage_of(source, node, import_ids)
            if stage is None:
                continue
            if stage < highest:
                findings.append(_too_early(node, stage, highest))
            highest = max(highest, stage)
            # the tree is asked only if there is a locale pin
            if stage == _LOCALE_STAGE and not _sort_sensitive(tree):
                findings.append(_needless_pin(node))
        return Outcome(True, findings)


class Stx002(Rule):
    """The only top-level commands are those the template lists."""

    rule_id = "BSH-STX-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        import_ids = {id(node) for node, _, _ in imports(source)}
        findings = [
            Finding(
                node.line,
                node.col,
                "this statement is not allowed at the top level",
            )
            for node in tree.script.body
            if stage_of(source, node, import_ids) is None
        ]
        return Outcome(True, findings)


class Stx003(Rule):
    """A `main` function is defined, and the last command calls it.

    That command is exactly `main "$@"`.
    """

    rule_id = "BSH-STX-003"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-003.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = executable_tree(source)
        if tree is None:
            return Outcome()
        findings = []
        if _MAIN not in functions(source):
            findings.append(Finding(1, 1, "there is no `main` function"))
        last = tree.script.body[-1]
        if not (
            last.kind == _SIMPLE
            and not last.assigns
            and not last.redirs
            and words_of(last) == [_MAIN, '"$@"']
        ):
            findings.append(
                Finding(
                    last.line, last.col, 'the last command is not `main "$@"`'
                )
            )
        return Outcome(True, findings)


class Stx004(Rule):
    """Each tier defines its functions.

    Small: `log die usage main`; medium adds three; large adds
    `require_commands`.
    """

    rule_id = "BSH-STX-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-004.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tier = tier_of(source, config.max_small_lines, config.max_medium_lines)
        if tier is None:
            return Outcome()
        findings = [
            Finding(1, 1, f"a {tier} script defines `{name}`")
            for name in missing_functions(source, tier)
        ]
        return Outcome(True, findings)


def _defined_late(
    fns: dict[str, Node], graph: dict[str, set[str]]
) -> list[Finding]:
    """A function defined after a function that calls it.

    Args:
        fns: The functions by name.
        graph: The calls of each function.

    Returns:
        The findings.
    """
    findings = []
    for name, fn in fns.items():
        callers = sorted(
            caller
            for caller, called in graph.items()
            if caller in fns
            and caller != name
            and name in called
            and fns[caller].line < fn.line
        )
        if callers:
            findings.append(
                Finding(
                    fn.line,
                    fn.col,
                    f"`{name}` is defined after `{callers[0]}`, "
                    "which calls it",
                )
            )
    return findings


def _main_not_last(fns: dict[str, Node]) -> list[Finding]:
    last = max(fns.values(), key=lambda function: function.line)
    if _MAIN in fns and last is not fns[_MAIN]:
        return [
            Finding(
                fns[_MAIN].line,
                fns[_MAIN].col,
                "`main` is not the last function",
            )
        ]
    return []


class Stx005(Rule):
    """Functions come before their first caller, and `main` is last."""

    rule_id = "BSH-STX-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the order of the functions.

        Every function is defined before the function that calls it, and
        `main` is the last function.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        fns = functions(source)
        if tree is None or len(fns) < 2:
            return Outcome()
        findings = _defined_late(fns, call_graph(tree)) + _main_not_last(fns)
        return Outcome(
            True,
            sorted(
                findings, key=lambda finding: (finding.line, finding.column)
            ),
        )


def _library_tree(source: SourceFile):
    tree = source.outline
    return (
        tree
        if tree is not None and header_of(source).kind == "library"
        else None
    )


class Stx101(Rule):
    """The top level of a library is only functions and constants.

    The constants are `readonly`.
    """

    rule_id = "BSH-STX-101"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-101.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = _library_tree(source)
        if tree is None or is_runtime_path(
            source.path
        ):  # runtime.sh is judged by LIB-004
            return Outcome()
        findings = [
            Finding(
                node.line,
                node.col,
                "a library's top level is only functions and "
                "`readonly` constants",
            )
            for node in tree.script.body
            if not (
                node.kind == _FUNCTION
                or (
                    node.kind == _SIMPLE and words_of(node)[:1] == ["readonly"]
                )
            )
        ]
        return Outcome(True, findings)


class Stx102(Rule):
    """A library never calls `set`, `exit` or `trap` at top level."""

    rule_id = "BSH-STX-102"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-102.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = _library_tree(source)
        if tree is None:
            return Outcome()
        findings = []
        for top in tree.script.body:
            if top.kind == _FUNCTION:
                continue
            for node in top.walk_outside_functions():
                if node.kind == _FUNCTION:
                    continue
                if node.kind == _SIMPLE and effective_command(node)[0] in (
                    "set",
                    "exit",
                    "trap",
                ):
                    findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "a library must not call "
                            f"`{effective_command(node)[0]}` when "
                            "it is sourced",
                        )
                    )
        return Outcome(True, findings)


class Stx103(Rule):
    """Library functions carry a namespace prefix: `lib_name::func`."""

    rule_id = "BSH-STX-103"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-STX-103.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = _library_tree(source)
        if tree is None or is_runtime_path(
            source.path
        ):  # runtime.sh is judged by LIB-004
            return Outcome()
        stem = source.path.rsplit("/", 1)[-1]
        stem = (
            stem[: -len(".sh")]
            if stem.endswith(".sh")
            else stem.rsplit(".", 1)[0]
        )
        prefixes = (stem, stem.replace("-", "_"))
        findings = [
            Finding(
                node.line,
                node.col,
                f"`{node.name}` needs the prefix `{prefixes[1]}::`",
            )
            for node in tree.script.body
            if node.kind == _FUNCTION
            and (
                "::" not in node.name
                or node.name.split("::", 1)[0] not in prefixes
            )
        ]
        return Outcome(True, findings)
