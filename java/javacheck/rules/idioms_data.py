# python-kind: library
"""The idiom rules about a whole class and about a filled list: IDIOM-008 and 009.

A record instead of a plain data class (008) and a stream instead of a
loop that only maps or filters (009). Each rule judges the shape the
text gives and nothing near it: where a form is only almost the shape,
the file passes.
"""

__all__ = [
    "Idiom008",
    "Idiom009",
    "RULES",
]

import itertools
from typing import override

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree


def _text(source: Source, index: int) -> str:
    """The text of one token."""
    return source.parsed.tokens[index].text


def _texts(source: Source, node: tree.Node) -> tuple[str, ...]:
    """The text of each token of a node."""
    return tuple(
        token.text
        for token in source.parsed.tokens[node.first : node.last + 1]
    )


def _name_of(source: Source, node: tree.Node | None) -> str | None:
    """The text of a simple name, or None when the node is not one."""
    if isinstance(node, tree.NameExpression):
        return _text(source, node.name)
    return None


def _has_word(
    source: Source, modifiers: tree.Modifiers | None, word: str
) -> bool:
    """Say whether a declaration has a modifier word."""
    if modifiers is None:
        return False
    return any(_text(source, index) == word for index in modifiers.words)


def _this_field(source: Source, node: tree.Node | None) -> str | None:
    """The name of the field in `this.name`, or None."""
    if not isinstance(node, tree.MemberChain):
        return None
    if not isinstance(node.root, tree.ThisExpression):
        return None
    if len(node.links) != 1 or not isinstance(node.links[0], tree.FieldLink):
        return None
    return _text(source, node.links[0].name)


def _one_call(node: tree.Node | None) -> tree.CallLink | None:
    """The call of `name.call(...)`, a chain of exactly one call."""
    if not isinstance(node, tree.MemberChain) or len(node.links) != 1:
        return None
    link = node.links[0]
    if isinstance(link, tree.CallLink) and link.type_arguments is None:
        return link
    return None


class Idiom008(base.NodeRule):
    """JAV-IDIOM-008: a final class that is only a record."""

    rule_id = "JAV-IDIOM-008"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree.ClassDecl,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not _is_plain(node, source) or not _is_data_class(node, source):
            return base.report(())
        detail = (
            "the class only holds its fields, one constructor that assigns "
            "them and an accessor for each: declare a record"
        )
        token = source.parsed.tokens[node.name]
        return base.report((base.at_token(source, token, detail),))


def _is_plain(node: tree.ClassDecl, source: Source) -> bool:
    """Say whether a class is final with no annotation and no extends."""
    if node.extends is not None or node.modifiers is None:
        return False
    if node.modifiers.annotations:
        return False
    return _has_word(source, node.modifiers, "final")


def _is_data_class(node: tree.ClassDecl, source: Source) -> bool:
    """Say whether the members of a class are those of a record."""
    members = [
        member for member in node.members if not _is_static(member, source)
    ]
    constructors = _of_kind(members, tree.ConstructorDecl)
    fields = _fields_of(_of_kind(members, tree.FieldDecl), source)
    if _of_kind(members, tree.Initializer) or not fields:
        return False
    if len(constructors) != 1:
        return False
    return _assigns_all(constructors[0], fields, source) and _only_accessors(
        _of_kind(members, tree.MethodDecl), [name for name, _ in fields], source
    )


def _of_kind(members: list[tree.Node], kind: type) -> list:
    """The members that are of one kind of node."""
    return [item for item in members if isinstance(item, kind)]


def _fields_of(
    held: list[tree.FieldDecl], source: Source
) -> list[tuple[str, tuple]]:
    """The fields of the declarations, or none when one does not fit."""
    if not all(_fits_field(item, source) for item in held):
        return []
    return [pair for item in held for pair in _declared(item, source)]


def _is_static(member: tree.Node, source: Source) -> bool:
    """Say whether a member is static: a static initialiser too."""
    if isinstance(member, tree.Initializer):
        return member.is_static
    return _has_word(source, member.modifiers, "static")


def _fits_field(member: tree.FieldDecl, source: Source) -> bool:
    """Say whether an instance field is private, final and not set here."""
    return (
        _has_word(source, member.modifiers, "private")
        and _has_word(source, member.modifiers, "final")
        and all(item.initializer is None for item in member.declarators)
    )


def _declared(
    member: tree.FieldDecl, source: Source
) -> list[tuple[str, tuple]]:
    """The name and the type of each field a declaration makes."""
    kind = _texts(source, member.type)
    return [
        (_text(source, item.name), (kind, item.dimensions))
        for item in member.declarators
    ]


def _assigns_all(
    constructor: tree.ConstructorDecl,
    fields: list[tuple[str, tuple]],
    source: Source,
) -> bool:
    """Say whether a constructor does only `this.f = f` for each field."""
    params = [
        (
            _text(source, item.name),
            (_texts(source, item.type), item.dimensions),
            item.is_varargs,
        )
        for item in constructor.parameters
        if item.type is not None
    ]
    if params != [(name, kind, False) for name, kind in fields]:
        return False
    body = constructor.body.statements
    if len(body) != len(fields):
        return False
    return all(
        _assigns(source, statement, name)
        for statement, (name, _) in zip(body, fields, strict=True)
    )


def _assigns(source: Source, statement: tree.Node, name: str) -> bool:
    """Say whether a statement is `this.name = name;`."""
    if not isinstance(statement, tree.ExpressionStatement):
        return False
    found = statement.expression
    if not isinstance(found, tree.Assignment):
        return False
    return (
        _text(source, found.operator) == "="
        and _this_field(source, found.target) == name
        and _name_of(source, found.value) == name
    )


def _only_accessors(
    methods: list[tree.MethodDecl], names: list[str], source: Source
) -> bool:
    """Say whether each field has an accessor and nothing else is there."""
    seen: set[str] = set()
    for method in methods:
        name = _text(source, method.name)
        if name in ("equals", "hashCode", "toString"):
            continue
        if name not in names or not _returns_field(method, name, source):
            return False
        seen.add(name)
    return seen == set(names)


def _returns_field(
    method: tree.MethodDecl, name: str, source: Source
) -> bool:
    """Say whether a method is `return name;` or `return this.name;`."""
    if method.parameters or method.body is None:
        return False
    statements = method.body.statements
    if len(statements) != 1 or not isinstance(
        statements[0], tree.ReturnStatement
    ):
        return False
    value = statements[0].value
    return name in (_name_of(source, value), _this_field(source, value))


class Idiom009(base.NodeRule):
    """JAV-IDIOM-009: a list filled by a loop that only maps or filters."""

    rule_id = "JAV-IDIOM-009"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree.Block, tree.SwitchCase)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        statements = _statements(node)
        detail = (
            "a new list is filled by a loop that only adds each element, "
            "or each one that passes a test: use a stream"
        )
        found = [
            base.at_node(source, loop, detail)
            for first, loop in itertools.pairwise(statements)
            if isinstance(loop, tree.ForEachStatement)
            and _fills(source, first, loop)
        ]
        return base.report(found)


def _statements(node: tree.Node) -> tuple[tree.Node, ...]:
    """The statements one after another in a block or a colon case."""
    if isinstance(node, tree.Block):
        return node.statements
    return () if node.is_arrow else node.body


def _fills(
    source: Source, declaration: tree.Node, loop: tree.ForEachStatement
) -> bool:
    """Say whether a loop only fills the list that was just declared."""
    name = _new_list(source, declaration)
    if name is None:
        return False
    body = _single(loop.body)
    if isinstance(body, tree.IfChain):
        if len(body.branches) != 1 or body.otherwise is not None:
            return False
        body = _single(body.branches[0].body)
    return _is_add(source, body, name)


def _new_list(source: Source, node: tree.Node) -> str | None:
    """The name a statement gives to a new empty list, or None."""
    if not isinstance(node, tree.LocalVariableStatement):
        return None
    if len(node.declarators) != 1:
        return None
    item = node.declarators[0]
    if item.dimensions or not _is_empty_list(source, item.initializer):
        return None
    return _text(source, item.name)


def _is_empty_list(source: Source, made: tree.Node | None) -> bool:
    """Say whether a value is `new ArrayList<...>()` or a linked list."""
    if not isinstance(made, tree.ClassCreation):
        return False
    if made.arguments or made.body is not None:
        return False
    kind = made.type
    if not isinstance(kind, tree.ClassType) or len(kind.segments) != 1:
        return False
    segment = kind.segments[0]
    return segment.arguments is not None and _text(source, segment.name) in (
        "ArrayList",
        "LinkedList",
    )


def _single(body: tree.Node | None) -> tree.Node | None:
    """The one statement of a body, with braces or without."""
    if isinstance(body, tree.Block):
        return body.statements[0] if len(body.statements) == 1 else None
    return body


def _is_add(source: Source, node: tree.Node | None, name: str) -> bool:
    """Say whether a statement is `name.add(one argument);`."""
    if not isinstance(node, tree.ExpressionStatement):
        return False
    chain = node.expression
    link = _one_call(chain)
    if link is None or len(link.arguments) != 1:
        return False
    return _name_of(source, chain.root) == name and (
        _text(source, link.name) == "add"
    )


RULES: tuple[type[base.Rule], ...] = (
    Idiom008,
    Idiom009,
)
