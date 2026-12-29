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
from javacheck.syntax import tree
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
_NOT_OWN = (tree.Lambda, tree.ClassCreation, tree.LocalClassStatement)


def _own_returns(body: tree.Node) -> Iterator[tree.ReturnStatement]:
    # The `return` statements of a method itself, in order.
    #
    # A lambda, an anonymous class and a local class hold returns of
    # their
    # own, which are not the method's.
    pending = [body]
    while pending:
        node = pending.pop()
        if isinstance(node, tree.ReturnStatement):
            yield node
        elif not isinstance(node, _NOT_OWN):
            pending.extend(reversed(tree.child_nodes(node)))


def _direct_field(value: tree.Node | None) -> tuple[int, bool] | None:
    # The name token of a bare `field` or `this.field`, and whether
    # bare.
    if isinstance(value, tree.NameExpression):
        return value.name, True
    if isinstance(value, tree.MemberChain) and isinstance(
        value.root, tree.ThisExpression
    ):
        link = value.links[0]
        if len(value.links) == 1 and isinstance(link, tree.FieldLink):
            return link.name, False
    return None


def _is_bracketed(statement: tree.ReturnStatement) -> bool:
    # Say whether the returned value is in brackets, which the tree
    # drops.
    value = cast(tree.Node, statement.value)
    return value.first != statement.first + 1


def _local_names(
    method: tree.MethodDecl, tokens: Sequence[Token]
) -> frozenset[str]:
    # The names of the parameters and variables a method declares.
    found = {tokens[parameter.name].text for parameter in method.parameters}
    for node in nodes.below(method):
        if isinstance(node, tree.LocalVariableStatement):
            found.update(tokens[item.name].text for item in node.declarators)
        elif isinstance(
            node, (tree.Parameter, tree.TypePattern, tree.ForEachStatement)
        ):
            found.add(tokens[node.name].text)
        elif isinstance(node, tree.CatchClause):
            found.add(tokens[node.name].text)
    return frozenset(found)


def _dotted(value: tree.MemberChain, tokens: Sequence[Token]) -> str:
    # The qualifier of the last call of a chain, as written.
    if not isinstance(value.root, tree.NameExpression):
        return ""
    parts = [tokens[value.root.name].text]
    for link in value.links[:-1]:
        if not isinstance(link, tree.FieldLink):
            return ""
        parts.append(tokens[link.name].text)
    return ".".join(parts)


def _is_factory(
    value: tree.MemberChain, name: str, tokens: Sequence[Token]
) -> bool:
    qualifier = _dotted(value, tokens)
    simple = qualifier.removeprefix("java.util.")
    return name in _FACTORIES.get(simple, ())


def _is_exempt(value: tree.Node | None, tokens: Sequence[Token]) -> bool:
    # Say whether a value is a fixed collection or a copy or a view.
    if isinstance(value, tree.UnqualifiedCall):
        return tokens[value.name].text.startswith(_PREFIXES)
    if not isinstance(value, tree.MemberChain):
        return False
    last = value.links[-1]
    if not isinstance(last, tree.CallLink):
        return False
    name = tokens[last.name].text
    return name.startswith(_PREFIXES) or _is_factory(value, name, tokens)


def _set_in(
    member: tree.ConstructorDecl, tokens: Sequence[Token]
) -> Iterator[tuple[str, tree.Node]]:
    # Each name a constructor sets with `=` as `name` or `this.name`.
    shadowed = {tokens[parameter.name].text for parameter in member.parameters}
    for node in nodes.below(member.body):
        if (
            not isinstance(node, tree.Assignment)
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
    decl: tree.TypeDecl, tokens: Sequence[Token]
) -> Iterator[tuple[str, tree.Node]]:
    # Each name the constructors of a type set, with the value.
    for member in decl.members:
        if isinstance(member, tree.ConstructorDecl):
            yield from _set_in(member, tokens)


def _fixed_fields(
    decl: tree.TypeDecl, tokens: Sequence[Token]
) -> frozenset[str]:
    # The fields whose every start value is a fixed collection or a
    # copy.
    values: dict[str, list[tree.Node | None]] = {}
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
    node_types = (tree.TypeDecl,)

    def _returns_collection(
        self, method: tree.MethodDecl, source: Source
    ) -> bool:
        declared = method.return_type
        if not isinstance(declared, tree.ClassType):
            return False
        return self.is_jdk_type(declared, _RETURNED, source.parsed)

    def _returned_fields(
        self,
        method: tree.MethodDecl,
        fields: frozenset[str],
        tokens: Sequence[Token],
    ) -> Iterator[tree.ReturnStatement]:
        body = cast(tree.Node, method.body)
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
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        decl = cast(tree.TypeDecl, node)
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


def _declared_types(node: tree.Node) -> Iterator[tree.Node | None]:
    # The types of what a declaration declares: a field, parameters.
    if isinstance(node, tree.FieldDecl):
        yield node.type
    elif isinstance(node, tree.RecordDecl):
        yield from (part.type for part in node.components)
    elif isinstance(node, (tree.MethodDecl, tree.ConstructorDecl)):
        yield from (part.type for part in node.parameters)


class Imm006(JdkLookupMixin, base.NodeRule):
    """JAV-IMM-006: no field, component or parameter is an Optional."""

    rule_id = "JAV-IMM-006"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (
        tree.FieldDecl,
        tree.MethodDecl,
        tree.ConstructorDecl,
        tree.RecordDecl,
    )

    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        detail = "a field, record component or parameter has an Optional type"
        found = []
        for declared in _declared_types(node):
            written = class_type_of(declared)
            if written is not None and self.is_jdk_type(
                written, _OPTIONALS, source.parsed
            ):
                token = tokens[written.segments[0].name]
                found.append(base.at_token(source, token, detail))
        return base.report(found)


RULES: tuple[type[base.Rule], ...] = (Imm005, Imm006)
