# python-kind: library
"""The rules about the size, the names and the contracts of classes.

CLS-001 and CLS-002 count the methods and the fields of a class against
the two limits in force, CLS-004 judges the name of a type, CLS-005
judges the pair of `equals` and `hashCode`, and CLS-006 judges
`@Override`. A finding of CLS-001, CLS-002 and CLS-004 is at the name
token of the type; one of CLS-005 and CLS-006 is at the name token
of the method. There is no CLS-003 in the standard.
"""

__all__ = ["Cls001", "Cls002", "Cls004", "Cls005", "Cls006", "RULES"]

from collections.abc import Iterator, Sequence
from typing import override

from javacheck import members, nodes
from javacheck.publicity import has_annotation, modifier_words
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import ascii as ascii_sets
from javacheck.syntax import tree_base, tree_decls, tree_exprs, tree_types
from javacheck.syntax.tokens import Token

_OBJECT = "Object"

_BAD_LAST_WORDS = frozenset({"Util", "Utils", "Helper", "Helpers", "Misc"})
_WORD_ENDS = ascii_sets.UPPER | ascii_sets.DIGITS | frozenset("_")
_OBJECT_NAMES = ((_OBJECT,), ("java", "lang", _OBJECT))
_OVERRIDE_NAMES = ("Override", "java.lang.Override")
_COUNTED_TYPES = (
    tree_decls.ClassDecl,
    tree_decls.EnumDecl,
    tree_decls.RecordDecl,
)
_BODY_OWNERS = (
    tree_decls.TypeDecl,
    tree_exprs.ClassCreation,
    tree_decls.EnumConstant,
)
_EXEMPT_WORDS = frozenset({"private", "static"})
type _Signature = tuple[str, tuple[object, ...]]
_OBJECT_SIGNATURES = frozenset(
    {("equals", ((_OBJECT, 0),)), ("hashCode", ()), ("toString", ())}
)


def _is_override(
    modifiers: tree_types.Modifiers | None, tokens: Sequence[Token]
) -> bool:
    # Say whether a declaration carries `@Override`.
    return any(
        has_annotation(modifiers, tokens, name) for name in _OVERRIDE_NAMES
    )


def _at_name(source: Source, name: int, detail: str) -> base.Finding:
    # Make a finding at an identifier token.
    return base.at_token(source, source.parsed.tokens[name], detail)


def _counts(method: tree_decls.MethodDecl, tokens: Sequence[Token]) -> bool:
    # Say whether a method is counted by CLS-001.
    if _is_override(method.modifiers, tokens):
        return False
    return not members.is_bean_accessor(method, tokens)


class Cls001(base.NodeRule):
    """JAV-CLS-001: a class has at most 15 method names."""

    rule_id = "JAV-CLS-001"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.TypeDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not isinstance(node, _COUNTED_TYPES):
            return base.Outcome()
        tokens = source.parsed.tokens
        counted = {
            name
            for name, group in members.methods_by_name(node, tokens).items()
            if any(_counts(method, tokens) for method in group)
        }
        if len(counted) <= self.limits.max_class_methods:
            return base.report(())
        return base.report(
            (_at_name(source, node.name, "this class has too many methods"),)
        )


class Cls002(base.NodeRule):
    """JAV-CLS-002: a class has at most 10 instance fields."""

    rule_id = "JAV-CLS-002"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.ClassDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        fields = members.instance_fields(node, source.parsed.tokens)
        if len(fields) <= self.limits.max_class_fields:
            return base.report(())
        return base.report(
            (_at_name(source, node.name, "this class has too many fields"),)
        )


def _last_word(name: str) -> str:
    # Give the last word of a type name: it starts at a capital.
    #
    # A word ends at the next capital, digit or underscore. A name with
    # no capital has no word, and the answer is empty.
    start = -1
    for index, char in enumerate(name):
        if char in ascii_sets.UPPER:
            start = index
    if start < 0:
        return ""
    end = start + 1
    while end < len(name) and name[end] not in _WORD_ENDS:
        end += 1
    return name[start:end]


class Cls004(base.NodeRule):
    """JAV-CLS-004: no type has a last word of Util, Helper or Misc."""

    rule_id = "JAV-CLS-004"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.TypeDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        text = source.parsed.tokens[node.name].text
        if _last_word(text) not in _BAD_LAST_WORDS:
            return base.report(())
        return base.report(
            (_at_name(source, node.name, "this type is named for no job"),)
        )


def _is_object(
    parameter: tree_types.Parameter, tokens: Sequence[Token]
) -> bool:
    # Say whether a parameter is one `Object`.
    kind = parameter.type
    if parameter.is_varargs or parameter.dimensions:
        return False
    if not isinstance(kind, tree_types.ClassType):
        return False
    written = tuple(tokens[part.name].text for part in kind.segments)
    return written in _OBJECT_NAMES


def _is_equals(method: tree_decls.MethodDecl, tokens: Sequence[Token]) -> bool:
    # Say whether a method is `equals(Object)`.
    return (
        tokens[method.name].text == "equals"
        and len(method.parameters) == 1
        and _is_object(method.parameters[0], tokens)
    )


def _is_hash_code(
    method: tree_decls.MethodDecl, tokens: Sequence[Token]
) -> bool:
    # Say whether a method is `hashCode()` by name and parameters.
    return tokens[method.name].text == "hashCode" and not method.parameters


def _body_of(node: tree_base.Node) -> tuple[tree_base.Node, ...]:
    # Give the members of a type or of an anonymous body.
    if isinstance(node, tree_exprs.ClassCreation):
        return node.body or ()
    if isinstance(node, tree_decls.EnumConstant):
        return node.members or ()
    return node.members


def _methods_in(
    body: tuple[tree_base.Node, ...],
) -> list[tree_decls.MethodDecl]:
    # Give the methods among the members of a body.
    return [item for item in body if isinstance(item, tree_decls.MethodDecl)]


def _lonely(
    body: tuple[tree_base.Node, ...], tokens: Sequence[Token]
) -> list[tree_decls.MethodDecl]:
    # Give the `equals` or `hashCode` methods with no pair.
    declared = _methods_in(body)
    equals = [item for item in declared if _is_equals(item, tokens)]
    hashes = [item for item in declared if _is_hash_code(item, tokens)]
    if equals and hashes:
        return []
    return equals + hashes


class Cls005(base.NodeRule):
    """JAV-CLS-005: `equals(Object)` and `hashCode()` come together."""

    rule_id = "JAV-CLS-005"
    node_types = _BODY_OWNERS

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if isinstance(
            node, (tree_decls.InterfaceDecl, tree_decls.AnnotationTypeDecl)
        ):
            return base.Outcome()
        return base.report(
            _at_name(source, item.name, "this method has no pair")
            for item in _lonely(_body_of(node), source.parsed.tokens)
        )


def _type_key(
    node: tree_base.Node, tokens: Sequence[Token]
) -> tuple[object, ...]:
    # Give a type as written, by simple name, for a comparison.
    if isinstance(node, tree_types.ClassType):
        return (tokens[node.segments[-1].name].text,)
    return (tokens[node.name].text,)


def _parameter_key(
    item: tree_types.Parameter, tokens: Sequence[Token]
) -> tuple[object, ...]:
    # Give a parameter as its type and its pairs of brackets.
    extra = item.dimensions + (1 if item.is_varargs else 0)
    kind = item.type
    if isinstance(kind, tree_types.ArrayType):
        return (*_type_key(kind.element, tokens), kind.dimensions + extra)
    return (*_type_key(kind, tokens), extra)


def _signature(
    method: tree_decls.MethodDecl, tokens: Sequence[Token]
) -> _Signature:
    # Give the name and the parameter types of a method.
    kinds = tuple(_parameter_key(item, tokens) for item in method.parameters)
    return tokens[method.name].text, kinds


def _exempt(method: tree_decls.MethodDecl, tokens: Sequence[Token]) -> bool:
    # Say whether a method is private or static.
    return bool(_EXEMPT_WORDS & modifier_words(method.modifiers, tokens))


def _supertype_nodes(owner: tree_base.Node) -> list[tree_base.Node | None]:
    # Give the type nodes a body extends or implements.
    supertypes: list[tree_base.Node | None] = []
    match owner:
        case tree_exprs.ClassCreation():
            supertypes = [owner.type]
        case tree_decls.ClassDecl():
            supertypes = [owner.extends, *owner.implements]
        case tree_decls.InterfaceDecl():
            supertypes = list(owner.extends)
        case tree_decls.EnumDecl() | tree_decls.RecordDecl():
            supertypes = list(owner.implements)
        case _:
            pass
    return supertypes


def _supertype_names(
    owner: tree_base.Node, tokens: Sequence[Token]
) -> list[str]:
    # Give the simple names of the types a body extends.
    return [
        tokens[item.segments[-1].name].text
        for item in _supertype_nodes(owner)
        if isinstance(item, tree_types.ClassType)
    ]


def _inherited(
    owner: tree_base.Node,
    declared: dict[str, list[tree_decls.TypeDecl]],
    tokens: Sequence[Token],
) -> set[_Signature]:
    # Give the signatures of the methods of the same-file supertypes.
    #
    # Supertypes of supertypes are followed, each type once.
    signatures: set[_Signature] = set()
    seen: set[int] = set()
    pending = _supertype_names(owner, tokens)
    while pending:
        for found in declared.get(pending.pop(), ()):
            if found is owner or id(found) in seen:
                continue
            seen.add(id(found))
            pending.extend(_supertype_names(found, tokens))
            signatures.update(
                _signature(item, tokens)
                for item in found.members
                if isinstance(item, tree_decls.MethodDecl)
                and not _exempt(item, tokens)
            )
    return signatures


def _bodies(unit: tree_decls.CompilationUnit) -> Iterator[tree_base.Node]:
    # Give each class, enum, record and anonymous body.
    kinds = (
        *_COUNTED_TYPES,
        tree_exprs.ClassCreation,
        tree_decls.EnumConstant,
    )
    for found in nodes.below(unit):
        if isinstance(found, kinds):
            yield found


def _missing(
    owner: tree_base.Node,
    declared: dict[str, list[tree_decls.TypeDecl]],
    source: Source,
) -> Iterator[base.Finding]:
    # Give a finding for each method that lacks `@Override`.
    tokens = source.parsed.tokens
    overridable = _OBJECT_SIGNATURES | _inherited(owner, declared, tokens)
    for method in _body_of(owner):
        if not isinstance(method, tree_decls.MethodDecl):
            continue
        if _exempt(method, tokens) or _is_override(method.modifiers, tokens):
            continue
        if _signature(method, tokens) in overridable:
            yield _at_name(
                source,
                method.name,
                "this method overrides but has no @Override",
            )


class Cls006(base.TreeRule):
    """JAV-CLS-006: a method that overrides carries `@Override`."""

    rule_id = "JAV-CLS-006"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        declared: dict[str, list[tree_decls.TypeDecl]] = {}
        for found in nodes.below(unit):
            if isinstance(found, tree_decls.TypeDecl):
                name = tokens[found.name].text
                declared.setdefault(name, []).append(found)
        findings: list[base.Finding] = []
        for owner in _bodies(unit):
            findings.extend(_missing(owner, declared, source))
        findings.sort(key=lambda item: (item.line, item.column))
        return base.report(findings)


RULES: tuple[type[base.Rule], ...] = (Cls001, Cls002, Cls004, Cls005, Cls006)
