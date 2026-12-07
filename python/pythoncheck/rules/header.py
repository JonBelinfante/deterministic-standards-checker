# python-kind: library
"""The header rules (HDR).

They judge the shebang, the docstring and the comments that switch a
tool off.
"""

__all__ = [
    "DocstringFirst",
    "DocstringSections",
    "NoSuppressions",
    "RULES",
    "Shebang",
    "SummarySentence",
]

import ast

from pythoncheck import literals, nodes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

SHEBANG = "#!/usr/bin/env python3"
SECTIONS = ("Usage:", "Exit codes:")


def module_docstring(tree: ast.Module) -> ast.Expr | None:
    """Give the statement that is the module docstring, if there is one.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The statement that is the module docstring, if there is one.
    """
    first = tree.body[0] if tree.body else None
    return first if first is not None and nodes.is_docstring(first) else None


class Shebang(base.Rule):
    """HDR-001: a script starts with the shebang."""

    rule_id = "PYT-HDR-001"

    def check_source(self, source: Source) -> base.Outcome:
        """Judge the first line against the profile of the file.

        A script must have exactly `#!/usr/bin/env python3`. A library
        or a test must have no shebang. A file with no profile may have
        none, or that one.

        Args:
            source: The file being judged.

        Returns:
            The first line against the profile of the file.
        """
        if not source.parsed.decoded.valid:
            return base.Outcome()
        first = source.lines[0] if source.lines else ""
        detail = self.fault(source.profile, first)
        found = (base.Finding(1, 1, detail),) if detail else ()
        return base.Outcome(True, found)

    def fault(self, profile: str | None, first: str) -> str:
        """Say what is wrong with the first line.

        Args:
            profile: The profile.
            first: The first one.

        Returns:
            What is wrong, or an empty string when nothing is.
        """
        if profile == "script" and first != SHEBANG:
            return f"the first line of a script is not exactly `{SHEBANG}`"
        if profile in ("library", "test") and first.startswith("#!"):
            return "a library or test has a shebang line"
        if profile is None and first.startswith("#!") and first != SHEBANG:
            return f"the shebang is not exactly `{SHEBANG}`"
        return ""


class DocstringFirst(base.TreeRule):
    """HDR-002: the first statement is a module docstring."""

    rule_id = "PYT-HDR-002"
    profiles = ("S", "L")

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a module whose first statement is not a docstring.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A module whose first statement is not a docstring.
        """
        if module_docstring(tree) is not None:
            return base.Outcome(True)
        first = tree.body[0] if tree.body else None
        line, column = (1, 1) if first is None else (
            first.lineno, first.col_offset + 1)
        found = base.Finding(
            line, column, "the first statement is not a module docstring"
        )
        return base.Outcome(True, (found,))


class SummarySentence(base.TreeRule):
    """HDR-003: the first line."""

    rule_id = "PYT-HDR-003"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a summary line that is not one sentence.

        The sentence ends with a full stop.

        A file with no docstring is not applicable, because HDR-002
        judges that.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A summary line that is not one sentence with a full stop.
        """
        doc = module_docstring(tree)
        if doc is None:
            return base.Outcome()
        first = doc.value.value.split("\n", 1)[0]
        if literals.is_summary(first):
            return base.Outcome(True)
        found = base.Finding(
            doc.lineno, doc.col_offset + 1,
            "the first line of the docstring is not one sentence that ends "
            "in a full stop",
        )
        return base.Outcome(True, (found,))


class DocstringSections(base.TreeRule):
    """HDR-004: a script's docstring has `Usage:` then `Exit codes:`."""

    rule_id = "PYT-HDR-004"
    profiles = ("S",)

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a missing section, or sections in the wrong order.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A missing section, or sections in the wrong order.
        """
        doc = module_docstring(tree)
        if doc is None:
            return base.Outcome()
        lines = ast.get_docstring(tree, clean=True).split("\n")[1:]
        at = [lines.index(name) if name in lines else -1 for name in SECTIONS]
        found = [
            self.finding(doc, f"the docstring has no `{name}` section")
            for name, index in zip(SECTIONS, at, strict=False)
            if index < 0
        ]
        if min(at) >= 0 and at[0] > at[1]:
            found.append(self.finding(
                doc, "`Usage:` must come before `Exit codes:`"))
        return base.Outcome(True, tuple(found))

    def finding(self, doc: ast.Expr, detail: str) -> base.Finding:
        """Make a finding at the docstring.

        Args:
            doc: The doc.
            detail: What is wrong here.

        Returns:
            A finding at the docstring.
        """
        return base.Finding(doc.lineno, doc.col_offset + 1, detail)


class NoSuppressions(base.TokenRule):
    """HDR-005: no comment switches a tool off."""

    rule_id = "PYT-HDR-005"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each comment that holds a suppression marker.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each comment that holds a suppression marker.
        """
        return base.Outcome(True, tuple(
            base.at_token(token, "a comment that switches a tool off")
            for token in found
            if token.kind == "COMMENT" and suppresses(token.text)
        ))


def suppresses(comment: str) -> bool:
    """Say whether a comment holds a marker that switches a tool off.

    The comparison ignores letter case and white space.

    Args:
        comment: The comment.

    Returns:
        True when a comment holds a marker that switches a tool off.
    """
    squeezed = "".join(comment.lower().split())
    return any(marker in squeezed for marker in standard.SUPPRESSIONS)


RULES = (
    Shebang,
    DocstringFirst,
    SummarySentence,
    DocstringSections,
    NoSuppressions,
)
