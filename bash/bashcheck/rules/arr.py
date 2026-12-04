# python-kind: library
"""ARR: arrays (ARR-001 to ARR-006)."""
from __future__ import annotations

__all__ = [
    "Arr001",
    "Arr002",
    "Arr003",
    "Arr004",
    "Arr005",
    "Arr006",
    "DECLARERS",
    "GLOB",
    "SUBSCRIPTED",
    "array_names",
    "array_words",
    "declared_as_array",
    "mapfile_target",
]

import re

from bashcheck.commands import (
    calls,
    command_name,
    command_word,
    is_lookup,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.libraries import RUNTIME_STATE, imports_runtime
from bashcheck.outline import Node, Outline, Word
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    assignment_words,
    enclosing_function,
    expansions,
    iter_parts,
    param_name,
)

_SUBSCRIPT_GROUP = 4

_INDEX_PREFIX = re.compile(r"^\[[^\]]*\]\+?=")

_PLAIN_NAME = re.compile(r"[A-Za-z_]\w*")

_MAPFILE = "mapfile"
_READARRAY = "readarray"
_READONLY = "readonly"
_PARAM = "param"

_DASH = "-"
_SIMPLE = "simple"

GLOB = re.compile(r"[*?\[]")
DECLARERS = ("local", "declare", "typeset", _READONLY, "export")
SUBSCRIPTED = re.compile(
    r"""
    ^\$
    (\{[\#!]?)?                  # the opening brace, with `#` or `!`
    ([A-Za-z_][A-Za-z0-9_]*)     # the name
    (\[([^\]]*)\])?              # the subscript, in brackets and without
    """,
    re.VERBOSE,
)


def array_words(node: Node) -> list[Word]:
    """The words of a statement that assign an array.

    The words of a statement that assign an array: `name=(...)` and
    `name+=(...)`.

    Args:
        node: The statement.

    Returns:
        The `name=(...)` and `name+=(...)` words.
    """
    return [
        word
        for word in assignment_words(node)
        if any(part.kind == "array" for part in word.parts)
    ]


def declared_as_array(node: Node) -> set[str]:
    """Names a declaration command declares as arrays.

    Names a declaration command declares as arrays (`local -a x`,
    `declare -A y=()`).

    Args:
        node: The statement.

    Returns:
        The names, empty when none is declared as an array.
    """
    if node.kind != _SIMPLE or command_name(node) not in DECLARERS:
        return set()
    if not _has_array_flag(node):
        return set()
    return _declared_names(node)


def _has_array_flag(node: Node) -> bool:
    flags = [
        literal(word) or ""
        for word in node.words_[1:]
        if (literal(word) or "").startswith(_DASH)
    ]
    return any(set(flag[1:]) & {"a", "A"} for flag in flags)


def _declared_names(node: Node) -> set[str]:
    """The names a command declares, each without its `=value`.

    Args:
        node: The statement.

    Returns:
        The names.
    """
    names = set()
    for word in node.words_[1:]:
        text = literal(word) if "=" not in word.text else word.text
        if text and not text.startswith(_DASH):
            names.add(text.split("=", 1)[0])
    return names


def array_names(tree: Outline) -> set[str]:
    """Every name the file treats as an array.

    Args:
        tree: The parsed script.

    Returns:
        The names.
    """
    names: set[str] = set()
    for node in tree.walk():
        if node.kind != _SIMPLE:
            continue
        names |= declared_as_array(node)
        names |= {assigned_name(word) for word in array_words(node)}
        names |= _filled_names(node)
    return {name for name in names if name}


def mapfile_target(node: Node) -> Word | None:
    """The array a `mapfile` or `readarray` call fills.

    The array a `mapfile` or `readarray` call fills: its last plain-name
    argument, or None.

    Args:
        node: The call.

    Returns:
        Its last plain-name argument, or None.
    """
    plain = [
        word
        for word in node.words_[1:]
        if _PLAIN_NAME.fullmatch(literal(word) or "")
    ]
    return plain[-1] if plain else None


def _filled_names(node: Node) -> set[str]:
    """The arrays a `mapfile`, `readarray` or `read -a` call fills.

    Args:
        node: The statement.

    Returns:
        The names.
    """
    name = command_name(node)
    if name in (_MAPFILE, _READARRAY):
        target = mapfile_target(node)
        return {literal(target)} if target is not None else set()
    if name == "read":
        return _read_array_targets(node)
    return set()


def _read_array_targets(node: Node) -> set[str]:
    args = node.words_[1:]
    return {
        literal(args[index + 1]) or ""
        for index, word in enumerate(args)
        if literal(word)
        and literal(word).startswith(_DASH)
        and "a" in literal(word)[1:]
        and index + 1 < len(args)
    }


class _Text:
    """A literal part with an element's `[index]=` taken off.

    Attributes:
        kind: The kind of the part.
        text: Its text.
    """

    def __init__(self, kind: str, text: str) -> None:
        self.kind, self.text = kind, text


def _without_subscript(part):
    match = _INDEX_PREFIX.match(part.text)
    return _Text(part.kind, part.text[match.end() :]) if match else part


def _element_findings(word: Word) -> list[Finding]:
    found = []
    for part in word.parts:
        if part.kind != "array":
            continue
        for element in part.inner:
            why = _unsafe(element)
            if why:
                found.append(Finding(element.line, element.col, why))
    return found


def _unsafe(element: Word) -> str | None:
    for index, part in enumerate(element.parts):
        judged = part
        if index == 0 and part.kind == "lit":
            judged = _without_subscript(part)
        if judged.kind in (_PARAM, "cmdsub", "backtick", "arith", "procsub"):
            return (
                "an array element with an unquoted expansion splits "
                "into several elements; quote it"
            )
        if judged.kind == "lit" and GLOB.search(judged.text):
            return (
                "an array element with an unquoted pattern is "
                "expanded by the shell; quote it"
            )
    return None


def _mapfile(node: Node, outcome: Outcome) -> None:
    """Check one `mapfile` call.

    Check one `mapfile` call: it needs `-t`, it must not read a command
    substitution directly, and when it reads a variable it should run
    only if that variable is tested non-empty.

    Args:
        node: The call.
        outcome: The outcome being built, changed in place.
    """
    if not _has_t(node):
        outcome.findings.append(
            Finding(node.line, node.col, "`mapfile` needs `-t`")
        )
    for redirect in node.redirs:
        why = _herestring_problem(node, redirect)
        if why:
            outcome.findings.append(Finding(node.line, node.col, why))


def _has_t(node: Node) -> bool:
    options = [
        literal(word) or ""
        for word in node.words_[1:]
        if (literal(word) or "").startswith(_DASH)
    ]
    return any(
        option.startswith(_DASH)
        and not option.startswith("--")
        and "t" in option[1:]
        for option in options
    )


def _herestring_problem(node: Node, redirect) -> str | None:
    """What is wrong with a `<<<` that feeds `mapfile`.

    What is wrong with a `<<<` that feeds `mapfile`: a command
    substitution, or a variable not tested non-empty.

    Args:
        node: The `mapfile` call.
        redirect: The here-string redirection.

    Returns:
        The problem, or None.
    """
    if redirect.op != "<<<" or redirect.target is None:
        return None
    if any(
        name.kind in ("cmdsub", "backtick")
        for name in iter_parts(redirect.target.parts)
    ):
        return "capture the output first, then `mapfile` it"
    names = [param_name(name) for name in expansions(redirect.target)]
    if names and not _guarded_by_nonempty_test(node, names):
        return (
            "`mapfile` should run only when the captured output is not empty"
        )
    return None


def _guarded_by_nonempty_test(node: Node, names: list[str]) -> bool:
    """Whether an enclosing `if` tests one of the variables with `-n`.

    Args:
        node: The statement.
        names: The variables, any one of which may be tested.

    Returns:
        True when such an `if` encloses the statement.
    """
    parent = node.parent
    while parent is not None:
        if parent.kind == "if" and any(
            _tests_nonempty(branch, names) for branch in parent.branches
        ):
            return True
        parent = parent.parent
    return False


def _tests_nonempty(branch, names: list[str]) -> bool:
    items = []
    for node in branch.cond:
        items += getattr(node, "items", [])
    text = " ".join(getattr(item, "text", "") for item in items)
    return "-n" in text and any(name and name in text for name in names)


class Arr001(TreeRule):
    """Array elements are literals or quoted; `mapfile` is guarded.

    Array elements are literals or double-quoted expansions; `mapfile`
    has `-t` and a captured, non-empty source.
    """

    rule_id = "BSH-ARR-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _SIMPLE:
                continue
            for word in array_words(node):
                outcome.applicable = True
                outcome.findings += _element_findings(word)
            if command_name(node) in (_MAPFILE, _READARRAY):
                outcome.applicable = True
                _mapfile(node, outcome)
        return outcome


def _why(part, names: set[str], *, quoted: bool) -> str | None:
    if part.kind != _PARAM:
        return None
    match = SUBSCRIPTED.match(part.text)
    if not match or match.group(2) not in names:
        return None
    return _problem(
        (match.group(1) or "{")[1:],
        match.group(2),
        match.group(_SUBSCRIPT_GROUP),
        part.text,
        quoted=quoted,
    )


def _problem(
    prefix: str, name: str, subscript: str | None, text: str, *, quoted: bool
) -> str | None:
    """What is wrong with one expansion of an array, by its subscript.

    What is wrong with one expansion of an array, by its subscript; an
    indexed element is fine.

    Args:
        prefix: The `#` or `!` before the name, if any.
        name: The array's name.
        subscript: The subscript of the expansion.
        text: The text of the expansion.
        quoted: Whether the expansion is quoted.

    Returns:
        The problem, or None; an indexed element is fine.
    """
    if subscript is None:  # `${!name}` is an indirect reference, not the array
        return (
            None
            if prefix == "!"
            else f"`{text}` gives only the first element of `{name}`"
        )
    if subscript == "*":
        return (
            None
            if prefix == "#"
            else f"`{text}` joins the elements of `{name}`; use "
            f'`"${{{name}[@]}}"`'
        )
    if subscript == "@":
        return (
            None
            if prefix in ("#", "!") or quoted
            else f"`{text}` must be in double quotes"
        )
    return None


class Arr002(TreeRule):
    """Arrays are expanded only as `"${name[@]}"`."""

    rule_id = "BSH-ARR-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-002.

        Report each array expansion that is not `"${name[@]}"`: a bare
        name (the first element only), `[*]` (joins the elements) or an
        unquoted `[@]`. Indexed elements and the `#` and `!` forms are
        fine.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        names = array_names(tree)
        if not names:
            return Outcome()
        outcome = Outcome(True)
        for part, quoted in tree.parts():
            why = _why(part, names, quoted=quoted)
            if why is not None:
                outcome.findings.append(Finding(part.line, part.col, why))
        return outcome


def _collect(
    tree: Outline,
) -> tuple[
    dict[str, list[tuple[int, int, set[str]]]],
    list[tuple[Node, str, int, int]],
]:
    """Where arrays are declared, by scope, and where used or filled.

    Args:
        tree: The parsed script.

    Returns:
        The declarations by scope, and the uses.
    """
    declared: dict[str, list[tuple[int, int, set[str]]]] = {}
    uses: list[tuple[Node, str, int, int]] = []
    for node in tree.walk():
        if node.kind != _SIMPLE:
            continue
        scope = enclosing_function(node) or ""
        names = declared_as_array(node)
        if names:
            declared.setdefault(scope, []).extend(
                [(node.line, node.col, {name}) for name in names]
            )
        uses += _uses_in(node)
    return declared, uses


def _uses_in(node: Node) -> list[tuple[Node, str, int, int]]:
    uses = []
    if command_name(node) not in DECLARERS or not declared_as_array(node):
        uses += [
            (node, assigned_name(word), word.line, word.col)
            for word in array_words(node)
        ]
    if command_name(node) in (_MAPFILE, _READARRAY):
        target = mapfile_target(node)
        if target is not None:
            uses.append((node, literal(target), target.line, target.col))
    return uses


def _undeclared(
    uses: list[tuple[Node, str, int, int]],
    declared: dict[str, list[tuple[int, int, set[str]]]],
    supplied: set[str],
) -> list[Finding]:
    found = []
    for node, name, line, col in uses:
        if name in supplied:
            continue
        if not _declared_before(
            declared, enclosing_function(node) or "", name, (line, col)
        ):
            found.append(
                Finding(
                    line,
                    col,
                    f"`{name}` is an array but is not declared "
                    "with `-a` or `-A`",
                )
            )
    return found


def _declared_before(
    declared: dict[str, list[tuple[int, int, set[str]]]],
    scope: str,
    name: str,
    at: tuple[int, int],
) -> bool:
    """Whether a name is declared as an array before a place.

    Whether `name` is declared as an array earlier, in its own function
    or at the top level.

    Args:
        declared: The array declarations, by scope.
        scope: The function holding the use, or empty.
        name: The array's name.
        at: The place of the use.

    Returns:
        True when its function or the top level declares it earlier.
    """

    for key in {scope, ""}:
        earlier = (
            name in declaration[2] and (declaration[0], declaration[1]) < at
            for declaration in declared.get(key, [])
        )
        if any(earlier):
            return True
    return False


class Arr003(TreeRule):
    """Arrays are declared explicitly.

    Arrays are declared explicitly: `local -a`, `declare -a`, or `-A`.
    """

    rule_id = "BSH-ARR-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-003.

        Collect where arrays are declared (by scope) and where each is
        used or filled, then report a use with no earlier declaration in
        its own function or at the top level.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        declared, uses = _collect(tree)
        supplied = (
            set(RUNTIME_STATE) if imports_runtime(tree) else set()
        )  # declared in runtime.sh
        return Outcome(
            bool(uses) or bool(declared), _undeclared(uses, declared, supplied)
        )


def _finding(node: Node) -> Finding | None:
    command = command_name(node)
    if enclosing_function(node) is not None:
        if command in ("declare", "typeset", _READONLY, "export"):
            return Finding(
                node.line,
                node.col,
                f"an array inside a function is `local -a`, not `{command}`",
            )
        return None
    names = declared_as_array(node) or {
        assigned_name(word) for word in array_words(node)
    }
    return _top_level_finding(node, command, names)


def _top_level_finding(
    node: Node, command: str, names: set[str]
) -> Finding | None:
    """A top-level array is `readonly -a`; CLEANUP_PATHS is exempt.

    Args:
        node: The statement.
        command: The declaration command.
        names: The arrays the statement declares.

    Returns:
        The finding, or None.
    """
    names = {name for name in names if name != "CLEANUP_PATHS"}
    if names and not (command == _READONLY and declared_as_array(node)):
        return Finding(
            node.line,
            node.col,
            "a top-level array is a constant: `readonly -a NAME=(...)`",
        )
    return None


class Arr004(TreeRule):
    """A temporary array is `local`, a top-level one `readonly -a`.

    A temporary array is `local` inside a function; a top-level array is
    `readonly -a` (except CLEANUP_PATHS).
    """

    rule_id = "BSH-ARR-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-004.

        Inside a function an array is `local -a`, so `declare`,
        `typeset`, `readonly` and `export` are reported. At the top
        level it is a constant: `readonly -a NAME=(...)`.
        `CLEANUP_PATHS` is exempt.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _SIMPLE:
                continue
            if not (array_words(node) or declared_as_array(node)):
                continue
            outcome.applicable = True
            finding = _finding(node)
            if finding is not None:
                outcome.findings.append(finding)
        return outcome


class Arr005(TreeRule):
    """A command held in a variable is an array, run quoted.

    A command held in a variable is an array run as `"${cmd[@]}"`; no
    other expansion is in command position.
    """

    rule_id = "BSH-ARR-005"
    ARRAY_FORM = re.compile(r'^"\$\{[A-Za-z_][A-Za-z0-9_]*\[@\]\}"$')

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-005.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            word = command_word(node)
            if word is None or is_lookup(node):
                continue
            outcome.applicable = True
            if any(
                part.kind == _PARAM for part in iter_parts(word.parts)
            ) and not self.ARRAY_FORM.match(word.text):
                outcome.findings.append(
                    Finding(
                        word.line,
                        word.col,
                        f"`{word.text}` is run as a command; hold "
                        "the command in an array and run "
                        f'`"${{cmd[@]}}"`',
                    )
                )
        return outcome


class Arr006(TreeRule):
    """`IFS` is assigned only as a prefix to a single `read`."""

    rule_id = "BSH-ARR-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-ARR-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _SIMPLE:
                continue
            for word in assignment_words(node):
                if assigned_name(word) != "IFS":
                    continue
                outcome.applicable = True
                prefix_of_read = (
                    word in node.assigns and command_name(node) == "read"
                )
                if not prefix_of_read:
                    outcome.findings.append(
                        Finding(
                            word.line,
                            word.col,
                            "`IFS` is changed for the rest of the "
                            "script; assign it only as a prefix "
                            "to `read`",
                        )
                    )
        return outcome
