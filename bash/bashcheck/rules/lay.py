# python-kind: library
"""LAY: how the file is laid out (LAY-001 to LAY-011)."""
from __future__ import annotations

__all__ = [
    "Lay001",
    "Lay002",
    "Lay003",
    "Lay004",
    "Lay005",
    "Lay006",
    "Lay007",
    "Lay008",
    "Lay009",
    "Lay010",
    "Lay011",
    "STATE_NAMES",
]

from abc import abstractmethod
import re

from bashcheck.blocks import is_version_guard
from bashcheck.commands import is_declaration, is_let, literal
from bashcheck.config import Thresholds
from bashcheck.outline import Node, Outline
from bashcheck.rules.base import Finding, Outcome, Rule, TreeRule, plural
from bashcheck.sources import SourceFile


_DECLARED = re.compile(r"^([A-Za-z_]\w*)(\+?=|$)")

_RUNTIME = "runtime"
_GROUP_BY_COMMAND = {
    "set": "strict",
    "shopt": _RUNTIME,
    "export": _RUNTIME,
    "trap": "traps",
}

_WHILE = "while"
_UNTIL = "until"
_FOR = "for"
_SELECT = "select"
_FUNCTION = "function"
_CASE = "case"

_ENVIRONMENT = "environment"
_IF = "if"


def _end_line(node: Node) -> int:
    """The last line of a statement, here-documents included.

    The last line of a statement, counting the body of a here-document.

    Args:
        node: The statement.

    Returns:
        The line number.
    """
    last = node.end_line
    for inner in node.walk():
        for redirect in inner.redirs:
            if redirect.heredoc is not None:
                last = max(last, redirect.heredoc["end_line"])
    return last


class Lay001(Rule):
    """Indent with spaces.

    Indent with spaces. No tabs outside quoted strings and here-document
    bodies.
    """

    rule_id = "BSH-LAY-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-001.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.real_lines:
            return Outcome()
        tree = source.outline
        outcome = Outcome(applicable=True)
        for number, line in source.real_lines:
            tab = line.find("\t")
            if tab < 0 or (
                tree is not None
                and tree.in_data(source.line_starts[number - 1] + tab)
            ):
                continue
            outcome.findings.append(
                Finding(
                    number,
                    len(line[:tab].encode("utf-8")) + 1,
                    "the line contains a tab",
                )
            )
        return outcome


STATE_NAMES = {"RUN_LOG", "CLEANUP_PATHS"}


def _group(node: Node) -> str:
    """The top-level group a statement belongs to.

    The top-level group a statement belongs to. A statement that is not
    a named command (an `if`, a `&&` list, `let`, a declaration with no
    name) sits with the environment block, like the line that reads a
    configuration file.

    Args:
        node: The statement.

    Returns:
        The name of the group.
    """
    node = _negated_command(node)
    if node.kind == _FUNCTION:
        return "function " + node.name
    if node.kind == _IF:
        return "guard" if is_version_guard(node) else _ENVIRONMENT
    if node.kind != "simple" or not node.words_:
        return _ENVIRONMENT
    return _simple_group(node)


def _negated_command(node: Node) -> Node:
    """`! cmd` is the command it negates.

    Args:
        node: The statement.

    Returns:
        The command, or the node itself.
    """
    if node.kind == "pipeline" and node.negated and len(node.stages) == 1:
        return node.stages[0]
    return node


def _simple_group(node: Node) -> str:
    if is_declaration(node):
        return _declaration_group(node)
    if is_let(node):
        return _ENVIRONMENT
    return _command_group(node)


def _declaration_group(node: Node) -> str:
    """The group of a declaration statement.

    The group of `readonly`, `export`, `declare` and `local` statements.

    Args:
        node: The statement.

    Returns:
        The name of the group.
    """
    variant, name = node.words_[0].text, _declared_name(node)
    if variant == "readonly":
        return _readonly_group(node, name)
    if variant == "export":
        return _RUNTIME
    if name in STATE_NAMES:
        return "constants"
    return "other" if name else _ENVIRONMENT


def _readonly_group(node: Node, name: str) -> str:
    """The group of one `readonly` statement.

    A `readonly NAME="${NAME:-default}"` is an imported value (the
    environment block); any other is a constant.

    Args:
        node: The statement.
        name: The variable's name.

    Returns:
        The environment block or the constants.
    """
    if not name:
        return _ENVIRONMENT
    text = [
        word.text for word in node.words_[1:] if word.text.startswith(name)
    ][
        0
    ]  # `name` came from one of them
    shaped = re.match(
        re.escape(name) + r'\+?=["]?\$\{' + re.escape(name) + r":[-?]", text
    )
    return _ENVIRONMENT if shaped else "constants"


def _command_group(node: Node) -> str:
    """The group of an ordinary command, by the command it runs.

    The group of an ordinary command, by the command it runs.

    Args:
        node: The statement.

    Returns:
        The name of the group.
    """

    word = literal(node.words_[0])
    if word is None:
        return _ENVIRONMENT
    group = _GROUP_BY_COMMAND.get(word, "other")
    if (
        word == "main"
        and len(node.words_) == 2
        and node.words_[1].text == '"$@"'
    ):
        group = "entry"
    return group


def _declared_name(node: Node) -> str:
    """The variable a declaration names.

    The variable a declaration names: the first argument that is a name
    or an assignment.

    Args:
        node: The statement.

    Returns:
        The first argument that is a name or assignment, or empty.
    """
    for word in node.words_[1:]:
        match = _DECLARED.match(word.text)
        if match:
            return match.group(1)
    return ""


def _group_start(source: SourceFile, line: int) -> int:
    """The first line of a statement or of the comment block above it.

    The first line of the comment block directly above the statement, or
    the statement's own line.

    Args:
        source: The file being judged.
        line: The line of the statement.

    Returns:
        The line number.
    """
    tree, start = source.outline, line
    while start > 1:
        above = source.lines[start - 2]
        is_comment = above.strip().startswith("#") and not (
            tree is not None and tree.in_data(source.line_starts[start - 2])
        )
        if not is_comment:
            break
        start -= 1
    return start


class Lay002(Rule):
    """Top-level groups are separated by exactly one blank line.

    Top-level groups are separated by exactly one blank line, and there
    is none inside a group. The groups are: the strict-mode line; the
    version guard; the `shopt` and locale lines; the environment block
    (`readonly NAME="${NAME:-...}"`); the other constants and state;
    each function; the traps; the entry point. A comment block belongs
    to the statement under it.
    """

    rule_id = "BSH-LAY-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-002.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        tree = source.outline
        if tree is None or len(tree.script.body) < 2:
            return Outcome()
        statements = tree.script.body
        outcome = Outcome(applicable=True)
        for previous, current in zip(statements, statements[1:]):
            want = 0 if _group(previous) == _group(current) else 1
            got = self._blank_lines(source, previous, current)
            if got != want:
                outcome.findings.append(
                    Finding(
                        current.line,
                        1,
                        f"expected {plural(want, 'blank line')} "
                        "before this group, found "
                        f"{plural(got, 'blank line')}",
                    )
                )
        return outcome

    def _blank_lines(
        self, source: SourceFile, previous: Node, current: Node
    ) -> int:
        """The blank lines between a statement and the next group.

        The blank lines between the end of one statement and the start
        of the group of the next.

        Args:
            source: The file being judged.
            previous: The earlier statement.
            current: The later statement.

        Returns:
            The count.
        """
        start = _group_start(source, current.line)
        return sum(
            1
            for index in range(_end_line(previous) + 1, start)
            if index <= len(source.real_lines)
            and not source.lines[index - 1].strip()
        )


class Lay003(TreeRule):
    """`then` and `do` share the line with their keyword.

    `then` and `do` share the line with `if`, `while`, `for` (`; then`):
    neither starts a line of its own.
    """

    rule_id = "BSH-LAY-003"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-003.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome(applicable=True)
        for node in tree.walk():
            positions = []
            if node.kind == _IF:
                positions = [branch.then_pos for branch in node.branches]
            elif node.kind in (_WHILE, _UNTIL, _FOR, _SELECT):
                positions = [node.do_pos]
            outcome.findings += [
                Finding(
                    line,
                    1,
                    "put `then` or `do` on the line of "
                    "its `if`, `while` or `for`, after a "
                    "`;`",
                )
                for line, col in positions
                if source.lines[line - 1][: col - 1].strip() == ""
            ]
        outcome.findings.sort(key=lambda finding: finding.line)
        return outcome


def _list_findings(
    opener_line: int | None, statements: list[Node]
) -> list[Finding]:
    """The statements of one list that share a line or end in `;`.

    The statements of one list: none shares a line with the opener or
    the command before it, none ends in `;`.

    Args:
        opener_line: The line of the list's opener, or None.
        statements: The statements.

    Returns:
        The findings.
    """
    found = []
    previous_end = opener_line or 0
    for statement in statements:
        if previous_end and statement.line <= previous_end:
            found.append(
                Finding(
                    statement.line,
                    statement.col,
                    "this command shares a line with another "
                    "command; put each on its own line",
                )
            )
        if statement.semicolon is not None and not statement.background:
            found.append(
                Finding(
                    statement.semicolon[0],
                    statement.semicolon[1],
                    "a `;` ends this command; put the next "
                    "command on its own line instead",
                )
            )
        previous_end = _end_line(statement)
    return found


def _lists(tree: Outline):
    """The statement lists of the script and of everything in it.

    (the line of the opener or None, the statements) of the script and
    of every block, branch and loop in it.

    Args:
        tree: The parsed script.

    Yields:
        The (opener line or None, statements) pairs.
    """
    yield None, tree.script.body
    for node in tree.walk():
        yield from _node_lists(node)


def _node_lists(node: Node):
    if node.kind in ("group", "subshell"):
        yield node.line, node.body
    elif node.kind == _IF:
        yield from _if_lists(node)
    elif node.kind in (_WHILE, _UNTIL, _FOR, _SELECT):
        yield node.do_pos[0], node.body
    elif node.kind == _CASE:
        for branch in node.branches:
            yield None, branch.body  # the pattern line is LAY-011's


def _if_lists(node: Node):
    for branch in node.branches:
        yield branch.then_pos[0], branch.body
    if node.else_body is not None:
        yield node.else_pos[0], node.else_body


class Lay004(TreeRule):
    """One command per line.

    `;` is used only before `then` and `do`.
    """

    rule_id = "BSH-LAY-004"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-004.

        Each command is on its own line: none shares a line with the
        opener of its block or with the command before it, and none ends
        in `;` except a background `&`. One finding per line.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        found: list[Finding] = []
        for opener_line, statements in _lists(tree):
            found += _list_findings(opener_line, statements)
        first: dict[int, Finding] = {}
        for finding in found:
            first.setdefault(
                finding.line, finding
            )  # a line that breaks the rule in two ways is reported once
        return Outcome(
            True,
            sorted(
                first.values(),
                key=lambda finding: (finding.line, finding.column),
            ),
        )


class Lay005(Rule):
    """Maximum line length: the threshold `max_line_length`."""

    rule_id = "BSH-LAY-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-005.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        if not source.real_lines:
            return Outcome()
        tree, limit = source.outline, config.max_line_length
        outcome = Outcome(applicable=True)
        for number, line in source.real_lines:
            # a line that starts inside a here-document or a multi-line
            # string is data and cannot be wrapped
            if len(line) <= limit or (
                tree is not None
                and tree.in_data(source.line_starts[number - 1])
            ):
                continue
            outcome.findings.append(
                Finding(
                    number,
                    len(line[:limit].encode("utf-8")) + 1,
                    f"the line is {len(line)} characters; the "
                    f"limit is {limit}",
                )
            )
        return outcome


class Lay006(TreeRule):
    """Maximum function length: `max_function_lines`.

    Maximum function length, from the `name() {` line to the closing
    brace: `max_function_lines`.
    """

    rule_id = "BSH-LAY-006"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-006.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == _FUNCTION:
                outcome.applicable = True
                lines = node.end_line - node.line + 1
                if lines > config.max_function_lines:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"function {node.name} is {lines} "
                            "lines; the limit is "
                            f"{config.max_function_lines}",
                        )
                    )
        return outcome


def _adds_level(node: Node) -> bool:
    if node.kind in (_WHILE, _UNTIL, _FOR, _SELECT, _CASE, "subshell", _IF):
        return True
    return node.kind == "group" and not (
        node.parent is not None and node.parent.kind == _FUNCTION
    )


class Lay007(TreeRule):
    """Maximum block nesting depth: `max_nesting_depth`.

    Maximum block nesting depth: `max_nesting_depth`. A function's own
    braces do not count; each `if`, loop, `case`, subshell and group
    inside does (definition 7).
    """

    rule_id = "BSH-LAY-007"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-007.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome, limit = Outcome(), config.max_nesting_depth

        def visit(node: Node, depth: int) -> None:
            if _adds_level(node):
                outcome.applicable = True
                depth += 1
                if depth == limit + 1:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"blocks are nested {depth} deep; the "
                            f"limit is {limit}",
                        )
                    )
            for child in node.children():
                visit(child, depth)
            for statements in node.substitutions():
                for child in statements:
                    visit(child, depth)

        visit(tree.script, 0)
        return outcome


class _Chains(TreeRule):
    """A run of operands joined by one operator, over a threshold.

    A run of operands joined by one kind of operator, longer than a
    threshold.
    """

    kind = ""
    what = ""

    @abstractmethod
    def limit(self, config: Thresholds) -> int:
        """The most operands the rule allows.

        Args:
            config: The thresholds.

        Returns:
            The limit.
        """

    def operands(self, node: Node) -> list[Node]:
        """The operands of a chain.

        Args:
            node: The chain.

        Returns:
            The statements of the list or the stages of the pipeline.
        """
        return node.items if node.kind == "andor" else node.stages

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Report each chain with more operands than the limit.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        limit, outcome = self.limit(config), Outcome()
        for node in tree.walk():
            if node.kind == self.kind and len(self.operands(node)) >= 2:
                outcome.applicable = True
                count = len(self.operands(node))
                if count > limit:
                    outcome.findings.append(
                        Finding(
                            node.line,
                            node.col,
                            f"{count} {self.what}; the limit is {limit}",
                        )
                    )
        return outcome


class Lay008(_Chains):
    """Maximum `&&`/`||` list length: `max_list_chain`."""

    rule_id = "BSH-LAY-008"
    kind = "andor"
    what = "commands are chained with && or ||"

    def limit(self, config: Thresholds) -> int:
        """The most commands BSH-LAY-008 allows in a list.

        Args:
            config: The thresholds.

        Returns:
            The limit.
        """
        return config.max_list_chain


class Lay009(_Chains):
    """Maximum pipeline stages: `max_pipeline_stages`."""

    rule_id = "BSH-LAY-009"
    kind = "pipeline"
    what = "stages are piped together"

    def limit(self, config: Thresholds) -> int:
        """The most stages BSH-LAY-009 allows in a pipeline.

        Args:
            config: The thresholds.

        Returns:
            The limit.
        """
        return config.max_pipeline_stages


class Lay010(Rule):
    """Maximum file length: `max_file_lines`."""

    rule_id = "BSH-LAY-010"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Judge the file against BSH-LAY-010.

        Args:
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        count = len(source.real_lines)
        if not count:
            return Outcome()
        outcome = Outcome(applicable=True)
        if count > config.max_file_lines:
            outcome.findings.append(
                Finding(
                    config.max_file_lines + 1,
                    1,
                    f"the file is {count} lines; the limit is "
                    f"{config.max_file_lines}",
                )
            )
        return outcome


def _problem(branch) -> str:
    pattern_end = branch.patterns[-1].line + branch.patterns[-1].text.count(
        "\n"
    )
    last = pattern_end
    if branch.body:
        if branch.body[0].line <= pattern_end:
            return (
                "the body starts on the pattern's line; put it on the "
                "next line"
            )
        last = _end_line(branch.body[-1])
    if branch.term_pos is not None and branch.term_pos[0] <= last:
        return (
            "`;;` shares a line with the pattern or the body; put it "
            "on its own line"
        )
    return ""


class Lay011(TreeRule):
    """Each `case` pattern and `;;` has its own place.

    Each `case` pattern is on its own line, its body is indented two
    spaces, and `;;` is on its own line.
    """

    rule_id = "BSH-LAY-011"

    def check_tree(
        self, tree: Outline, source: SourceFile, config: Thresholds
    ) -> Outcome:
        """Judge the file against BSH-LAY-011.

        Args:
            tree: The parsed script.
            source: The file being judged.
            config: The thresholds.

        Returns:
            What the rule found.
        """
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != _CASE:
                continue
            for branch in node.branches:
                outcome.applicable = True
                detail = _problem(branch)
                if detail:
                    first = branch.patterns[0]
                    outcome.findings.append(
                        Finding(first.line, first.col, detail)
                    )
        return outcome
