# python-kind: library
"""The structure rules (STRUCT) about module level.

They judge the entry point of a script, the exports of a library and the
statements that may stand outside a function.
"""

__all__ = [
    "DeclaresItsExports",
    "LibraryTopLevel",
    "RULES",
    "ScriptEntryPoint",
    "ScriptTopLevel",
]

import ast
import itertools

from pythoncheck import entrypoint, nodes
from pythoncheck.rules import base
from pythoncheck.sources import Source


class ScriptEntryPoint(base.TreeRule):
    """STRUCT-003: a script has one `main()` and ends with the guard."""

    rule_id = "PYT-STRUCT-003"
    profiles = ("S",)

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a missing or repeated `main`.

        Report a wrong or misplaced guard.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A missing or repeated `main`, and a wrong or misplaced
            guard.
        """
        found = self.main_findings(tree) + self.guard_findings(tree)
        return base.Outcome(True, tuple(found))

    def main_findings(self, tree: ast.Module) -> list[base.Finding]:
        """Report a script with no `main`, or with a second one.

        Args:
            tree: The syntax tree of a file.

        Returns:
            A script with no `main`, or with a second one.
        """
        mains = [
            item for item in tree.body
            if isinstance(item, ast.FunctionDef) and item.name == "main"
        ]
        if not mains:
            return [base.Finding(1, 1, "the script has no `main` function")]
        return [
            base.Finding(main.lineno, main.col_offset + 1,
                         "`main` is defined more than once")
            for main in mains[1:]
        ]

    def guard_findings(self, tree: ast.Module) -> list[base.Finding]:
        """Report a file that does not end with the exact guard.

        Args:
            tree: The syntax tree of a file.

        Returns:
            A file that does not end with the exact guard.
        """
        last = tree.body[-1] if tree.body else None
        if last is not None and entrypoint.mentions_main(last):
            return self.call_findings(last)
        later = [item for item in tree.body if entrypoint.mentions_main(item)]
        if later:
            where = later[0]
            return [base.Finding(where.lineno, where.col_offset + 1,
                                 "the guard is not the last statement")]
        return [base.Finding(1, 1, "the file has no `__main__` guard")]

    def call_findings(self, guard: ast.If) -> list[base.Finding]:
        """Report a guard that is not exactly the one the rule asks for.

        Args:
            guard: The guard.

        Returns:
            A guard that is not exactly the one the rule asks for.
        """
        exact = (
            entrypoint.is_exact_guard(guard)
            and len(guard.body) == 1
            and entrypoint.is_exit_statement(guard.body[0])
        )
        if exact:
            return []
        return [base.Finding(
            guard.lineno, guard.col_offset + 1,
            "the guard is not `if __name__ == \"__main__\":` with only "
            "`sys.exit(main())` or `raise SystemExit(main())` in it",
        )]


def _top_level_detail(
    statement: ast.AST, *, first: bool, guard_allowed: bool
) -> str:
    # Say what is wrong with a statement at module level, if anything.
    if entrypoint.mentions_main(statement):
        if guard_allowed:
            return ""
        return "a library or test has no `__main__` guard"
    if nodes.allowed_at_top(statement, first=first):
        return ""
    return (
        "a statement at module level that is not an import, a "
        "constant, a definition or `__all__`"
    )


def top_level_findings(
    tree: ast.Module, *, guard_allowed: bool
) -> list[base.Finding]:
    """Report each module-level statement that runs code.

    Args:
        tree: The module.
        guard_allowed: Whether the `__main__` guard may stand there.

    Returns:
        One finding for each statement that is not allowed, at its
        start.
    """
    found = []
    for index, statement in enumerate(tree.body):
        detail = _top_level_detail(
            statement, first=index == 0, guard_allowed=guard_allowed
        )
        if detail:
            found.append(base.Finding(
                statement.lineno, statement.col_offset + 1, detail
            ))
    return found


class LibraryTopLevel(base.TreeRule):
    """STRUCT-004: a library or test runs nothing."""

    rule_id = "PYT-STRUCT-004"
    profiles = ("L", "T")

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report the guard and each statement that runs code.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            The guard and each statement that runs code.
        """
        found = top_level_findings(tree, guard_allowed=False)
        return base.Outcome(True, tuple(found))


class ScriptTopLevel(base.TreeRule):
    """STRUCT-008: a script runs nothing when it is imported."""

    rule_id = "PYT-STRUCT-008"
    profiles = ("S",)

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each statement that runs code, other than the guard.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each statement that runs code, other than the guard.
        """
        found = top_level_findings(tree, guard_allowed=True)
        return base.Outcome(True, tuple(found))


class DeclaresItsExports(base.TreeRule):
    """STRUCT-006: a library declares `__all__` as a literal list."""

    rule_id = "PYT-STRUCT-006"
    profiles = ("L",)

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a missing `__all__` or a value that is not a literal.

        Report a name that the file does not define.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A missing `__all__`, a value that is not a literal, and a
            name that the file does not define.
        """
        statements = nodes.all_statements(tree)
        if not statements:
            found = [base.Finding(1, 1, "the library has no `__all__`")]
            return base.Outcome(True, tuple(found))
        defined = nodes.defined_names(tree)
        found = []
        for statement in statements:
            found += self.statement_findings(statement, defined)
        return base.Outcome(True, tuple(found))

    def statement_findings(
        self, statement: ast.AST, defined: set[object]
    ) -> list[base.Finding]:
        """Judge the value of one assignment to `__all__`.

        Args:
            statement: The statement.
            defined: The defined.

        Returns:
            The value of one assignment to `__all__`.
        """
        value = statement.value
        if not isinstance(value, (ast.List, ast.Tuple)):
            return [base.Finding(
                statement.lineno, statement.col_offset + 1,
                "`__all__` is not a literal list or tuple of strings",
            )]
        return list(itertools.chain.from_iterable(
            self.item_findings(item, defined) for item in value.elts
        ))

    def item_findings(
        self, item: ast.AST, defined: set[object]
    ) -> list[base.Finding]:
        """Judge one entry of `__all__`.

        Args:
            item: The item.
            defined: The defined.

        Returns:
            One entry of `__all__`.
        """
        where = (item.lineno, item.col_offset + 1)
        if not nodes.is_text_constant(item):
            return [base.Finding(*where, "`__all__` holds something that is "
                                         "not a string")]
        if item.value not in defined:
            return [base.Finding(*where, "`__all__` lists a name that the "
                                         "file does not define")]
        return []


RULES = (
    ScriptEntryPoint,
    LibraryTopLevel,
    DeclaresItsExports,
    ScriptTopLevel,
)
