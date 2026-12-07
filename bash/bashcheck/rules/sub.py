# python-kind: library
"""SUB: subshells, background jobs, traps, exec (SUB-001 to SUB-005)."""
from __future__ import annotations

__all__ = ["Sub001", "Sub002", "Sub003", "Sub004", "Sub005"]


from bashcheck.blocks import canonical_lines, code_lines, functions
from bashcheck.commands import (
    calls,
    command_chain,
    command_name,
    effective_command,
    literal,
)
from bashcheck.config import Thresholds
from bashcheck.outline.document import Outline
from bashcheck.outline.nodes import Node
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule
from bashcheck.sources import SourceFile
from bashcheck.statements import (
    assigned_name,
    enclosing_function,
    enclosing_simple,
    function_body,
    next_statement,
    words_of,
)

_SIMPLE = "simple"


def _inside_substitution(node: Node) -> bool:
    return enclosing_simple(node) is not None


def _in_subshell(node: Node) -> bool:
    parent = node.parent
    while parent is not None:
        if parent.kind == "subshell":
            return True
        if parent.kind == _SIMPLE:
            return False  # a command substitution starts a new context
        parent = parent.parent
    return False


class Sub001(TreeRule):
    """`cd` appears only inside a subshell or a command substitution.

    No `pushd` or `popd`.
    """

    rule_id = "BSH-SUB-001"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SUB-001.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in calls(tree):
            name = effective_command(node)[0]
            if name in ("pushd", "popd"):
                outcome.applicable = True
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        f"`{name}` is not allowed; use `( cd dir && ... )`",
                    )
                )
            elif name == "cd":
                outcome.applicable = True
                if not _in_subshell(node) and not _inside_substitution(node):
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "`cd` changes the directory for the "
                            "rest of the script; do it inside `( "
                            "... )`",
                        )
                    )
        return outcome


class Sub002(TreeRule):
    """Subshells do not nest (definition 5)."""

    rule_id = "BSH-SUB-002"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SUB-002.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "subshell":
                outcome.applicable = True
                if _in_subshell(node):
                    outcome.findings.append(
                        Finding(
                            node.line, node.col, "a subshell inside a subshell"
                        )
                    )
        return outcome


def _pid_word(follower):
    """The `pid=$!` assignment that follows a background job.

    Args:
        follower: The statement after the job.

    Returns:
        The word, or None.
    """
    if (
        follower is not None
        and follower.kind == _SIMPLE
        and len(follower.assigns) == 1
        and not follower.words_
        and follower.assigns[0].text.endswith("=$!")
    ):
        return follower.assigns[0]
    return None


def _scope(node: Node) -> Node:
    parent = node.parent
    while parent is not None and parent.kind not in ("function", "script"):
        parent = parent.parent
    return parent


def _declared_local(scope: Node, before: Node, name: str) -> bool:
    for node in scope.walk(into_substitutions=False):
        if (
            node.kind == _SIMPLE
            and words_of(node)[:1] == ["local"]
            and (node.line, node.col) < (before.line, before.col)
            and any(
                (literal(word) or word.text).split("=", 1)[0] == name
                for word in node.words_[1:]
            )
        ):
            return True
    return False


def _waited_for(scope: Node, name: str) -> bool:
    """Whether a scope waits for the background job.

    The wait is `wait "${name}"` as a condition or on the left of `||`
    or `&&`.

    Args:
        scope: The node to search.
        name: The variable that holds the process ID.

    Returns:
        True if it does.
    """
    target = f'"${{{name}}}"'
    return any(
        _node_waits(node, target)
        for node in scope.walk(into_substitutions=False)
    )


def _is_wait(node: Node, target: str) -> bool:
    while node.kind == "pipeline" and len(node.stages) == 1:
        node = node.stages[0]
    return node.kind == _SIMPLE and words_of(node)[:2] == ["wait", target]


def _holds_wait(cond: list[Node], target: str) -> bool:
    """Whether a condition holds the `wait` for the job.

    Args:
        cond: The statements of the condition.
        target: The variable that holds the process ID.

    Returns:
        True if it does.
    """
    return any(_is_wait(node, target) for node in cond)


def _node_waits(node: Node, target: str) -> bool:
    """Whether a node waits for the job as a condition.

    Args:
        node: The node.
        target: The variable that holds the process ID.

    Returns:
        True for a condition of an `if`, `while` or `until` that is the
        `wait`, or a `wait` on the left of `||` or `&&`.
    """
    if node.kind in ("if", "while", "until"):
        conds = (
            [branch.cond for branch in node.branches]
            if node.kind == "if"
            else [node.cond]
        )
        return any(_holds_wait(cond, target) for cond in conds)
    return node.kind == "andor" and any(
        _is_wait(item, target) for item in node.items[:-1]
    )


class Sub003(TreeRule):
    """A background job is recorded in a `local` and waited for.

    `pid=$!` follows the job, and the same function waits for it
    (definition 15).
    """

    rule_id = "BSH-SUB-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SUB-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == _SIMPLE:
                name = command_name(node)
                if name in ("disown", "nohup", "coproc"):
                    outcome.applicable = True
                    outcome.findings.append(
                        Finding(
                            node.line, node.col, f"`{name}` is not allowed"
                        )
                    )
                if name == "wait" and len(node.words_) == 1:
                    outcome.applicable = True
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            "a bare `wait` waits for everything; "
                            "wait for the job's pid",
                        )
                    )
            if node.background:
                outcome.applicable = True
                self._job(source, node, outcome)
        return outcome

    def _job(self, source: SourceFile, job: Node, outcome: Outcome) -> None:
        follower = next_statement(job)
        word = _pid_word(follower)
        if word is None:
            outcome.findings.append(
                Finding(
                    job.line,
                    job.col,
                    "a background job must be followed by `pid=$!`",
                )
            )
            return
        name = assigned_name(word)
        scope = _scope(job)
        if not _declared_local(scope, follower, name):
            outcome.findings.append(
                Finding(
                    word.line,
                    word.col,
                    f"`{name}` is not declared `local` before the job starts",
                )
            )
        if not _waited_for(scope, name):
            outcome.findings.append(
                Finding(
                    job.line,
                    job.col,
                    "the function never uses the status of `wait "
                    f'"${{{name}}}"`',
                )
            )


def _bounds(body: list[Node]) -> tuple[int, int]:
    """Find the part of the top level where the traps go.

    Args:
        body: The top-level statements.

    Returns:
        The index of the last function, and of `main "$@"` or the end.
    """
    last_function = max(
        (index for index, node in enumerate(body) if node.kind == "function"),
        default=-1,
    )
    entry = next(
        (
            index
            for index in range(len(body) - 1, -1, -1)
            if words_of(body[index]) == ["main", '"$@"']
        ),
        len(body),
    )
    return last_function, entry


def _placed(body: list[Node], node, bounds: tuple[int, int]) -> bool:
    index = next(
        (position for position, item in enumerate(body) if item is node), None
    )
    return index is not None and bounds[0] < index < bounds[1]


def _at(node: Node, message: str) -> Finding:
    """A finding at the start of a node.

    Args:
        node: The syntax node.
        message: The finding message.

    Returns:
        The finding.
    """
    return Finding(node.line, node.col, message)


_MISPLACED_TRAP = 'the traps go after the functions and before `main "$@"`'


def _own_traps(tree: Outline) -> list[Node]:
    """Every `trap` outside `trap_signals`, in order.

    Args:
        tree: The parsed file.

    Returns:
        The commands.
    """
    traps = (
        node
        for node in calls(tree)
        if effective_command(node)[0] == "trap"
        and enclosing_function(node) != "trap_signals"
    )
    return sorted(traps, key=lambda node: (node.line, node.col))


class Sub004(Rule):
    """The only traps are the two canonical lines, in their place.

    They come after the functions and before `main "$@"`.
    """

    rule_id = "BSH-SUB-004"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the traps of the script.

        Only the two canonical traps are used (ERR and EXIT), both after
        the functions and before `main "$@"`, and the EXIT trap is
        present.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        body = tree.script.body
        last_function, entry = _bounds(body)
        canonical = (canonical_lines("trap-err"), canonical_lines("trap-exit"))
        findings, has_exit = self._trap_findings(
            source, tree, body, (last_function, entry), canonical
        )
        if not has_exit:
            findings.append(Finding(1, 1, "there is no `trap cleanup EXIT`"))
        return Outcome(True, findings)

    def _trap_findings(
        self,
        source: SourceFile,
        tree: Outline,
        body: list[Node],
        bounds: tuple[int, int],
        canonical: tuple[list[str], list[str]],
    ) -> tuple[list[Finding], bool]:
        """Judge every trap outside `trap_signals`, in order.

        Args:
            source: The file being judged.
            tree: The parsed file.
            body: The top-level statements.
            bounds: The part of the top level where the traps go.
            canonical: The two canonical trap lines.

        Returns:
            The findings, and whether the EXIT trap is among the traps.
        """
        findings = []
        has_exit = False
        for node in _own_traps(tree):
            text = code_lines(source, node.line, node.end_line)
            if text not in canonical:
                findings.append(
                    _at(
                        node, "this trap is not one of the two canonical traps"
                    )
                )
                continue
            has_exit = has_exit or text == canonical[1]
            if not _placed(body, node, bounds):
                findings.append(_at(node, _MISPLACED_TRAP))
        return findings, has_exit


class Sub005(TreeRule):
    """`exec` appears only as the last command of `main`."""

    rule_id = "BSH-SUB-005"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-SUB-005.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        main = functions(source).get("main")
        last = (
            function_body(main)[-1]
            if main is not None and function_body(main)
            else None
        )
        outcome = Outcome()
        for node in calls(tree):
            if "exec" not in command_chain(node):
                continue
            outcome.applicable = True
            if node is not last:
                outcome.findings.append(
                    Finding(
                        node.line,
                        node.col,
                        "`exec` replaces the shell; it is only "
                        "for the last command of `main`",
                    )
                )
        return outcome
