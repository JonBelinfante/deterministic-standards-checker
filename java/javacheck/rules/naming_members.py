# python-kind: library
"""The naming rule of the methods of a type: a verb comes first.

The verbs are the pinned list of `javacheck.standard_verbs`; the first
word of a name is cut by `javacheck.names`, which reads only ASCII (Java
decision 013).
"""

__all__ = ["Name011", "RULES"]

from typing import override

from javacheck import members, names, standard_verbs
from javacheck.publicity import has_annotation
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_types
from javacheck.syntax.tokens import Token

_VERBS = frozenset(standard_verbs.VERBS)
_FREE_WORDS = frozenset(("on", "new"))
_EXEMPT_NAMES = frozenset(
    ("main", "builder", "flatMap", "andThen", "orElse")
)
_BUILDER = "Builder"
_VOID = "void"
_OBJECT_NAMES = ("Object", "java.lang.Object")


def _is_object(declared: tree_base.Node | None, tokens: list[Token]) -> bool:
    # Say whether a type is written as Object or java.lang.Object.
    if not isinstance(declared, tree_types.ClassType):
        return False
    written = ".".join(
        tokens[segment.name].text for segment in declared.segments
    )
    return written in _OBJECT_NAMES


def _is_object_method(
    method: tree_decls.MethodDecl, tokens: list[Token]
) -> bool:
    # Say whether a method is equals(Object), hashCode() or toString().
    name = tokens[method.name].text
    if name == "equals":
        return len(method.parameters) == 1 and _is_object(
            method.parameters[0].type, tokens
        )
    return name in ("hashCode", "toString") and not method.parameters


def _returns_value(method: tree_decls.MethodDecl, tokens: list[Token]) -> bool:
    # Say whether a method has no parameters and a result other than
    # void.
    if method.parameters:
        return False
    result = method.return_type
    return not (
        isinstance(result, tree_types.PrimitiveType)
        and tokens[result.name].text == _VOID
    )


def _is_named_for_member(
    method: tree_decls.MethodDecl,
    owner: tree_decls.TypeDecl | None,
    tokens: list[Token],
) -> bool:
    # Say whether a method is an accessor of a field or a record
    # component.
    if owner is None:
        return False
    return any(found is method for found in members.accessors(owner, tokens))


def _owner_of(
    parents: tuple[tree_base.Node, ...],
) -> tree_decls.TypeDecl | None:
    # The type that declares a method, or None for an anonymous class.
    parent = parents[-1]
    return parent if isinstance(parent, tree_decls.TypeDecl) else None


def _is_exempt_by_name(
    method: tree_decls.MethodDecl, tokens: list[Token]
) -> bool:
    # Say whether the name or the annotations of a method exempt it.
    name = tokens[method.name].text
    if name in _EXEMPT_NAMES or _is_object_method(method, tokens):
        return True
    if names.first_word(name) in _FREE_WORDS:
        return True
    return has_annotation(
        method.modifiers, tokens, "Override"
    ) or has_annotation(method.modifiers, tokens, "java.lang.Override")


def _is_exempt_by_owner(
    method: tree_decls.MethodDecl,
    owner: tree_decls.TypeDecl | None,
    tokens: list[Token],
) -> bool:
    # Say whether the type that holds a method exempts it.
    if isinstance(owner, tree_decls.AnnotationTypeDecl):
        return True
    if owner is not None and tokens[owner.name].text.endswith(_BUILDER):
        return True
    return _is_named_for_member(method, owner, tokens)


class Name011(base.NodeRule):
    """JAV-NAME-011: a method name starts with a listed verb."""

    rule_id = "JAV-NAME-011"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        name = tokens[node.name]
        if _is_exempt_by_name(node, tokens) or _returns_value(node, tokens):
            return base.report(())
        if _is_exempt_by_owner(node, _owner_of(parents), tokens):
            return base.report(())
        if names.first_word(name.text) in _VERBS:
            return base.report(())
        return base.report(
            (
                base.at_token(
                    source, name, "a method name does not start with a verb"
                ),
            )
        )


RULES: tuple[type[base.Rule], ...] = (Name011,)
