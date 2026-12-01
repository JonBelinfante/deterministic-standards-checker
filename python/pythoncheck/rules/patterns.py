# python-kind: library
"""The regular expression rules (RE): the pattern of a `re` call."""

__all__ = [
    "CompiledPatterns",
    "LiteralPatterns",
    "LongPatterns",
    "NestedQuantifiers",
    "PatternsCompile",
    "RULES",
    "RawPatterns",
]

import ast
from typing import NamedTuple, override

from pythoncheck import imports, literals, nodes, regex, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

CALLS = frozenset(
    {"re.compile", "re.match", "re.search", "re.fullmatch", "re.findall",
     "re.finditer", "re.sub", "re.subn", "re.split"})
VERBOSE = frozenset({"re.VERBOSE", "re.X"})
ERRORS = frozenset({"re.error", "re.PatternError"})
TRIES = (ast.Try, ast.TryStar)
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


class _Use(NamedTuple):
    # One call of `re` with its pattern, and what is known about it.
    call: ast.Call
    pattern: ast.AST | None
    literal: ast.Constant | None
    verbose: bool


def _is_literal(node: ast.AST | None) -> bool:
    # Is a node a string or bytes literal?
    return isinstance(node, ast.Constant) and isinstance(
        node.value, (str, bytes))


def _constants(tree: ast.Module) -> dict[str, ast.Constant]:
    # Map each name that the module sets once to a literal pattern.
    found: dict[str, ast.Constant] = {}
    for statement in tree.body:
        if not isinstance(statement, (ast.Assign, ast.AnnAssign)):
            continue
        if _is_literal(statement.value):
            found.update({item.id: statement.value
                          for item in nodes.assignment_targets(statement)
                          if isinstance(item, ast.Name)})
    return found


def _pattern_of(call: ast.Call) -> ast.AST | None:
    # Give the pattern of a call: its first argument, or `pattern=`.
    if call.args:
        return call.args[0]
    for item in call.keywords:
        if item.arg == "pattern":
            return item.value
    return None


def _is_verbose(call: ast.Call, known: dict[str, str]) -> bool:
    # Does a call pass `re.VERBOSE` among its flags?
    values = [*call.args[1:], *(item.value for item in call.keywords)]
    parts: list[ast.AST] = []
    for value in values:
        parts.extend(ast.walk(value))
    return any(imports.dotted(part, known) in VERBOSE for part in parts)


def _uses(tree: ast.Module) -> list[_Use]:
    # List the calls of `re` that take a pattern.
    known = imports.aliases(tree)
    constants = _constants(tree)
    found = []
    for call in imports.called(tree, CALLS):
        pattern = _pattern_of(call)
        literal = pattern
        if isinstance(pattern, ast.Name):
            literal = constants.get(pattern.id)
        found.append(_Use(call, pattern,
                          literal if _is_literal(literal) else None,
                          _is_verbose(call, known)))
    return found


def _catches_re_error(handler: ast.ExceptHandler,
                      known: dict[str, str]) -> bool:
    # Does a handler catch `re.error`, alone or in a tuple?
    caught = handler.type
    parts = caught.elts if isinstance(caught, ast.Tuple) else [caught]
    return any(imports.dotted(part, known) in ERRORS for part in parts)


def _validating(tree: ast.Module) -> set[int]:
    # Collect the identity of every node in the body of a `try` that has
    # a handler for `re.error`: that code tests a pattern.
    known = imports.aliases(tree)
    found: set[int] = set()
    for node in base.find(tree, TRIES):
        if any(item.type is not None and _catches_re_error(item, known)
               for item in node.handlers):
            for statement in node.body:
                found.update(id(part) for part in ast.walk(statement))
    return found


def _judged(tree: ast.Module) -> list[_Use]:
    # List the calls of `re` that are not tests of a pattern.
    exempt = _validating(tree)
    return [use for use in _uses(tree) if id(use.call) not in exempt]


class LiteralPatterns(base.TreeRule):
    """RE-001: a pattern is a literal or a module-level constant."""

    rule_id = "PYT-RE-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [use.call for use in _judged(tree)
             if use.pattern is not None and use.literal is None],
            source, "a pattern that is built at run time")


def _is_raw(node: ast.Constant, source: Source) -> bool:
    # Is the literal at a node written as a raw string?
    return literals.is_raw(ast.get_source_segment(source.text, node) or "")


class RawPatterns(base.TreeRule):
    """RE-002: a pattern literal is a raw string."""

    rule_id = "PYT-RE-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [use.call for use in _uses(tree)
             if use.literal is not None and not _is_raw(use.literal, source)],
            source, "a pattern that is not a raw string")


def _inside_functions(tree: ast.Module) -> set[int]:
    # Collect the identity of every node inside a function.
    found: set[int] = set()
    for node in base.find(tree, DEFINITIONS):
        found.update(id(part) for part in ast.walk(node))
    return found


class CompiledPatterns(base.TreeRule):
    """RE-003: a pattern is compiled once, at module level."""

    rule_id = "PYT-RE-003"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        inside = _inside_functions(tree)
        return base.report(
            [use.call for use in _judged(tree) if id(use.call) in inside],
            source, "a pattern that is used in a function")


class PatternsCompile(base.TreeRule):
    """RE-004: a pattern literal compiles."""

    rule_id = "PYT-RE-004"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [use.call for use in _uses(tree)
             if use.literal is not None
             and not regex.compiles(use.literal.value, verbose=use.verbose)],
            source, "a pattern that does not compile")


class LongPatterns(base.TreeRule):
    """RE-005: a long pattern uses `re.VERBOSE`."""

    rule_id = "PYT-RE-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        limit = standard.THRESHOLDS["pattern length"]
        return base.report(
            [use.call for use in _uses(tree)
             if use.literal is not None and not use.verbose
             and len(use.literal.value) > limit],
            source, "a long pattern with no `re.VERBOSE`")


class NestedQuantifiers(base.TreeRule):
    """RE-006: no nested quantifiers of the catastrophic shapes."""

    rule_id = "PYT-RE-006"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [use.call for use in _uses(tree)
             if use.literal is not None
             and regex.catastrophic(use.literal.value, verbose=use.verbose)],
            source, "a pattern with nested quantifiers")


RULES = (
    LiteralPatterns,
    RawPatterns,
    CompiledPatterns,
    PatternsCompile,
    LongPatterns,
    NestedQuantifiers,
)
