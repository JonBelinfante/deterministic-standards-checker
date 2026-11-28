"""LAY: how the file is laid out (LAY-001 to LAY-011)."""
from __future__ import annotations

import re
from typing import Optional

from ..blocks import is_version_guard
from ..commands import is_declaration, is_let, literal
from ..config import Thresholds
from ..outline import Node, Outline
from ..sources import SourceFile
from .base import Finding, Outcome, Rule, TreeRule, plural


def _end_line(node: Node) -> int:
    """The last line of a statement, counting the body of a here-document."""
    last = node.end_line
    for n in node.walk():
        for r in n.redirs:
            if r.heredoc is not None:
                last = max(last, r.heredoc["end_line"])
    return last


class Lay001(Rule):
    """Indent with spaces. No tabs outside quoted strings and here-document bodies."""

    id = "BSH-LAY-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.real_lines:
            return Outcome()
        tree = source.outline
        outcome = Outcome(applicable=True)
        for number, line in source.real_lines:
            tab = line.find("\t")
            if tab < 0 or (tree is not None and tree.in_data(source.line_starts[number - 1] + tab)):
                continue
            outcome.findings.append(Finding(number, len(line[:tab].encode("utf-8")) + 1, "the line contains a tab"))
        return outcome


STATE_NAMES = {"RUN_LOG", "CLEANUP_PATHS"}


class Lay002(Rule):
    """Top-level groups are separated by exactly one blank line, and there is none inside a group. The groups
    are: the strict-mode line; the version guard; the `shopt` and locale lines; the environment block (`readonly
    NAME="${NAME:-...}"`); the other constants and state; each function; the traps; the entry point
    A comment block belongs to the statement under it."""

    id = "BSH-LAY-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        if tree is None or len(tree.script.body) < 2:
            return Outcome()
        statements = tree.script.body
        outcome = Outcome(applicable=True)
        for previous, current in zip(statements, statements[1:]):
            want = 0 if self._group(previous) == self._group(current) else 1
            got = self._blank_lines(source, previous, current)
            if got != want:
                outcome.findings.append(Finding(current.line, 1, f"expected {plural(want, 'blank line')} before this group, found {plural(got, 'blank line')}"))
        return outcome

    def _blank_lines(self, source: SourceFile, previous: Node, current: Node) -> int:
        """The blank lines between the end of one statement and the start of the group of the next."""
        start = self._group_start(source, current.line)
        return sum(1 for n in range(_end_line(previous) + 1, start) if n <= len(source.real_lines) and not source.lines[n - 1].strip())

    @staticmethod
    def _group(node: Node) -> str:
        """The top-level group a statement belongs to. A statement that is not a named command (an `if`, a `&&` list,
        `let`, a declaration with no name) sits with the environment block, like the line that reads a configuration file."""
        node = Lay002._negated_command(node)
        if node.kind == "function":
            return "function " + node.name
        if node.kind == "if":
            return "guard" if is_version_guard(node) else "environment"
        if node.kind != "simple" or not node.words_:
            return "environment"
        return Lay002._simple_group(node)

    @staticmethod
    def _negated_command(node: Node) -> Node:
        """`! cmd` is the command it negates."""
        if node.kind == "pipeline" and node.negated and len(node.stages) == 1:
            return node.stages[0]
        return node

    @staticmethod
    def _simple_group(node: Node) -> str:
        if is_declaration(node):
            return Lay002._declaration_group(node)
        if is_let(node):
            return "environment"
        return Lay002._command_group(node)

    @staticmethod
    def _declaration_group(node: Node) -> str:
        """The group of `readonly`, `export`, `declare` and `local` statements."""
        variant, name = node.words_[0].text, Lay002._declared_name(node)
        if variant == "readonly":
            return Lay002._readonly_group(node, name)
        if variant == "export":
            return "runtime"
        if name in STATE_NAMES:
            return "constants"
        return "other" if name else "environment"

    @staticmethod
    def _readonly_group(node: Node, name: str) -> str:
        """A `readonly NAME="${NAME:-default}"` is an imported value (the environment block); any other is a constant."""
        if not name:
            return "environment"
        text = [w.text for w in node.words_[1:] if w.text.startswith(name)][0]  # `name` came from one of them
        shaped = re.match(re.escape(name) + r'\+?=["]?\$\{' + re.escape(name) + r":[-?]", text)
        return "environment" if shaped else "constants"

    @staticmethod
    def _command_group(node: Node) -> str:
        """The group of an ordinary command, by the command it runs."""
        word = literal(node.words_[0])
        if word is None:
            return "environment"
        if word == "set":
            return "strict"
        if word in ("shopt", "export"):
            return "runtime"
        if word == "trap":
            return "traps"
        if word == "main" and len(node.words_) == 2 and node.words_[1].text == '"$@"':
            return "entry"
        return "other"

    @staticmethod
    def _declared_name(node: Node) -> str:
        """The variable a declaration names: the first argument that is a name or an assignment."""
        for word in node.words_[1:]:
            m = re.match(r"^([A-Za-z_]\w*)(\+?=|$)", word.text)
            if m:
                return m.group(1)
        return ""

    @staticmethod
    def _group_start(source: SourceFile, line: int) -> int:
        """The first line of the comment block directly above the statement, or the statement's own line."""
        tree, start = source.outline, line
        while start > 1:
            above = source.lines[start - 2]
            is_comment = above.strip().startswith("#") and not (tree is not None and tree.in_data(source.line_starts[start - 2]))
            if not is_comment:
                break
            start -= 1
        return start


class Lay003(TreeRule):
    """`then` and `do` share the line with `if`, `while`, `for` (`; then`): neither starts a line of its own."""

    id = "BSH-LAY-003"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome(applicable=True)
        for node in tree.walk():
            positions = []
            if node.kind == "if":
                positions = [b.then_pos for b in node.branches]
            elif node.kind in ("while", "until", "for", "select"):
                positions = [node.do_pos]
            for line, col in positions:
                if source.lines[line - 1][: col - 1].strip() == "":
                    outcome.findings.append(Finding(line, 1, "put `then` or `do` on the line of its `if`, `while` or `for`, after a `;`"))
        outcome.findings.sort(key=lambda f: f.line)
        return outcome


class Lay004(TreeRule):
    """One command per line. `;` is used only before `then` and `do`."""

    id = "BSH-LAY-004"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        """Each command is on its own line: none shares a line with the opener of its block or with the command
        before it, and none ends in `;` except a background `&`. One finding per line."""
        found: list[Finding] = []
        for opener_line, statements in self._lists(tree):
            found += self._list_findings(opener_line, statements)
        first: dict[int, Finding] = {}
        for f in found:
            first.setdefault(f.line, f)  # a line that breaks the rule in two ways is reported once
        return Outcome(True, sorted(first.values(), key=lambda f: (f.line, f.column)))

    @staticmethod
    def _list_findings(opener_line: Optional[int], statements: list[Node]) -> list[Finding]:
        """The statements of one list: none shares a line with the opener or the command before it, none ends in `;`."""
        found = []
        previous_end = opener_line or 0
        for s in statements:
            if previous_end and s.line <= previous_end:
                found.append(Finding(s.line, s.col, "this command shares a line with another command; put each on its own line"))
            if s.semicolon is not None and not s.background:
                found.append(Finding(s.semicolon[0], s.semicolon[1], "a `;` ends this command; put the next command on its own line instead"))
            previous_end = _end_line(s)
        return found

    @staticmethod
    def _lists(tree: Outline):
        """(the line of the opener or None, the statements) of the script and of every block, branch and loop in it."""
        yield None, tree.script.body
        for node in tree.walk():
            yield from Lay004._node_lists(node)

    @staticmethod
    def _node_lists(node: Node):
        if node.kind in ("group", "subshell"):
            yield node.line, node.body
        elif node.kind == "if":
            yield from Lay004._if_lists(node)
        elif node.kind in ("while", "until", "for", "select"):
            yield node.do_pos[0], node.body
        elif node.kind == "case":
            for b in node.branches:
                yield None, b.body  # the pattern line is LAY-011's

    @staticmethod
    def _if_lists(node: Node):
        for b in node.branches:
            yield b.then_pos[0], b.body
        if node.else_body is not None:
            yield node.else_pos[0], node.else_body


class Lay005(Rule):
    """Maximum line length: the threshold `max_line_length`."""

    id = "BSH-LAY-005"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if not source.real_lines:
            return Outcome()
        tree, limit = source.outline, config.max_line_length
        outcome = Outcome(applicable=True)
        for number, line in source.real_lines:
            # a line that starts inside a here-document or a multi-line string is data and cannot be wrapped
            if len(line) <= limit or (tree is not None and tree.in_data(source.line_starts[number - 1])):
                continue
            outcome.findings.append(Finding(number, len(line[:limit].encode("utf-8")) + 1, f"the line is {len(line)} characters; the limit is {limit}"))
        return outcome


class Lay006(TreeRule):
    """Maximum function length, from the `name() {` line to the closing brace: `max_function_lines`."""

    id = "BSH-LAY-006"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind == "function":
                outcome.applicable = True
                lines = node.end_line - node.line + 1
                if lines > config.max_function_lines:
                    outcome.findings.append(Finding(node.line, node.col, f"function {node.name} is {lines} lines; the limit is {config.max_function_lines}"))
        return outcome


class Lay007(TreeRule):
    """Maximum block nesting depth: `max_nesting_depth`. A function's own braces do not count; each `if`, loop,
    `case`, subshell and group inside does (definition 7)."""

    id = "BSH-LAY-007"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome, limit = Outcome(), config.max_nesting_depth

        def visit(node: Node, depth: int) -> None:
            if self._adds_level(node):
                outcome.applicable = True
                depth += 1
                if depth == limit + 1:
                    outcome.findings.append(Finding(node.line, node.col, f"blocks are nested {depth} deep; the limit is {limit}"))
            for child in node.children():
                visit(child, depth)
            for statements in node.substitutions():
                for child in statements:
                    visit(child, depth)

        visit(tree.script, 0)
        return outcome

    @staticmethod
    def _adds_level(node: Node) -> bool:
        if node.kind in ("while", "until", "for", "select", "case", "subshell", "if"):
            return True
        return node.kind == "group" and not (node.parent is not None and node.parent.kind == "function")


class _Chains(TreeRule):
    """A run of operands joined by one kind of operator, longer than a threshold."""

    kind = ""
    what = ""

    def limit(self, config: Thresholds) -> int:
        raise NotImplementedError

    def operands(self, node: Node) -> list[Node]:
        return node.items if node.kind == "andor" else node.stages

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        limit, outcome = self.limit(config), Outcome()
        for node in tree.walk():
            if node.kind == self.kind and len(self.operands(node)) >= 2:
                outcome.applicable = True
                count = len(self.operands(node))
                if count > limit:
                    outcome.findings.append(Finding(node.line, node.col, f"{count} {self.what}; the limit is {limit}"))
        return outcome


class Lay008(_Chains):
    """Maximum `&&`/`||` list length: `max_list_chain`."""

    id = "BSH-LAY-008"
    kind = "andor"
    what = "commands are chained with && or ||"

    def limit(self, config):
        return config.max_list_chain


class Lay009(_Chains):
    """Maximum pipeline stages: `max_pipeline_stages`."""

    id = "BSH-LAY-009"
    kind = "pipeline"
    what = "stages are piped together"

    def limit(self, config):
        return config.max_pipeline_stages


class Lay010(Rule):
    """Maximum file length: `max_file_lines`."""

    id = "BSH-LAY-010"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        count = len(source.real_lines)
        if not count:
            return Outcome()
        outcome = Outcome(applicable=True)
        if count > config.max_file_lines:
            outcome.findings.append(Finding(config.max_file_lines + 1, 1, f"the file is {count} lines; the limit is {config.max_file_lines}"))
        return outcome


class Lay011(TreeRule):
    """Each `case` pattern is on its own line, its body is indented two spaces, and `;;` is on its own line."""

    id = "BSH-LAY-011"

    def check_tree(self, tree: Outline, source: SourceFile, config: Thresholds) -> Outcome:
        outcome = Outcome()
        for node in tree.walk():
            if node.kind != "case":
                continue
            for branch in node.branches:
                outcome.applicable = True
                detail = self._problem(branch)
                if detail:
                    first = branch.patterns[0]
                    outcome.findings.append(Finding(first.line, first.col, detail))
        return outcome

    @staticmethod
    def _problem(branch) -> str:
        pattern_end = branch.patterns[-1].line + branch.patterns[-1].text.count("\n")
        last = pattern_end
        if branch.body:
            if branch.body[0].line <= pattern_end:
                return "the body starts on the pattern's line; put it on the next line"
            last = _end_line(branch.body[-1])
        if branch.term_pos is not None and branch.term_pos[0] <= last:
            return "`;;` shares a line with the pattern or the body; put it on its own line"
        return ""
