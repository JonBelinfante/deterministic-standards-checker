# python-kind: library
"""The structure rules (STRUCT): whether the file parses, how it opens and
what it does at module level."""

import ast

from pythoncheck.rules import base
from pythoncheck.sources import Source
from pythoncheck.syntax import errors

__all__ = [
    "DeclaresItsProfile",
    "LibraryTopLevel",
    "NoNewerSyntax",
    "Parses",
    "RULES",
    "ScriptEntryPoint",
    "ScriptTopLevel",
]

DEFINITIONS = (
    ast.FunctionDef,
    ast.AsyncFunctionDef,
    ast.ClassDef,
    ast.TypeAlias,
)
IMPORTS = (ast.Import, ast.ImportFrom)
TYPE_CHECKING = "TYPE_CHECKING"


class Parses(base.Rule):
    """STRUCT-001: the file parses as Python 3.12.

    It is not applicable to bytes that are not text, which LAY-001 judges,
    or to a file with a newer form, which STRUCT-002 judges.
    """

    id = "PYT-STRUCT-001"

    def check_source(self, source: Source) -> base.Outcome:
        """Report the one fault that stopped the file from being read."""
        parsed = source.parsed
        if not parsed.decoded.valid or parsed.newer:
            return base.Outcome()
        if parsed.error is None:
            return base.Outcome(True)
        error = parsed.error
        found = base.Finding(error.line, error.column + 1,
                             errors.describe(error))
        return base.Outcome(True, (found,))


class NoNewerSyntax(base.Rule):
    """STRUCT-002: no syntax newer than Python 3.12.

    The three forms are found from the tokens, so the answer is the same on
    every interpreter (Python decision 005).
    """

    id = "PYT-STRUCT-002"

    def check_source(self, source: Source) -> base.Outcome:
        """Report each type-parameter default, template string and
        `except A, B:` that the file uses."""
        parsed = source.parsed
        if not parsed.decoded.valid:
            return base.Outcome()
        found = tuple(
            base.Finding(
                form.line, form.column + 1, f"{form.form} is newer than 3.12"
            )
            for form in parsed.newer
        )
        return base.Outcome(True, found)


class DeclaresItsProfile(base.Rule):
    """STRUCT-009: the first line, or the second after a shebang, declares
    the profile."""

    id = "PYT-STRUCT-009"

    def check_source(self, source: Source) -> base.Outcome:
        """Report a file that has no valid `# python-kind:` line."""
        if source.profile is not None:
            return base.Outcome(True)
        found = base.Finding(
            1, 1,
            "no `# python-kind:` line of script, library or test on the "
            "first line, or on the second after a shebang",
        )
        return base.Outcome(True, (found,))


def is_name(node: ast.AST, name: str) -> bool:
    """Is a node the plain name `name`?"""
    return isinstance(node, ast.Name) and node.id == name


def is_text(node: ast.AST, text: str) -> bool:
    """Is a node the string constant `text`?"""
    return isinstance(node, ast.Constant) and node.value == text


def mentions_main(statement: ast.AST) -> bool:
    """Is a statement an `if` that compares `__name__` with `"__main__"`?

    The comparison may be in either order and with any operator, so that a
    guard written in an unusual way is still found.
    """
    if not isinstance(statement, ast.If):
        return False
    test = statement.test
    if not isinstance(test, ast.Compare):
        return False
    parts = [test.left, *test.comparators]
    return any(is_name(p, "__name__") for p in parts) and any(
        is_text(p, "__main__") for p in parts
    )


def is_exact_guard(statement: ast.AST) -> bool:
    """Is a statement exactly `if __name__ == "__main__":` with no `else`?"""
    if not mentions_main(statement) or statement.orelse:
        return False
    test = statement.test
    return (
        len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
        and is_name(test.left, "__name__")
        and is_text(test.comparators[0], "__main__")
    )


def is_main_call(node: ast.AST) -> bool:
    """Is a node the call `main()` with no arguments?"""
    return (
        isinstance(node, ast.Call)
        and is_name(node.func, "main")
        and not node.args
        and not node.keywords
    )


def is_exit_statement(statement: ast.AST) -> bool:
    """Is a statement `sys.exit(main())` or `raise SystemExit(main())`?"""
    if isinstance(statement, ast.Raise):
        return is_system_exit(statement)
    return isinstance(statement, ast.Expr) and is_sys_exit(statement.value)


def is_system_exit(statement: ast.Raise) -> bool:
    """Is a `raise` the statement `raise SystemExit(main())`?"""
    call = statement.exc
    if statement.cause is not None or not isinstance(call, ast.Call):
        return False
    return is_name(call.func, "SystemExit") and exits_with_main(call)


def is_sys_exit(call: ast.AST) -> bool:
    """Is a node the call `sys.exit(main())`?"""
    if not isinstance(call, ast.Call):
        return False
    func = call.func
    return (
        isinstance(func, ast.Attribute)
        and func.attr == "exit"
        and is_name(func.value, "sys")
        and exits_with_main(call)
    )


def exits_with_main(call: ast.Call) -> bool:
    """Does a call take one argument, and is it `main()`?"""
    return (
        len(call.args) == 1
        and not call.keywords
        and is_main_call(call.args[0])
    )


class ScriptEntryPoint(base.TreeRule):
    """STRUCT-003: a script has one `main()` and ends with the guard."""

    id = "PYT-STRUCT-003"
    profiles = ("S",)

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a missing or repeated `main`, and a wrong or misplaced
        guard."""
        found = self.main_findings(tree) + self.guard_findings(tree)
        return base.Outcome(True, tuple(found))

    def main_findings(self, tree: ast.Module) -> list[base.Finding]:
        """Report a script with no `main`, or with a second one."""
        mains = [
            s for s in tree.body
            if isinstance(s, ast.FunctionDef) and s.name == "main"
        ]
        if not mains:
            return [base.Finding(1, 1, "the script has no `main` function")]
        return [
            base.Finding(m.lineno, m.col_offset + 1,
                         "`main` is defined more than once")
            for m in mains[1:]
        ]

    def guard_findings(self, tree: ast.Module) -> list[base.Finding]:
        """Report a file that does not end with the exact guard."""
        last = tree.body[-1] if tree.body else None
        if last is not None and mentions_main(last):
            return self.call_findings(last)
        later = [s for s in tree.body if mentions_main(s)]
        if later:
            where = later[0]
            return [base.Finding(where.lineno, where.col_offset + 1,
                                 "the guard is not the last statement")]
        return [base.Finding(1, 1, "the file has no `__main__` guard")]

    def call_findings(self, guard: ast.If) -> list[base.Finding]:
        """Report a guard that is not exactly the one the rule asks for."""
        exact = (
            is_exact_guard(guard)
            and len(guard.body) == 1
            and is_exit_statement(guard.body[0])
        )
        if exact:
            return []
        return [base.Finding(
            guard.lineno, guard.col_offset + 1,
            "the guard is not `if __name__ == \"__main__\":` with only "
            "`sys.exit(main())` or `raise SystemExit(main())` in it",
        )]


def allowed_at_top(statement: ast.AST, first: bool) -> bool:
    """May a statement stand at module level, outside any function?

    Imports, definitions, assignments to names, the docstring and an
    `if TYPE_CHECKING:` block may.

    Args:
        statement: A statement of the module body.
        first: Whether it is the first statement, where a docstring goes.

    Returns:
        True when the statement runs no code of its own.
    """
    if isinstance(statement, IMPORTS + DEFINITIONS):
        return True
    if isinstance(statement, ast.Assign):
        return all(names_only(t) for t in statement.targets)
    if isinstance(statement, ast.AnnAssign):
        return names_only(statement.target)
    if isinstance(statement, ast.AugAssign):
        return is_name(statement.target, "__all__")
    if isinstance(statement, ast.If):
        return type_checking(statement.test)
    return first and is_docstring(statement)


def names_only(target: ast.AST) -> bool:
    """Is a target a name, or names in a tuple or list, with a star?"""
    if isinstance(target, ast.Name):
        return True
    if isinstance(target, ast.Starred):
        return names_only(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        return all(names_only(item) for item in target.elts)
    return False


def type_checking(test: ast.AST) -> bool:
    """Is a test `TYPE_CHECKING` or `typing.TYPE_CHECKING`?"""
    if isinstance(test, ast.Attribute):
        return test.attr == TYPE_CHECKING and is_name(test.value, "typing")
    return is_name(test, TYPE_CHECKING)


def is_docstring(statement: ast.AST) -> bool:
    """Is a statement an expression that is a string constant?"""
    if not isinstance(statement, ast.Expr):
        return False
    value = statement.value
    return isinstance(value, ast.Constant) and isinstance(value.value, str)


def top_level_findings(tree: ast.Module, guard_allowed: bool) -> list:
    """Report each module-level statement that runs code.

    Args:
        tree: The module.
        guard_allowed: Whether the `__main__` guard may stand there.

    Returns:
        One finding for each statement that is not allowed, at its start.
    """
    found = []
    for index, statement in enumerate(tree.body):
        if guard_allowed and mentions_main(statement):
            continue
        if mentions_main(statement):
            detail = "a library or test has no `__main__` guard"
        elif allowed_at_top(statement, index == 0):
            continue
        else:
            detail = (
                "a statement at module level that is not an import, a "
                "constant, a definition or `__all__`"
            )
        found.append(
            base.Finding(statement.lineno, statement.col_offset + 1, detail)
        )
    return found


class LibraryTopLevel(base.TreeRule):
    """STRUCT-004: a library or test runs nothing when it is imported."""

    id = "PYT-STRUCT-004"
    profiles = ("L", "T")

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report the guard and each statement that runs code."""
        found = top_level_findings(tree, guard_allowed=False)
        return base.Outcome(True, tuple(found))


class ScriptTopLevel(base.TreeRule):
    """STRUCT-008: a script runs nothing when it is imported, but its guard."""

    id = "PYT-STRUCT-008"
    profiles = ("S",)

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each statement that runs code, other than the guard."""
        found = top_level_findings(tree, guard_allowed=True)
        return base.Outcome(True, tuple(found))


RULES = (
    Parses,
    NoNewerSyntax,
    ScriptEntryPoint,
    LibraryTopLevel,
    ScriptTopLevel,
    DeclaresItsProfile,
)
