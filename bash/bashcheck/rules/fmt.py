"""FMT: how the code is laid out (FMT-001 to FMT-008).

FMT-001, 002, 004 and 005 depend on where each line should be, which comes from the shared
IndentPlan (bashcheck/layout.py). FMT-003 and 006 to 008 look at the script directly.

"""
from __future__ import annotations

import re
from typing import Optional

from ..config import Thresholds
from ..cstylefor import first_difference, header_faults
from ..outline import Node, Part, Word
from ..sources import SourceFile
from .base import Finding, Outcome, Rule
from ..layout import end_line


class _NeedsTree(Rule):
    """A rule that works on the outline: not applicable to a file that does not parse."""

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        if source.outline is None:
            return Outcome()
        return Outcome(applicable=True, findings=sorted(self.judge(source, config), key=lambda f: (f.line, f.column)))

    def judge(self, source: SourceFile, config: Thresholds) -> list[Finding]:
        raise NotImplementedError


class Fmt001(_NeedsTree):
    """The top level starts at column 1. Every body is two spaces deeper than the line holding its
    opener: if, elif, else, loops, case patterns and branches, functions, { } groups, ( ) subshells,
    and the elements of a multi-line array."""

    id = "BSH-FMT-001"

    def judge(self, source, config):
        return [Finding(line, 1, detail) for line, detail in source.indent_plan.misplaced("FMT-001")]


class Fmt002(_NeedsTree):
    """Closers line up with their opener: fi, done, esac, } and ). elif and else line up with their
    if. ;; lines up with the body of its branch."""

    id = "BSH-FMT-002"

    def judge(self, source, config):
        return [Finding(line, 1, detail) for line, detail in source.indent_plan.misplaced("FMT-002")]


class Fmt003(_NeedsTree):
    """A function is `name() {` on one line. A { } group, and a ( ) subshell that spans lines, have nothing after the
    opener on its line. A function body, or a group holding one statement that is all on one line,
    may sit on the line of its brace."""

    id = "BSH-FMT-003"

    def judge(self, source, config):
        """Where braces and parentheses open: a function's `{` is on the line of its name, a `{ }` group starts on
        the line after `{` (unless it is one statement on one line), and a multi-line `( )` starts on the line
        after `(`."""
        found: list[Finding] = []

        def starts_on_opener_line(block: Node) -> bool:
            return any(s.line == block.line for s in block.body)

        for n in source.outline.walk():
            if n.kind == "function" and n.body_node.kind == "group":
                if n.body_node.line != n.line:
                    found.append(Finding(n.body_node.line, 1, "the `{` of a function goes on the line of its name"))
            elif n.kind == "group" and not (n.parent is not None and n.parent.kind == "function"):
                one_statement_on_one_line = len(n.body) == 1 and n.close is not None and n.close[0] == n.line
                if starts_on_opener_line(n) and not one_statement_on_one_line:
                    found.append(Finding(n.line, 1, "a `{ }` group starts on the line after `{` and `}` is alone on its line"))
            elif n.kind == "subshell" and n.close is not None and n.close[0] > n.line:
                if starts_on_opener_line(n):
                    found.append(Finding(n.line, 1, "a multi-line `( )` starts on the line after `(`"))
        return found


class Fmt004(_NeedsTree):
    """A line that continues a command (after a backslash, or after | && ||) is indented two spaces
    from the line that anchors it. The operator ends the line; it does not start the next. A run of
    operator-first lines is reported once, at its first line."""

    id = "BSH-FMT-004"

    def judge(self, source, config):
        plan = source.indent_plan
        found = [Finding(line, 1, detail + " from the line it continues") for line, detail in plan.misplaced("FMT-004")]
        run = 0
        for line, column in sorted(plan.operator_events, key=lambda event: event[0]):
            if run and line == run + 1:
                run = line
                continue  # part of a run already reported at its first line
            run = line
            found.append(Finding(line, column, "end the line with the operator (`|`, `&&`, `||`) instead of starting the next line with it"))
        return found


# Where the formatter lets a comment sit before a closing line, as offsets from that line's indent.
COMMENT_BEFORE = (
    (re.compile(r"(elif|else|fi)\b"), (0, 2)),
    (re.compile(r"(done|\}|\))(\s|;|$)"), (2,)),
    (re.compile(r"esac\b"), (2, 4)),
)


class Fmt005(_NeedsTree):
    """A comment on its own line has the indent of the code line that follows it. Before a closing line
    the formatter allows more, and so does this rule: before elif, else or fi, the closer's indent or
    the body's; before done, } or ), the body's; before esac, the pattern's or the branch body's."""

    id = "BSH-FMT-005"

    def judge(self, source, config):
        """A comment on its own line is indented like the code under it, or one of the offsets allowed before a
        closer or branch keyword. A comment indented with tabs is LAY-001's."""
        plan, lines = source.indent_plan, source.lines
        found = []
        for c in source.outline.comments:
            if not c.own_line:
                continue
            got = plan.leading(c.line)
            if "\t" in got:
                continue  # LAY-001's
            following = next((i for i in range(c.line + 1, len(lines) + 1)
                              if lines[i - 1].strip() and not lines[i - 1].strip().startswith("#")), None)
            base = plan.expected(following) if following is not None else 0
            offsets = (0,)
            if following is not None:
                text = lines[following - 1].lstrip()
                offsets = next((o for pattern, o in COMMENT_BEFORE if pattern.match(text)), (0,))
            allowed = [base + o for o in offsets]
            if len(got) not in allowed or got.strip(" "):
                found.append(Finding(c.line, 1, f"a comment should be indented like the code under it ({' or '.join(map(str, allowed))} spaces), found {len(got)}"))
        return found


class Fmt006(Rule):
    """A wrapped command has one argument on each continuation line. An option and its value count as one."""

    id = "BSH-FMT-006"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """In a command wrapped over several lines, each continuation line holds one argument; an option and its
        value count as one."""
        if source.outline is None:
            return Outcome()
        outcome = Outcome()
        for n in source.outline.walk():
            if n.kind != "simple" or not n.words_:
                continue
            everything = n.assigns + n.words_
            first = min(w.line for w in everything)
            if first == max(end_line(w) for w in everything):
                continue  # on one line: not wrapped, nothing for this rule to check
            outcome.applicable = True
            by_line: dict[int, list[Word]] = {}
            for w in n.words_:
                if w.line != first:
                    by_line.setdefault(w.line, []).append(w)
            for line in sorted(by_line):
                if not self._one_argument(by_line[line]):
                    outcome.findings.append(Finding(line, 1, "a wrapped command has one argument on each continuation line (an option and its value count as one)"))
        outcome.findings.sort(key=lambda f: (f.line, f.column))
        return outcome

    @staticmethod
    def _one_argument(words: list[Word]) -> bool:
        if len(words) == 1:
            return True
        if len(words) == 2:
            def literal(w):
                return (w.text, True) if all(p.kind == "lit" for p in w.parts) else ("", False)
            option, ok = literal(words[0])
            value, _ = literal(words[1])
            return ok and option.startswith("-") and not value.startswith("-")
        return False


class Fmt007(_NeedsTree):
    """A one-line array is `name=(a b c)`: nothing after `(` or before `)`, one space between elements.
    One finding per line, at the first wrong space."""

    id = "BSH-FMT-007"

    def judge(self, source, config):
        found: dict[int, Finding] = {}
        for n in source.outline.walk():
            if n.kind != "simple":
                continue
            for w in n.assigns + n.words_:
                for p in w.parts:
                    skip = p.kind != "array" or p.end_line != p.line or p.line in found
                    if skip:
                        continue
                    offset = self._first_wrong_space(p)
                    if offset is not None:
                        column = p.col + len(p.text[:offset].encode("utf-8"))
                        found[p.line] = Finding(p.line, column, "write a one-line array as `name=(a b c)`: no space after `(` or before `)`, one space between elements")
        return list(found.values())

    @staticmethod
    def _first_wrong_space(p: Part) -> Optional[int]:
        """Offset in the array's text of the first wrong space, or None."""
        text, base = p.text, p.start
        edges = [(e.start - base, e.end - base) for e in p.inner]
        if not edges:
            return 1 if text[1:-1] else None
        if edges[0][0] != 1:
            return 1
        for (_, previous_end), (next_start, _) in zip(edges, edges[1:]):
            gap = text[previous_end:next_start]
            if gap != " ":
                return previous_end + 1 if gap.startswith(" ") and len(gap) > 1 else previous_end
        last_end = edges[-1][1]
        return last_end if last_end != len(text) - 1 else None


THEN_OR_DO = re.compile(r"[ \t]*(then|do)\b")


class Fmt008(_NeedsTree):
    """In `; then` and `; do`: no space before `;` and one after it. In a case pattern list: no space
    before `)` and one space either side of `|`. A `;` that separates commands is LAY-004's.
    One finding per line, at the first fault."""

    id = "BSH-FMT-008"

    def judge(self, source, config):
        """Spacing of `;` before `then` or `do` (none before, one after), and of case pattern lists, which are
        written `a | b)`. One finding per line, the earliest."""
        lines = source.lines
        found: dict[int, Finding] = {}

        def add(line: int, column: int, detail: str) -> None:
            if line not in found or column < found[line].column:
                found[line] = Finding(line, column, detail)

        def byte_column(line: int, index: int) -> int:
            return len(lines[line - 1][:index].encode("utf-8")) + 1

        for line, col in source.outline.semicolons:
            text = lines[line - 1]
            after = text[col:]
            if not THEN_OR_DO.match(after):
                continue
            before = text[: col - 1]
            if before.strip() and before[-1] in " \t":
                add(line, byte_column(line, len(before.rstrip(" \t"))), "no space before `;`")
            if not after.startswith(" "):
                add(line, col + 1, "one space after `;` before `then` or `do`")
        for n in source.outline.walk():
            if n.kind != "case":
                continue
            for b in n.branches:
                misplaced = b.paren_pos is None or b.paren_pos[0] != b.line
                if misplaced:
                    continue
                raw = lines[b.line - 1].encode("utf-8")
                start = len(raw[: b.col - 1].decode("utf-8"))
                end = len(raw[: b.paren_pos[1]].decode("utf-8"))
                actual = lines[b.line - 1][start:end]
                canonical = " | ".join(p.text for p in b.patterns) + ")"
                if actual != canonical:
                    k = first_difference(actual, canonical)
                    add(b.line, byte_column(b.line, start + k), "a case pattern list is `a | b)`: no space before `)`, one space either side of `|`")
        for rule, offset, detail in header_faults(source):
            if rule == "FMT-008":
                line, column = source.position(offset)
                add(line, column, detail)
        return list(found.values())
