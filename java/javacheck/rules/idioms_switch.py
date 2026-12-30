# python-kind: library
"""The rules about switches and `instanceof` chains.

A finding is at the `switch` keyword, or at the first `if` of a chain,
once for each. The details name the shape and never print a value of
the file.
"""

__all__ = ["Idiom001", "Idiom002", "Idiom003", "Idiom006", "Idiom007", "RULES"]

from functools import partial
from typing import override

from javacheck import nodes, shapes, switch_labels
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

MIN_BRANCHES = 3
_SWITCHES = (tree_stmts.SwitchStatement, tree_stmts.SwitchExpression)
type Arm = tuple[tree_base.Node, ...]


def _text(source: Source, index: int) -> str:
    # Give the text of a token.
    return source.parsed.tokens[index].text


def _arms(switch: tree_base.Node) -> list[Arm]:
    # Give the statements of each arm; stacked colon labels are one arm.
    arms: list[Arm] = []
    stacked = False
    for case in switch.cases:
        stacked = not case.is_arrow and not case.body
        if not stacked:
            arms.append(case.body)
    if stacked:
        arms.append(())
    return arms


def _one(statements: Arm) -> tree_base.Node | None:
    # Give the one statement of an arm, braces looked through, or None.
    if len(statements) == 1 and isinstance(statements[0], tree_stmts.Block):
        statements = statements[0].statements
    return statements[0] if len(statements) == 1 else None


class Idiom001(base.NodeRule):
    """JAV-IDIOM-001: a `switch` has no colon label."""

    rule_id = "JAV-IDIOM-001"
    node_types = _SWITCHES

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if all(case.is_arrow for case in node.cases):
            return base.report(())
        detail = "this switch has a colon label: use an arrow label"
        return base.report((base.at_node(source, node, detail),))


def _is_return_arm(arm: Arm) -> bool:
    statement = _one(arm)
    return (
        isinstance(statement, tree_stmts.ReturnStatement)
        and statement.value is not None
    )


def _is_throw_arm(arm: Arm) -> bool:
    return isinstance(_one(arm), tree_stmts.ThrowStatement)


def _returns_every_arm(switch: tree_base.Node) -> bool:
    # Say whether every arm is a return with a value or a throw.
    arms = _arms(switch)
    return any(_is_return_arm(arm) for arm in arms) and all(
        _is_return_arm(arm) or _is_throw_arm(arm) for arm in arms
    )


class Idiom002(base.NodeRule):
    """JAV-IDIOM-002: a `switch` that only returns: `return switch`."""

    rule_id = "JAV-IDIOM-002"
    node_types = (tree_decls.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        statements = node.body.statements if node.body is not None else ()
        last = statements[-1] if statements else None
        if isinstance(last, tree_stmts.SwitchStatement) and _returns_every_arm(
            last
        ):
            detail = (
                "every arm of this switch returns: return a switch expression"
            )
            return base.report((base.at_node(source, last, detail),))
        return base.report(())


def _assigned(statement: tree_base.Node | None, source: Source) -> str | None:
    # Give the target of a plain assignment statement, or None.
    if not isinstance(statement, tree_stmts.ExpressionStatement):
        return None
    found = statement.expression
    if not isinstance(found, tree_exprs.Assignment):
        return None
    if _text(source, found.operator) != "=":
        return None
    name = shapes.target_of(found.target, lambda index: _text(source, index))
    return None if name is None else name.removeprefix("this.")


def _assigns_one_target(switch: tree_base.Node, source: Source) -> bool:
    # Say whether every arm assigns one target or throws, and one
    # assigns.
    targets = set()
    for arm in (case.body for case in switch.cases):
        if _is_throw_arm(arm):
            continue
        target = _assigned(_one(arm), source)
        if target is None:
            return False
        targets.add(target)
    return len(targets) == 1


class Idiom003(base.NodeRule):
    """JAV-IDIOM-003: a `switch` that only assigns is assigned."""

    rule_id = "JAV-IDIOM-003"
    node_types = (tree_stmts.SwitchStatement,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        arrows = all(case.is_arrow for case in node.cases)
        has_default = switch_labels.has_default(node)
        if arrows and has_default and _assigns_one_target(node, source):
            detail = (
                "every arm of this switch assigns one target: assign "
                "a switch expression"
            )
            return base.report((base.at_node(source, node, detail),))
        return base.report(())


def _type_name(kind: tree_base.Node, source: Source) -> str | None:
    # Give the last name of a class type, or None for another type.
    if isinstance(kind, tree_types.ClassType):
        return _text(source, kind.segments[-1].name)
    return None


def _pattern_type(label: tree_base.Node) -> tree_base.Node | None:
    if isinstance(label, (tree_types.TypePattern, tree_types.RecordPattern)):
        return label.type
    return None


def _super_names(declaration: tree_decls.TypeDecl, source: Source) -> set[str]:
    # Give the names a type extends or implements.
    parts = []
    for value in (
        getattr(declaration, "extends", None),
        getattr(declaration, "implements", None),
    ):
        parts.extend(
            [value] if isinstance(value, tree_base.Node) else value or ()
        )
    return {_type_name(item, source) for item in parts}


def _permitted(
    sealed: tree_decls.TypeDecl,
    types: tuple[tree_decls.TypeDecl, ...],
    source: Source,
) -> set[str]:
    # Give the names of the permitted subtypes of a sealed type.
    permits = getattr(sealed, "permits", ())
    if permits:
        return {_type_name(item, source) for item in permits}
    own = _text(source, sealed.name)
    return {
        _text(source, item.name)
        for item in types
        if item is not sealed and own in _super_names(item, source)
    }


def _is_sealed(declaration: tree_decls.TypeDecl, source: Source) -> bool:
    modifiers = declaration.modifiers
    words = () if modifiers is None else modifiers.words
    return any(_text(source, word) == "sealed" for word in words)


def _sealed_covered(
    switch: tree_base.Node,
    sealed: tree_decls.TypeDecl,
    types: tuple[tree_decls.TypeDecl, ...],
    source: Source,
) -> bool:
    # Say whether the labels of a switch name every permitted subtype.
    named = {
        _type_name(kind, source)
        for kind in map(_pattern_type, switch_labels.labels(switch))
        if kind is not None
    }
    wanted = _permitted(sealed, types, source)
    return bool(wanted) and wanted <= named


def _covers_a_type(
    switch: tree_base.Node,
    types: tuple[tree_decls.TypeDecl, ...],
    source: Source,
) -> bool:
    # Say whether a switch names all of an enum or of a sealed type.
    for declaration in types:
        if isinstance(declaration, tree_decls.EnumDecl):
            covered = switch_labels.covers(
                switch, declaration, partial(_text, source)
            )
        else:
            covered = _is_sealed(declaration, source) and _sealed_covered(
                switch, declaration, types, source
            )
        if covered:
            return True
    return False


class Idiom006(base.TreeRule):
    """JAV-IDIOM-006: a `switch` naming every case has no `default`."""

    rule_id = "JAV-IDIOM-006"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        found = list(nodes.walk(unit))
        types = tuple(
            item for item, _ in found if isinstance(item, tree_decls.TypeDecl)
        )
        detail = (
            "this switch names every case and has a default: delete "
            "the default"
        )
        return base.report(
            base.at_node(source, item, detail)
            for item, _ in found
            if isinstance(item, _SWITCHES)
            and switch_labels.has_default(item)
            and _covers_a_type(item, types, source)
        )


def _tested_name(condition: tree_base.Node, source: Source) -> str | None:
    # Give the simple name a condition tests with `instanceof`, or None.
    if not isinstance(condition, tree_exprs.InstanceOf):
        return None
    operand = condition.operand
    if isinstance(operand, tree_exprs.NameExpression):
        return _text(source, operand.name)
    return None


class Idiom007(base.NodeRule):
    """JAV-IDIOM-007: an `instanceof` chain of 3 is a `switch`."""

    rule_id = "JAV-IDIOM-007"
    node_types = (tree_stmts.IfChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        names = {
            _tested_name(item.condition, source) for item in node.branches
        }
        if (
            len(node.branches) >= MIN_BRANCHES
            and len(names) == 1
            and None not in names
        ):
            detail = (
                "this chain tests one name with instanceof: use a "
                "pattern switch"
            )
            return base.report((base.at_node(source, node, detail),))
        return base.report(())


RULES: tuple[type[base.Rule], ...] = (
    Idiom001,
    Idiom002,
    Idiom003,
    Idiom006,
    Idiom007,
)
