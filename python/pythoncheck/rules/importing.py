# python-kind: library
"""The import rules (IMP).

They judge wildcard and relative imports, where imports stand, their
groups and order, banned modules and the block for type checking.
"""

__all__ = [
    "AbsoluteImports",
    "BannedModules",
    "ImportGroups",
    "ImportsAtTop",
    "NoWildcards",
    "OneModuleEach",
    "RULES",
    "TypeCheckingBlock",
    "TypeCheckingNames",
]

import ast

from pythoncheck import imports, nodes, scopes
from pythoncheck.rules import base
from pythoncheck.sources import Source


class NoWildcards(base.NodeRule):
    """IMP-001: no `from x import *`."""

    rule_id = "PYT-IMP-001"
    node_types = (ast.ImportFrom,)

    def check_node(
        self, node: ast.ImportFrom, parents: tuple, source: Source
    ) -> base.Outcome:
        """Report an import of every name."""
        if all(alias.name != "*" for alias in node.names):
            return base.Outcome(True)
        return base.Outcome(True, (base.at_node(
            source, node, "an import of every name with `*`"),))


class AbsoluteImports(base.NodeRule):
    """IMP-002: absolute imports only."""

    rule_id = "PYT-IMP-002"
    node_types = (ast.ImportFrom,)

    def check_node(
        self, node: ast.ImportFrom, parents: tuple, source: Source
    ) -> base.Outcome:
        """Report a relative import."""
        if not node.level:
            return base.Outcome(True)
        return base.Outcome(True, (base.at_node(
            source, node, "a relative import"),))


def leading_count(tree: ast.Module) -> int:
    """Count the statements at the top that may come before an import.

    They are the docstring, imports, assignments to dunder names and an
    `if TYPE_CHECKING:` block.
    """
    count = 0
    for index, statement in enumerate(tree.body):
        top = nodes.is_docstring(statement) and index == 0
        top = top or isinstance(statement, nodes.IMPORTS)
        top = top or nodes.dunder_assignment(statement)
        top = top or (isinstance(statement, ast.If)
                      and nodes.type_checking(statement.test))
        if not top:
            break
        count += 1
    return count


class ImportsAtTop(base.NodeRule):
    """IMP-003: all imports are at the top of the module."""

    rule_id = "PYT-IMP-003"
    node_types = (ast.Import, ast.ImportFrom)

    def check_node(
        self, node: ast.AST, parents: tuple, source: Source
    ) -> base.Outcome:
        """Report an import outside the top block of the module."""
        module = parents[0]
        if self.at_top(node, parents, module):
            return base.Outcome(True)
        return base.Outcome(True, (base.at_node(
            source, node, "an import that is not at the top of the module"),
        ))

    def at_top(self, node: ast.AST, parents: tuple, module: ast.Module):
        """Is an import in the block at the top, or in a type-checking
        block there?"""
        holder = parents[1] if len(parents) > 1 else node
        direct = len(parents) == 1 or (
            len(parents) == 2 and isinstance(holder, ast.If)
            and nodes.type_checking(holder.test))
        if not direct:
            return False
        statement = node if len(parents) == 1 else holder
        return module.body.index(statement) < leading_count(module)


def import_block(tree: ast.Module) -> list:
    """List the plain imports of the top block, without `__future__`."""
    found = []
    for statement in tree.body[:leading_count(tree)]:
        if isinstance(statement, ast.Import):
            found.append(statement)
        elif isinstance(statement, ast.ImportFrom):
            future = statement.module == "__future__" and not statement.level
            if not future:
                found.append(statement)
    return found


def path_of(statement: ast.AST) -> str:
    """Give the module path that an import statement names."""
    if isinstance(statement, ast.Import):
        return statement.names[0].name
    return "." * statement.level + (statement.module or "")


def blank_lines_between(source: Source, first: ast.AST, second: ast.AST):
    """Count the blank lines between two statements."""
    between = source.lines[first.end_lineno:second.lineno - 1]
    return sum(1 for line in between if not line.strip())


class ImportGroups(base.TreeRule):
    """IMP-004: two groups, the standard library and then the rest, each
    sorted and with one blank line between the groups."""

    rule_id = "PYT-IMP-004"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report imports out of group, out of order or badly spaced."""
        block = import_block(tree)
        found = []
        for first, second in zip(block, block[1:]):
            fault = self.fault(source, first, second)
            if fault:
                found.append(base.at_node(source, second, fault))
        return base.Outcome(True, tuple(found))

    def fault(self, source: Source, first: ast.AST, second: ast.AST) -> str:
        """Say what is wrong between two imports in a row."""
        one, two = path_of(first), path_of(second)
        groups = imports.group(one), imports.group(two)
        gap = blank_lines_between(source, first, second)
        if groups == ("other", "standard"):
            return "a standard-library import after another import"
        if groups[0] != groups[1]:
            wanted = 1
            return "" if gap == wanted else (
                "the two groups of imports need one blank line between them")
        if imports.sort_key(one) > imports.sort_key(two):
            return "imports are not sorted by module path"
        return "a blank line inside a group of imports" if gap else ""


class OneModuleEach(base.NodeRule):
    """IMP-005: one module for each `import` statement."""

    rule_id = "PYT-IMP-005"
    node_types = (ast.Import,)

    def check_node(
        self, node: ast.Import, parents: tuple, source: Source
    ) -> base.Outcome:
        """Report an `import` that names more than one module."""
        if len(node.names) < 2:
            return base.Outcome(True)
        return base.Outcome(True, (base.at_node(
            source, node, "an import of more than one module"),))


class BannedModules(base.NodeRule):
    """IMP-006: no import of a banned module."""

    rule_id = "PYT-IMP-006"
    node_types = (ast.Import, ast.ImportFrom)

    def check_node(
        self, node: ast.AST, parents: tuple, source: Source
    ) -> base.Outcome:
        """Report an import of a module that is banned."""
        if isinstance(node, ast.Import):
            banned = any(imports.is_banned(item.name) for item in node.names)
        else:
            banned = not node.level and imports.is_banned(node.module or "")
        if not banned:
            return base.Outcome(True)
        return base.Outcome(True, (base.at_node(
            source, node, "an import of a banned module"),))


def type_checking_blocks(tree: ast.Module) -> list:
    """List the `if TYPE_CHECKING:` blocks of a module."""
    return [
        node for node in ast.walk(tree)
        if isinstance(node, ast.If) and nodes.type_checking(node.test)
    ]


class TypeCheckingBlock(base.TreeRule):
    """IMP-007: an `if TYPE_CHECKING:` block holds imports only."""

    rule_id = "PYT-IMP-007"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each statement of such a block that is no import."""
        found = [
            base.at_node(source, statement, "a statement in a type-checking "
                         "block that is not an import")
            for block in type_checking_blocks(tree)
            for statement in block.body + block.orelse
            if not isinstance(statement, nodes.IMPORTS)
        ]
        return base.Outcome(True, tuple(found))


def annotation_roots(node: ast.AST) -> list:
    """Give the annotations that a node carries."""
    if isinstance(node, ast.arg):
        return [node.annotation] if node.annotation else []
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return [node.returns] if node.returns else []
    if isinstance(node, ast.AnnAssign):
        return [node.annotation]
    return []


def annotation_names(tree: ast.Module) -> set:
    """Collect the identity of every name that sits in an annotation."""
    roots = [
        root for node in ast.walk(tree) for root in annotation_roots(node)
    ]
    return {
        id(part) for root in roots for part in ast.walk(root)
        if isinstance(part, ast.Name)
    }


def imported_names(block: ast.If) -> set:
    """Collect the names that the imports of a block bind."""
    found = set()
    for statement in block.body + block.orelse:
        if isinstance(statement, nodes.IMPORTS):
            for alias in statement.names:
                found.add(alias.asname or alias.name.split(".")[0])
    return found


class TypeCheckingNames(base.TreeRule):
    """IMP-008: a name imported for type checking is used only in
    annotations."""

    rule_id = "PYT-IMP-008"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each use, outside an annotation, of such a name."""
        facts = scopes.analyse(tree)
        names = set()
        for block in type_checking_blocks(tree):
            names |= imported_names(block)
        inside = annotation_names(tree)
        found = [
            base.at_node(source, read.node, "a name imported for type "
                         "checking is used outside an annotation")
            for read in facts.reads
            if read.name in names and read.strict
            and read.home is facts.scopes[0]
            and id(read.node) not in inside
        ]
        return base.Outcome(True, tuple(found))


RULES = (
    NoWildcards,
    AbsoluteImports,
    ImportsAtTop,
    ImportGroups,
    OneModuleEach,
    BannedModules,
    TypeCheckingBlock,
    TypeCheckingNames,
)
