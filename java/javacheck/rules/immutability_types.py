# python-kind: library
"""The rules of what a type hands out and takes in.

They are about collections and `Optional`.

IMM-005 judges a method that returns a field of its own class; IMM-006
judges the types of fields, record components and parameters. Both ask
`javacheck.jdktypes` whether a written name is a JDK name.
"""

__all__ = ["Imm005", "Imm006", "RULES"]

from collections.abc import Iterator, Sequence
from typing import cast, override

from javacheck import members, nodes
from javacheck.jdktypes import JdkLookupMixin, class_type_of
from javacheck.publicity import modifier_words
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)
from javacheck.syntax.tokens import Token

_OF = "of"

_RETURNED = frozenset(
    (
        "Collection",
        "List",
        "Set",
        "Map",
        "Queue",
        "Deque",
        "ArrayList",
        "LinkedList",
        "HashMap",
        "LinkedHashMap",
        "TreeMap",
        "HashSet",
        "LinkedHashSet",
        "TreeSet",
        "ArrayDeque",
    )
)
_OPTIONALS = frozenset(
    ("Optional", "OptionalInt", "OptionalLong", "OptionalDouble")
)
_PREFIXES = ("copy", "unmodifiable", "immutable")
_FACTORIES = {"List": (_OF,), "Set": (_OF,), "Map": (_OF, "ofEntries")}
_NOT_OWN = (
    tree_exprs.Lambda,
    tree_exprs.ClassCreation,
    tree_stmts.LocalClassStatement,
)


def _own_returns(body: tree_base.Node) -> Iterator[tree_stmts.ReturnStatement]:
    # The `return` statements of a method itself, in order.
    #
    # A lambda, an anonymous class and a local class hold returns of
    # their
    # own, which are not the method's.
    pending = [body]
    while pending:
        node = pending.pop()
        if isinstance(node, tree_stmts.ReturnStatement):
            yield node
        elif not isinstance(node, _NOT_OWN):
            pending.extend(reversed(tree_base.child_nodes(node)))


def _direct_field(value: tree_base.Node | None) -> tuple[int, bool] | None:
    # The name token of a bare `field` or `this.field`, and whether
    # bare.
    if isinstance(value, tree_exprs.NameExpression):
        return value.name, True
    if isinstance(value, tree_exprs.MemberChain) and isinstance(
        value.root, tree_exprs.ThisExpression
    ):
        link = value.links[0]
        if len(value.links) == 1 and isinstance(link, tree_exprs.FieldLink):
            return link.name, False
    return None


def _is_bracketed(statement: tree_stmts.ReturnStatement) -> bool:
    # Say whether the returned value is in brackets, which the tree
    # drops.
    value = cast(tree_base.Node, statement.value)
    return value.first != statement.first + 1


def _local_names(
    method: tree_decls.MethodDecl, tokens: Sequence[Token]
) -> frozenset[str]:
    # The names of the parameters and variables a method declares.
    found = {tokens[parameter.name].text for parameter in method.parameters}
    for node in nodes.below(method):
        if isinstance(node, tree_stmts.LocalVariableStatement):
            found.update(tokens[item.name].text for item in node.declarators)
        elif isinstance(
            node,
            (
                tree_types.Parameter,
                tree_types.TypePattern,
                tree_stmts.ForEachStatement,
            ),
        ):
            found.add(tokens[node.name].text)
        elif isinstance(node, tree_stmts.CatchClause):
            found.add(tokens[node.name].text)
    return frozenset(found)


def _dotted(value: tree_exprs.MemberChain, tokens: Sequence[Token]) -> str:
    # The qualifier of the last call of a chain, as written.
    if not isinstance(value.root, tree_exprs.NameExpression):
        return ""
    parts = [tokens[value.root.name].text]
    for link in value.links[:-1]:
        if not isinstance(link, tree_exprs.FieldLink):
            return ""
        parts.append(tokens[link.name].text)
    return ".".join(parts)


def _is_factory(
    value: tree_exprs.MemberChain, name: str, tokens: Sequence[Token]
) -> bool:
    qualifier = _dotted(value, tokens)
    simple = qualifier.removeprefix("java.util.")
    return name in _FACTORIES.get(simple, ())


def _is_exempt(value: tree_base.Node | None, tokens: Sequence[Token]) -> bool:
    # Say whether a value is a fixed collection or a copy or a view.
    if isinstance(value, tree_exprs.UnqualifiedCall):
        return tokens[value.name].text.startswith(_PREFIXES)
    if not isinstance(value, tree_exprs.MemberChain):
        return False
    last = value.links[-1]
    if not isinstance(last, tree_exprs.CallLink):
        return False
    name = tokens[last.name].text
    return name.startswith(_PREFIXES) or _is_factory(value, name, tokens)


def _set_in(
    member: tree_decls.ConstructorDecl, tokens: Sequence[Token]
) -> Iterator[tuple[str, tree_base.Node]]:
    # Each name a constructor sets with `=` as `name` or `this.name`.
    shadowed = {tokens[parameter.name].text for parameter in member.parameters}
    for node in nodes.below(member.body):
        if (
            not isinstance(node, tree_exprs.Assignment)
            or tokens[node.operator].text != "="
        ):
            continue
        direct = _direct_field(node.target)
        if direct is None:
            continue
        name = tokens[direct[0]].text
        if not (direct[1] and name in shadowed):
            yield name, node.value


def _constructor_values(
    decl: tree_decls.TypeDecl, tokens: Sequence[Token]
) -> Iterator[tuple[str, tree_base.Node]]:
    # Each name the constructors of a type set, with the value.
    for member in decl.members:
        if isinstance(member, tree_decls.ConstructorDecl):
            yield from _set_in(member, tokens)


def _fixed_fields(
    decl: tree_decls.TypeDecl, tokens: Sequence[Token]
) -> frozenset[str]:
    # The fields whose every start value is a fixed collection or a
    # copy.
    values: dict[str, list[tree_base.Node | None]] = {}
    for _, declarator in members.declared_fields(decl):
        if declarator.initializer is not None:
            held = values.setdefault(tokens[declarator.name].text, [])
            held.append(declarator.initializer)
    for name, value in _constructor_values(decl, tokens):
        held = values.setdefault(name, [])
        held.append(value)
    return frozenset(
        name
        for name, held in values.items()
        if all(_is_exempt(value, tokens) for value in held)
    )


class Imm005(JdkLookupMixin, base.NodeRule):
    """JAV-IMM-005: a non-private method returns no collection field."""

    rule_id = "JAV-IMM-005"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.TypeDecl,)

    def _returns_collection(
        self, method: tree_decls.MethodDecl, source: Source
    ) -> bool:
        declared = method.return_type
        if not isinstance(declared, tree_types.ClassType):
            return False
        return self.is_jdk_type(declared, _RETURNED, source.parsed)

    def _returned_fields(
        self,
        method: tree_decls.MethodDecl,
        fields: frozenset[str],
        tokens: Sequence[Token],
    ) -> Iterator[tree_stmts.ReturnStatement]:
        body = cast(tree_base.Node, method.body)
        local = _local_names(method, tokens)
        for statement in _own_returns(body):
            direct = _direct_field(statement.value)
            if direct is None or _is_bracketed(statement):
                continue
            name = tokens[direct[0]].text
            if name in fields and not (direct[1] and name in local):
                yield statement

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        decl = cast(tree_decls.TypeDecl, node)
        tokens = source.parsed.tokens
        fixed = _fixed_fields(decl, tokens)
        fields = (
            frozenset(
                tokens[declarator.name].text
                for _, declarator in members.declared_fields(decl)
            )
            - fixed
        )
        detail = (
            "a method returns a collection field of its own class directly"
        )
        found = []
        for method in members.methods(decl):
            if method.body is None or "private" in modifier_words(
                method.modifiers, tokens
            ):
                continue
            if not self._returns_collection(method, source):
                continue
            found.extend(
                base.at_token(source, tokens[statement.first], detail)
                for statement in self._returned_fields(method, fields, tokens)
            )
        return base.report(found)


def _declared_types(node: tree_base.Node) -> Iterator[tree_base.Node | None]:
    # The types of what a declaration declares: a field, parameters.
    if isinstance(node, tree_decls.FieldDecl):
        yield node.type
    elif isinstance(node, tree_decls.RecordDecl):
        yield from (part.type for part in node.components)
    elif isinstance(node, (tree_decls.MethodDecl, tree_decls.ConstructorDecl)):
        yield from (part.type for part in node.parameters)


def _is_open_optional(
    written: tree_types.ClassType, tokens: Sequence[Token]
) -> bool:
    # Say whether a type is written `Optional<?>`: the simple name and
    # one unbounded wildcard.
    if len(written.segments) != 1:
        return False
    segment = written.segments[0]
    arguments = segment.arguments
    if tokens[segment.name].text != "Optional" or arguments is None:
        return False
    return (
        len(arguments) == 1
        and isinstance(arguments[0], tree_types.Wildcard)
        and arguments[0].bound_kind is None
    )


class Imm006(JdkLookupMixin, base.NodeRule):
    """JAV-IMM-006: no field, component or parameter is an Optional."""

    rule_id = "JAV-IMM-006"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (
        tree_decls.FieldDecl,
        tree_decls.MethodDecl,
        tree_decls.ConstructorDecl,
        tree_decls.RecordDecl,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        detail = "a field, record component or parameter has an Optional type"
        found = []
        for declared in _declared_types(node):
            written = class_type_of(declared)
            if (
                written is not None
                and not _is_open_optional(written, tokens)
                and self.is_jdk_type(written, _OPTIONALS, source.parsed)
            ):
                token = tokens[written.segments[0].name]
                found.append(base.at_token(source, token, detail))
        return base.report(found)


RULES: tuple[type[base.Rule], ...] = (Imm005, Imm006)
