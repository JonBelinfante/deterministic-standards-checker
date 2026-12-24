# python-kind: library
"""The rules about switches and `instanceof` chains.

A finding is at the `switch` keyword, or at the first `if` of a chain,
once for each. The details name the shape and never print a value of
the file.
"""

__all__ = [
    "Idiom001",
    "Idiom002",
    "Idiom003",
    "Idiom006",
    "Idiom007",
    "RULES",
]

from collections.abc import Iterator
from typing import override

from javacheck import nodes, shapes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree

MIN_BRANCHES = 3
_SWITCHES = (tree.SwitchStatement, tree.SwitchExpression)
Arm = tuple[tree.Node, ...]


def _text(source: Source, index: int) -> str:
    """Give the text of a token."""
    return source.parsed.tokens[index].text


def _has_default(switch: tree.Node) -> bool:
    """Say whether a switch has a `default`, alone or in `case null, default`."""
    return any(
        case.is_default
        or any(isinstance(label, tree.DefaultLabel) for label in case.labels)
        for case in switch.cases
    )


def _arms(switch: tree.Node) -> list[Arm]:
    """Give the statements of each arm; stacked colon labels are one arm."""
    arms: list[Arm] = []
    stacked = False
    for case in switch.cases:
        stacked = not case.is_arrow and not case.body
        if not stacked:
            arms.append(case.body)
    if stacked:
        arms.append(())
    return arms


def _one(statements: Arm) -> tree.Node | None:
    """Give the one statement of an arm, braces looked through, or None."""
    if len(statements) == 1 and isinstance(statements[0], tree.Block):
        statements = statements[0].statements
    return statements[0] if len(statements) == 1 else None


class Idiom001(base.NodeRule):
    """JAV-IDIOM-001: a `switch` has no colon label."""

    rule_id = "JAV-IDIOM-001"
    node_types = _SWITCHES

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if all(case.is_arrow for case in node.cases):
            return base.report(())
        detail = "this switch has a colon label: use an arrow label"
        return base.report((base.at_node(source, node, detail),))


def _is_return_arm(arm: Arm) -> bool:
    statement = _one(arm)
    return isinstance(statement, tree.ReturnStatement) and statement.value is not None


def _is_throw_arm(arm: Arm) -> bool:
    return isinstance(_one(arm), tree.ThrowStatement)


def _returns_every_arm(switch: tree.Node) -> bool:
    """Say whether every arm is a return with a value or a throw."""
    arms = _arms(switch)
    return any(_is_return_arm(arm) for arm in arms) and all(
        _is_return_arm(arm) or _is_throw_arm(arm) for arm in arms
    )


class Idiom002(base.NodeRule):
    """JAV-IDIOM-002: a `switch` that only returns is `return switch`."""

    rule_id = "JAV-IDIOM-002"
    node_types = (tree.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        statements = node.body.statements if node.body is not None else ()
        last = statements[-1] if statements else None
        if isinstance(last, tree.SwitchStatement) and _returns_every_arm(last):
            detail = "every arm of this switch returns: return a switch expression"
            return base.report((base.at_node(source, last, detail),))
        return base.report(())


def _assigned(statement: tree.Node | None, source: Source) -> str | None:
    """Give the target of a plain assignment statement, or None."""
    if not isinstance(statement, tree.ExpressionStatement):
        return None
    found = statement.expression
    if not isinstance(found, tree.Assignment):
        return None
    if _text(source, found.operator) != "=":
        return None
    name = shapes.target_of(found.target, lambda index: _text(source, index))
    return None if name is None else name.removeprefix("this.")


def _assigns_one_target(switch: tree.Node, source: Source) -> bool:
    """Say whether every arm assigns one target or throws, and one assigns."""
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
    """JAV-IDIOM-003: a `switch` that only assigns is an assigned `switch`."""

    rule_id = "JAV-IDIOM-003"
    node_types = (tree.SwitchStatement,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        arrows = all(case.is_arrow for case in node.cases)
        if arrows and _has_default(node) and _assigns_one_target(node, source):
            detail = "every arm of this switch assigns one target: assign a switch expression"
            return base.report((base.at_node(source, node, detail),))
        return base.report(())


def _type_name(kind: tree.Node, source: Source) -> str | None:
    """Give the last name of a class type, or None for another type."""
    if isinstance(kind, tree.ClassType):
        return _text(source, kind.segments[-1].name)
    return None


def _is_field_path(label: tree.Node) -> bool:
    """Say whether a label is a name followed by field links only."""
    return (
        isinstance(label, tree.MemberChain)
        and isinstance(label.root, tree.NameExpression)
        and all(isinstance(link, tree.FieldLink) for link in label.links)
    )


def _constant_name(label: tree.Node, source: Source) -> tuple[str | None, str] | None:
    """Give the qualifier and the name an enum label names, or None."""
    if isinstance(label, tree.NameExpression):
        return None, _text(source, label.name)
    if not _is_field_path(label):
        return None
    names = [label.root.name] + [link.name for link in label.links]
    return _text(source, names[-2]), _text(source, names[-1])


def _labels(switch: tree.Node) -> Iterator[tree.Node]:
    """Give the labels of the cases that have no guard."""
    for case in switch.cases:
        if case.guard is None:
            yield from case.labels


def _pattern_type(label: tree.Node) -> tree.Node | None:
    if isinstance(label, (tree.TypePattern, tree.RecordPattern)):
        return label.type
    return None


def _enums_covered(switch: tree.Node, enum: tree.EnumDecl, source: Source) -> bool:
    """Say whether the labels of a switch name every constant of an enum."""
    own = _text(source, enum.name)
    named = set()
    for label in _labels(switch):
        found = _constant_name(label, source)
        if found is not None and found[0] in (None, own):
            named.add(found[1])
    wanted = {_text(source, item.name) for item in enum.constants}
    return bool(wanted) and wanted <= named


def _super_names(declaration: tree.TypeDecl, source: Source) -> set[str]:
    """Give the names a type extends or implements."""
    parts = []
    for field in ("extends", "implements"):
        value = getattr(declaration, field, None)
        parts.extend([value] if isinstance(value, tree.Node) else value or ())
    return {_type_name(item, source) for item in parts}


def _permitted(
    sealed: tree.TypeDecl, types: tuple[tree.TypeDecl, ...], source: Source
) -> set[str]:
    """Give the names of the permitted subtypes of a sealed type."""
    permits = getattr(sealed, "permits", ())
    if permits:
        return {_type_name(item, source) for item in permits}
    own = _text(source, sealed.name)
    return {
        _text(source, item.name)
        for item in types
        if item is not sealed and own in _super_names(item, source)
    }


def _is_sealed(declaration: tree.TypeDecl, source: Source) -> bool:
    modifiers = declaration.modifiers
    words = () if modifiers is None else modifiers.words
    return any(_text(source, word) == "sealed" for word in words)


def _sealed_covered(
    switch: tree.Node,
    sealed: tree.TypeDecl,
    types: tuple[tree.TypeDecl, ...],
    source: Source,
) -> bool:
    """Say whether the labels of a switch name every permitted subtype."""
    named = {
        _type_name(kind, source)
        for kind in map(_pattern_type, _labels(switch))
        if kind is not None
    }
    wanted = _permitted(sealed, types, source)
    return bool(wanted) and wanted <= named


def _covers_a_type(
    switch: tree.Node, types: tuple[tree.TypeDecl, ...], source: Source
) -> bool:
    """Say whether a switch names all of an enum or of a sealed type."""
    for declaration in types:
        if isinstance(declaration, tree.EnumDecl):
            if _enums_covered(switch, declaration, source):
                return True
        elif _is_sealed(declaration, source):
            if _sealed_covered(switch, declaration, types, source):
                return True
    return False


class Idiom006(base.TreeRule):
    """JAV-IDIOM-006: a `switch` that names every case has no `default`."""

    rule_id = "JAV-IDIOM-006"

    @override
    def check_tree(
        self, unit: tree.CompilationUnit, source: Source
    ) -> base.Outcome:
        found = list(nodes.walk(unit))
        types = tuple(item for item, _ in found if isinstance(item, tree.TypeDecl))
        detail = "this switch names every case and has a default: delete the default"
        return base.report(
            base.at_node(source, item, detail)
            for item, _ in found
            if isinstance(item, _SWITCHES)
            and _has_default(item)
            and _covers_a_type(item, types, source)
        )


def _tested_name(condition: tree.Node, source: Source) -> str | None:
    """Give the simple name a condition tests with `instanceof`, or None."""
    if not isinstance(condition, tree.InstanceOf):
        return None
    operand = condition.operand
    if isinstance(operand, tree.NameExpression):
        return _text(source, operand.name)
    return None


class Idiom007(base.NodeRule):
    """JAV-IDIOM-007: an `instanceof` chain of 3 branches is a `switch`."""

    rule_id = "JAV-IDIOM-007"
    node_types = (tree.IfChain,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        names = {_tested_name(item.condition, source) for item in node.branches}
        if len(node.branches) >= MIN_BRANCHES and len(names) == 1 and None not in names:
            detail = "this chain tests one name with instanceof: use a pattern switch"
            return base.report((base.at_node(source, node, detail),))
        return base.report(())


RULES: tuple[type[base.Rule], ...] = (
    Idiom001,
    Idiom002,
    Idiom003,
    Idiom006,
    Idiom007,
)
