# python-kind: library
"""FLO: control flow (FLO-001 to FLO-010)."""
from __future__ import annotations

__all__ = [
    "ARITH_COMPARISON",
    "Flo001",
    "Flo002",
    "Flo003",
    "Flo004",
    "Flo005",
    "Flo006",
    "Flo007",
    "Flo008",
    "Flo009",
    "Flo010",
    "GLOB",
    "VARIABLE",
]

import re

from bashcheck.blocks import functions
from bashcheck.calls import trap_handlers
from bashcheck.commands import calls, command_name, literal
from bashcheck.config import Thresholds
from bashcheck.libraries import is_runtime_path
from bashcheck.outline import Node, Outline, Part, Word
from bashcheck.rules.base import Finding, Outcome, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import function_body, iter_parts, words_of

_COMPARISON_ITEMS = 3

_DASH = "-"
_FOR = "for"

_SIMPLE = "simple"
_UNTIL = "until"
_WHILE = "while"

VARIABLE = re.compile(r'^"?\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?"?$')
ARITH_COMPARISON = re.compile(
    r"""
    ^\s*([A-Za-z_][A-Za-z0-9_]*)    # the variable
    \s*==\s*[0-9]+\s*$              # compared with a number
    """,
    re.VERBOSE,
)
GLOB = re.compile(r"[*?\[]")


def _ifs(tree) -> list[Node]:
    return [node for node in tree.walk() if node.kind == "if"]


def _is_colon(node: Node) -> bool:
    return (
        node.kind == _SIMPLE
        and not node.assigns
        and not node.redirs
        and words_of(node) == [":"]
    )


class Flo001(TreeRule):
    """An `if` has at most `max_elif_branches` `elif` branches."""

    rule_id = "BSH-FLO-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in _ifs(tree):
            outcome.applicable = True
            elifs = [branch for branch in node.branches if branch.kw == "elif"]
            if len(elifs) > config.max_elif_branches:
                extra = elifs[config.max_elif_branches]
                outcome.findings.append(
                    Finding(
                        extra.line,
                        extra.col,
                        f"{len(elifs)} `elif` branches; the limit "
                        f"is {config.max_elif_branches}",
                    )
                )
        return outcome


def _test_variable(node: Node) -> str | None:
    """The variable of a test that compares it with a plain literal.

    `[[ $x == literal ]]` or `[ $x = literal ]`: the variable, when the
    literal has no glob character.

    Args:
        node: The statement.

    Returns:
        The variable, or None.
    """
    items = [getattr(item, "text", None) for item in node.items]
    words = node.items
    if _compares_to_a_literal(items, words):
        match = VARIABLE.match(items[0] or "")
        literal_value = words[2].static_value()
        if (
            match
            and literal_value is not None
            and not GLOB.search(literal_value)
        ):
            return match.group(1)
    return None


def _compares_to_a_literal(items: list[str | None], words: list[Word]) -> bool:
    return (
        len(items) == _COMPARISON_ITEMS
        and items[1] in ("==", "=")
        and hasattr(words[2], "static_value")
    )


class Flo002(TreeRule):
    """An `if` chain on one variable against literals is a `case`.

    An `if`/`elif` chain on one variable against literals is a `case`
    (definition 3).
    """

    rule_id = "BSH-FLO-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in _ifs(tree):
            if len(node.branches) < 2:
                continue
            outcome.applicable = True
            names = {self._variable(branch.cond) for branch in node.branches}
            if len(names) == 1 and None not in names:
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        f"every branch compares `{names.pop()}` "
                        "with a literal; use `case`",
                    )
                )
        return outcome

    def _variable(self, cond: list[Node]) -> str | None:
        """The one variable a condition compares with literals.

        The one variable a condition compares with literals, or None.

        Args:
            cond: The condition.

        Returns:
            The variable, or None.
        """
        if len(cond) != 1:
            return None
        node = cond[0]
        if node.kind == "andor":
            return self._alternatives(node)
        if node.kind == "arith":
            match = ARITH_COMPARISON.match(node.text)
            return match.group(1) if match else None
        return _test_variable(node) if node.kind == "test" else None

    def _alternatives(self, node: Node) -> str | None:
        """The one variable that every alternative of an `||` compares.

        `a == 1 || a == 2`: the one variable every alternative compares.

        Args:
            node: The statement.

        Returns:
            The variable, or None.
        """
        if any(op != "||" for op in node.ops):
            return None
        names = {self._variable([item]) for item in node.items}
        return names.pop() if len(names) == 1 else None


class Flo003(TreeRule):
    """An `if` with any `elif` ends with an explicit `else`."""

    rule_id = "BSH-FLO-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in _ifs(tree):
            if len(node.branches) > 1:
                outcome.applicable = True
                if node.else_body is None:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "an `if` with `elif` has no `else`",
                        )
                    )
        return outcome


def _has_a_default(case: Node) -> bool:
    """Whether a `case` has a branch with the pattern `*`.

    Args:
        case: The `case` statement.

    Returns:
        True when it has.
    """
    return any(
        any(pattern.text == "*" for pattern in branch.patterns)
        for branch in case.branches
    )


class Flo004(TreeRule):
    """Every `case` has a `*)` branch."""

    rule_id = "BSH-FLO-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-004.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "case":
                outcome.applicable = True
                if not _has_a_default(node):
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "this `case` has no `*)` branch",
                        )
                    )
        return outcome


def _bodies(node: Node) -> list[list[Node]]:
    """The statement lists of an `if`, a loop or a group.

    The statement lists of an `if`, a loop or a group; a `case` is
    judged branch by branch.

    Args:
        node: The statement.

    Returns:
        The statement lists.
    """
    if node.kind == "if":
        return [branch.body for branch in node.branches] + (
            [node.else_body] if node.else_body is not None else []
        )
    if node.kind in (_WHILE, _UNTIL, _FOR, "select", "group"):
        return [node.body]
    return []


def _case_findings(node: Node) -> list[Finding]:
    found = []
    for branch in node.branches:
        if not branch.body:
            found.append(
                Finding(
                    branch.line, branch.col, "this `case` branch does nothing"
                )
            )
        elif len(branch.body) == 1 and _is_colon(branch.body[0]):
            found.append(
                Finding(
                    branch.body[0].line,
                    branch.body[0].col,
                    "this `case` branch is only `:`",
                )
            )
    return found


class Flo005(TreeRule):
    """No empty branch, and no branch containing only `:`.

    No empty branch, and no branch containing only `:` (definition 4).
    """

    rule_id = "BSH-FLO-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-005.

        Report a branch, loop body or group that is only `:`, and a
        `case` branch that is empty or only `:`. Applicable to a file
        that has any of these constructs.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "case":
                outcome.applicable = outcome.applicable or bool(node.branches)
                outcome.findings += _case_findings(node)
            for body in _bodies(node):
                outcome.applicable = True
                if len(body) == 1 and _is_colon(body[0]):
                    outcome.findings.append(
                        Finding(
                            body[0].line,
                            body[0].col,
                            "this branch is only `:`; invert the condition",
                        )
                    )
        return outcome


def _status_parts(node: Node) -> list[Part]:
    found = []
    for word in node.words():
        found += [
            part
            for part in iter_parts(word.parts)
            if part.kind == "param" and part.text in ("$?", "${?}")
        ]
    return found


def _handler_nodes(source: SourceFile, tree: Outline) -> set[int]:
    """Every node inside a function that a trap names.

    The identities of every node inside a function that a trap names.

    Args:
        source: The file being judged.
        tree: The parsed script.

    Returns:
        The identities of the nodes.
    """
    handlers = trap_handlers(tree)
    if is_runtime_path(source.path):
        # the traps are in the importing script
        handlers = handlers | {"on_error", "cleanup"}
    inside = set()
    for name, fn in functions(source).items():
        if name in handlers:
            inside.update(id(inner) for inner in function_body(fn)[0].walk())
    return inside


class Flo006(TreeRule):
    """`$?` is not tested."""

    rule_id = "BSH-FLO-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-006.

        Report each test of `$?`, except inside the first statement of a
        function that a `trap` names as its handler.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        exempt = _handler_nodes(source, tree)
        outcome = Outcome()
        for node in tree.walk():
            if id(node) in exempt:
                continue
            for part in _status_parts(node):
                outcome.applicable = True
                outcome.findings.append(
                    Finding(
                        part.line,
                        part.col,
                        "`$?` is tested; use `if cmd; then` or "
                        "`cmd || handler`",
                    )
                )
        return outcome


def _canonical_read(cond: Node) -> bool:
    """Whether a condition is `IFS= read -r name`.

    `IFS= read -r name`: an empty `IFS`, the one option `-r`, and one
    variable.

    Args:
        cond: The loop's condition.

    Returns:
        True for an empty `IFS`, the one option `-r` and one variable.
    """
    return (
        _empty_ifs(cond)
        and _options(cond) == ["-r"]
        and len(_names(cond)) == 1
    )


def _options(cond: Node) -> list[str]:
    return [
        literal(word)
        for word in cond.words_[1:]
        if (literal(word) or "").startswith(_DASH)
    ]


def _names(cond: Node) -> list[Word]:
    return [
        word
        for word in cond.words_[1:]
        if not (literal(word) or _DASH).startswith(_DASH)
    ]


def _empty_ifs(cond: Node) -> bool:
    return any(
        word.text in ("IFS=", "IFS=''", 'IFS=""') for word in cond.assigns
    )


class Flo007(TreeRule):
    """A loop that reads lines uses `while IFS= read -r line`.

    A loop that reads lines uses `while IFS= read -r line` (one
    variable).
    """

    rule_id = "BSH-FLO-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-007.

        A `while` loop that reads lines is `while IFS= read -r name`:
        empty `IFS`, the single option `-r` and one variable.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for loop in tree.walk():
            if loop.kind != _WHILE:
                continue
            for cond in loop.cond:
                if cond.kind != _SIMPLE or command_name(cond) != "read":
                    continue
                outcome.applicable = True
                if not _canonical_read(cond):
                    outcome.findings.append(
                        Finding(
                            cond.line,
                            cond.col,
                            "a line-reading loop is `while IFS= read -r line`",
                        )
                    )
        return outcome


def _is_endless(loop: Node) -> bool:
    """`while true`, `while :` or `until false`.

    Args:
        loop: The loop.

    Returns:
        True for `while true`, `while :` or `until false`.
    """
    if (
        loop.kind not in (_WHILE, _UNTIL)
        or len(loop.cond) != 1
        or loop.cond[0].kind != _SIMPLE
    ):
        return False
    words = words_of(loop.cond[0])
    return (loop.kind == _WHILE and words in (["true"], [":"])) or (
        loop.kind == _UNTIL and words == ["false"]
    )


def _exits(node: Node, *, nested: bool) -> bool:
    """Whether a statement leaves the loop.

    `return` or `exit`, or a `break` that is not inside a loop nested in
    the body.

    Args:
        node: The statement.
        nested: Whether the statement is inside a loop nested in the
            body.

    Returns:
        True for `return`, `exit` or a `break` of this loop.
    """
    if node.kind != _SIMPLE:
        return False
    name = command_name(node)
    return name in ("return", "exit") or (name == "break" and not nested)


class Flo008(TreeRule):
    """An endless loop must contain a way out.

    `while true`, `while :` and `until false` must contain a `break`,
    `return` or `exit`.
    """

    rule_id = "BSH-FLO-008"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-008.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for loop in tree.walk():
            if not _is_endless(loop):
                continue
            outcome.applicable = True
            if not self._leaves(loop.body):
                outcome.findings.append(
                    Finding(
                        loop.line,
                        loop.col,
                        "this loop never ends: it has no `break`, "
                        "`return` or `exit`",
                    )
                )
        return outcome

    def _leaves(self, body: list[Node], *, nested: bool = False) -> bool:
        for node in body:
            if _exits(node, nested=nested):
                return True
            if node.kind == "function":
                continue
            inside = nested or node.kind in (_WHILE, _UNTIL, _FOR, "select")
            for lst in node.body_lists():
                if self._leaves(lst, nested=inside):
                    return True
        return False


class Flo009(TreeRule):
    """`break` and `continue` take no numeric argument."""

    rule_id = "BSH-FLO-009"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-009.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            if command_name(node) in ("break", "continue"):
                outcome.applicable = True
                if len(node.words_) > 1:
                    arg = node.words_[1]
                    outcome.findings.append(
                        Finding(
                            arg.line,
                            arg.col,
                            f"`{node.words_[0].text}` takes no argument",
                        )
                    )
        return outcome


def _glob_words(loop: Node) -> list[Word]:
    """The words a `for` loop runs over that hold a glob character.

    Args:
        loop: The `for` loop.

    Returns:
        The words.
    """
    if loop.kind != _FOR or not loop.items:
        return []
    return [
        word
        for word in loop.items
        if any(
            part.kind == "lit" and GLOB.search(part.text)
            for part in word.parts
        )
    ]


def _nullglob_on(changes: list[tuple[int, int, bool]], loop: Node) -> bool:
    """The latest `shopt` before the loop sets nullglob.

    Args:
        changes: The `shopt` changes to nullglob.
        loop: The `for` loop.

    Returns:
        True when it does.
    """
    earlier = [
        on for line, col, on in changes if (line, col) < (loop.line, loop.col)
    ]
    return bool(earlier and earlier[-1])


def _nullglob_states(words: list[str]) -> list[bool]:
    """What one `shopt` command does to nullglob.

    For one `shopt` command: True each time it sets nullglob (`-s`),
    False each time it unsets it (`-u`).

    Args:
        words: The words of the command.

    Returns:
        True for each time it sets it, False for each time it unsets.
    """
    states, mode = [], None
    for word in words:
        if word == "-s":
            mode = True
        elif word == "-u":
            mode = False
        elif word == "nullglob" and mode is not None:
            states.append(mode)
    return states


class Flo010(TreeRule):
    """A `for` loop over a glob needs `nullglob` set earlier.

    A `for` loop over a glob needs `shopt -s nullglob` set earlier (a
    risky rule).
    """

    rule_id = "BSH-FLO-010"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-FLO-010.

        A `for` loop over a glob needs `shopt -s nullglob` earlier in
        the file. The latest earlier `shopt` that sets or unsets
        `nullglob` decides.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        changes = _nullglob_changes(tree)
        outcome = Outcome()
        for loop in tree.walk():
            for word in _glob_words(loop):
                outcome.applicable = True
                if not _nullglob_on(changes, loop):
                    outcome.findings.append(
                        Finding(
                            word.line,
                            word.col,
                            "a glob needs `shopt -s nullglob` "
                            "earlier in the script",
                        )
                    )
        return outcome


def _nullglob_changes(tree: Outline) -> list[tuple[int, int, bool]]:
    """Each place a `shopt` sets or unsets nullglob, in file order.

    Args:
        tree: The parsed script.

    Returns:
        The (line, column, set or unset) of each, sorted.
    """
    changes = []
    for node in calls(tree):
        if command_name(node) == "shopt":
            changes += [
                (node.line, node.col, state)
                for state in _nullglob_states(words_of(node))
            ]
    return sorted(changes)
