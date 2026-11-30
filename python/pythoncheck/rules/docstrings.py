# python-kind: library
"""The docstring rules (DOC).

They judge whether a name has a docstring, its quotes and layout, and
the sections of the Google form: Args, Returns, Yields, Raises and
Attributes.
"""

__all__ = [
    "ArgsMatchParameters",
    "AttributesListed",
    "DocstringLayout",
    "DocstringSections",
    "DocstringSummary",
    "GeneratorYields",
    "PublicNamesDocumented",
    "RULES",
    "ReturnsDocumented",
]

import ast
from typing import override

from pythoncheck import literals, nodes, publicity
from pythoncheck.rules import base
from pythoncheck.sources import Source

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
OWNERS = (ast.Module, ast.ClassDef) + FUNCTIONS
ORDER = ("Args:", "Returns:", "Yields:", "Raises:")
WRONG_TITLES = frozenset(
    {"Arguments:", "Parameters:", "Params:", "Return:", "Yield:", "Raise:",
     "Raise:", "Exceptions:"}
)
SELF_NAMES = ("self", "cls")
HOOKS = frozenset({"setUp", "tearDown", "setUpClass", "tearDownClass"})


# List each module, class and function with its docstring statement.
def _owned(tree: ast.Module) -> list[tuple[ast.AST, ast.Expr]]:
    return [
        (node, node.body[0])
        for node in ast.walk(tree)
        if isinstance(node, OWNERS)
        and node.body
        and nodes.is_docstring(node.body[0])
    ]


# Is a class a test class, by its name or by `TestCase`?
def _is_test_class(node: ast.ClassDef) -> bool:
    bases = [nodes.call_name(parent) for parent in node.bases]
    return node.name.startswith("Test") or any(
        name.endswith("TestCase") for name in bases
    )


# Collect the identity of the names that a test need not document.
def _exempt_in_tests(tree: ast.Module) -> set[int]:
    found: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and _is_test_class(node):
            found.add(id(node))
            found.update(id(item) for item in node.body)
        elif isinstance(node, FUNCTIONS) and (
            node.name.startswith("test") or node.name in HOOKS
        ):
            found.add(id(node))
    return found


class PublicNamesDocumented(base.TreeRule):
    """DOC-001: every public name has a docstring."""

    rule_id = "PYT-DOC-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        skipped = _exempt_in_tests(tree) if source.profile == "test" else set()
        found = []
        for item in publicity.definitions(tree):
            node = item.node
            if not item.public or item.name.startswith("_"):
                continue
            if id(node) in skipped or self._overrides(node):
                continue
            if ast.get_docstring(node) is None:
                found.append(base.at_node(
                    source, node, "a public name with no docstring"))
        return base.Outcome(True, tuple(found))

    # Is a function marked with `override`?
    def _overrides(self, node: ast.AST) -> bool:
        names = {
            nodes.call_name(decorator) for decorator in
            getattr(node, "decorator_list", [])
        }
        return "override" in names


# Give the text of the source from where a docstring starts.
def _quote_start(source: Source, statement: ast.Expr) -> str:
    constant = statement.value
    line = source.lines[constant.lineno - 1].encode("utf-8")
    return line[constant.col_offset:].decode("utf-8", "ignore")


# Make a finding at the start of a docstring.
def _at_docstring(
    source: Source, statement: ast.Expr, detail: str
) -> base.Finding:
    return base.at_node(source, statement.value, detail)


class DocstringSummary(base.TreeRule):
    """DOC-002: the quotes and the summary of a docstring."""

    rule_id = "PYT-DOC-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for _, statement in _owned(tree):
            found += self._faults(source, statement)
        return base.Outcome(True, tuple(found))

    # Find what is wrong with one docstring.
    def _faults(
        self, source: Source, statement: ast.Expr
    ) -> list[base.Finding]:
        value = statement.value.value
        start = _quote_start(source, statement).lstrip("rRuU")
        details = []
        if not start.startswith('"""'):
            details.append("a docstring that does not use triple double "
                           "quotes")
        if not literals.is_summary(value.split("\n")[0]):
            details.append("a summary that is not one sentence with a "
                           "full stop")
        elif "\n" in value.rstrip(" ") and "\n" not in value.strip():
            details.append("a one-line docstring that does not close on "
                           "its line")
        return [_at_docstring(source, statement, text) for text in details]


class DocstringLayout(base.TreeRule):
    """DOC-003: the layout of a long docstring.

    It has a blank line after the summary and closes on its own line.
    """

    rule_id = "PYT-DOC-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for _, statement in _owned(tree):
            value = statement.value.value
            if "\n" not in value.strip():
                continue
            lines = value.split("\n")
            if lines[1].strip():
                found.append(_at_docstring(
                    source, statement, "no blank line after the summary"))
            if lines[-1].strip():
                found.append(_at_docstring(
                    source, statement, "the closing quotes are not on "
                    "their own line"))
        return base.Outcome(True, tuple(found))


# Give the name that starts an entry such as `name (int): text`.
def _entry_name(text: str) -> str:
    return text.split(":")[0].split("(")[0].strip()


# Find the sections of a docstring.
def _entries_after(lines: list[str], index: int, indent: int) -> list[str]:
    # List the names of the entries that follow a section title.
    entries: list[str] = []
    step = None
    for following in lines[index + 1:]:
        deeper = len(following) - len(following.lstrip())
        if not following.strip() or deeper <= indent:
            break
        step = deeper if step is None else step
        if deeper == step:
            entries.append(_entry_name(following.strip()))
    return entries


def _parse_sections(value: str) -> list[tuple[str, int, int, list[str]]]:
    """Find the sections of a docstring.

    Args:
        value: The text of the docstring.

    Returns:
        For each section its title, the index of its line, the indent of
        its title and the names of its entries.
    """
    lines = value.split("\n")
    titles = set(ORDER) | WRONG_TITLES | {"Attributes:"}
    found = []
    for index, line in enumerate(lines):
        if line.strip() not in titles:
            continue
        indent = len(line) - len(line.lstrip())
        found.append((line.strip(), index, indent,
                      _entries_after(lines, index, indent)))
    return found


def _section_finding(
    source: Source, statement: ast.Expr, index: int, indent: int, detail: str
) -> base.Finding:
    constant = statement.value
    column = constant.col_offset + 4 if index == 0 else indent + 1
    return base.Finding(constant.lineno + index, column, detail)


def _section_detail(title: str, entries: list[str], highest: int) -> str:
    # Say what is wrong with a section, or give an empty string.
    if title in WRONG_TITLES:
        return "a section title that is not in Google form"
    if title not in ORDER:
        return ""
    if not entries:
        return "a section with no indented entries"
    return "a section out of order" if ORDER.index(title) < highest else ""


class DocstringSections(base.TreeRule):
    """DOC-004: sections are in Google form and in order."""

    rule_id = "PYT-DOC-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for _, statement in _owned(tree):
            highest = -1
            for title, index, indent, entries in _parse_sections(
                statement.value.value
            ):
                detail = _section_detail(title, entries, highest)
                if title in ORDER:
                    highest = max(highest, ORDER.index(title))
                if detail:
                    found.append(_section_finding(
                        source, statement, index, indent, detail))
        return base.Outcome(True, tuple(found))


def _own_nodes(function: ast.AST) -> list[ast.AST]:
    found = []
    pending = list(ast.iter_child_nodes(function))
    while pending:
        node = pending.pop()
        found.append(node)
        if not isinstance(node, (*FUNCTIONS, ast.ClassDef, ast.Lambda)):
            pending.extend(ast.iter_child_nodes(node))
    return found


# Does a function yield?
def _is_generator(function: ast.AST) -> bool:
    return any(
        isinstance(node, (ast.Yield, ast.YieldFrom))
        for node in _own_nodes(function)
    )


# Does a function return a value other than `None`?
def _gives_value(function: ast.AST) -> bool:
    return any(
        isinstance(node, ast.Return) and node.value is not None
        and not (isinstance(node.value, ast.Constant)
                 and node.value.value is None)
        for node in _own_nodes(function)
    )


# List the functions that have a docstring, with it.
def _documented_functions(
    tree: ast.Module,
) -> list[tuple[ast.AST, ast.Expr]]:
    return [(node, doc) for node, doc in _owned(tree)
            if isinstance(node, FUNCTIONS)]


class GeneratorYields(base.TreeRule):
    """DOC-005: the docstring of a generator has `Yields:`.

    It does not have `Returns:`.
    """

    rule_id = "PYT-DOC-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for function, statement in _documented_functions(tree):
            if not _is_generator(function):
                continue
            for title, index, indent, _ in _parse_sections(
                statement.value.value
            ):
                if title == "Returns:":
                    found.append(_section_finding(
                        source, statement, index, indent,
                        "a generator documents `Returns:`, not `Yields:`"))
        return base.Outcome(True, tuple(found))


# List the parameters that `Args:` names, as they are written.
def _expected_arguments(function: ast.AST) -> list[str]:
    arguments = function.args
    positional = arguments.posonlyargs + arguments.args
    names = [item.arg for item in positional]
    if names and names[0] in SELF_NAMES:
        names = names[1:]
    if arguments.vararg:
        names.append("*" + arguments.vararg.arg)
    names += [item.arg for item in arguments.kwonlyargs]
    if arguments.kwarg:
        names.append("**" + arguments.kwarg.arg)
    return names


class ArgsMatchParameters(base.TreeRule):
    """DOC-006: `Args:` names the parameters, in order."""

    rule_id = "PYT-DOC-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for function, statement in _documented_functions(tree):
            wanted = _expected_arguments(function)
            sections = [
                item for item in _parse_sections(statement.value.value)
                if item[0] == "Args:"
            ]
            if not sections:
                if wanted:
                    found.append(_at_docstring(
                        source, statement, "no `Args:` section"))
                continue
            title, index, indent, entries = sections[0]
            if entries != wanted:
                found.append(_section_finding(
                    source, statement, index, indent,
                    "`Args:` does not name the parameters, in order"))
        return base.Outcome(True, tuple(found))


class ReturnsDocumented(base.TreeRule):
    """DOC-007: a function that returns or yields a value says so."""

    rule_id = "PYT-DOC-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        for function, statement in _documented_functions(tree):
            titles = {
                item[0] for item in _parse_sections(statement.value.value)
            }
            if _is_generator(function):
                wanted = "Yields:"
            elif _gives_value(function):
                wanted = "Returns:"
            else:
                continue
            if wanted not in titles:
                found.append(_at_docstring(
                    source, statement, f"no `{wanted}` section"))
        return base.Outcome(True, tuple(found))


# List the public attributes that `__init__` sets on `self`.
def _self_stores(function: ast.AST) -> list[str]:
    # List the attributes that a function assigns on `self`.
    return [
        part.attr for part in ast.walk(function)
        if isinstance(part, ast.Attribute)
        and isinstance(part.ctx, ast.Store)
        and nodes.is_name(part.value, "self")
    ]


def _public_attributes(node: ast.ClassDef) -> list[str]:
    # List the public attributes that `__init__` sets on `self`.
    names: list[str] = []
    for item in node.body:
        if isinstance(item, FUNCTIONS) and item.name == "__init__":
            for name in _self_stores(item):
                if not name.startswith("_") and name not in names:
                    names.append(name)
    return names


def _listed(doc: ast.Expr | None) -> set[str]:
    # Collect the names that an `Attributes:` section lists.
    if doc is None:
        return set()
    return {
        entry
        for title, _, _, entries in _parse_sections(doc.value.value)
        if title == "Attributes:"
        for entry in entries
    }


class AttributesListed(base.TreeRule):
    """DOC-008: a class lists its public attributes."""

    rule_id = "PYT-DOC-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = []
        documented = {id(node): doc for node, doc in _owned(tree)}
        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef):
                continue
            attributes = _public_attributes(node)
            doc = documented.get(id(node))
            if attributes and not set(attributes) <= _listed(doc):
                where = doc.value if doc is not None else node
                found.append(base.at_node(
                    source, where, "a class that does not list its "
                    "attributes under `Attributes:`"))
        return base.Outcome(True, tuple(found))


RULES = (
    PublicNamesDocumented,
    DocstringSummary,
    DocstringLayout,
    DocstringSections,
    GeneratorYields,
    ArgsMatchParameters,
    ReturnsDocumented,
    AttributesListed,
)
