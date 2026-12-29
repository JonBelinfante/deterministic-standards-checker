# python-kind: library
"""Two rules about the members and the contract of a class.

CLS-007 finds a `private` field or method that nothing in the file
uses, at the name token of the member. A use is an identifier of the
name that is not the name of any field or method declaration and is not
inside the declaration of the member itself (or of one of its
overloads), so a member that only calls itself is unused. The members
of a type, of an anonymous class and of the body of an enum constant
are all judged. CLS-008 finds a class that names `Serializable` in its
own `implements` clause and has no field `static final long
serialVersionUID`, at the name token of the class. Both are judged in a
file of every kind.
"""

__all__ = ["Cls007", "Cls008", "RULES"]

from collections.abc import Iterator, Sequence
from typing import override

from javacheck import jdk, nodes
from javacheck.publicity import modifier_words
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_exprs, tree_types
from javacheck.syntax.tokens import Token

_SERIALISATION_METHODS = frozenset(
    {
        "readObject",
        "readObjectNoData",
        "readResolve",
        "writeObject",
        "writeReplace",
    }
)
_UID = "serialVersionUID"
_SERIALIZABLE = "Serializable"
_SERIALIZABLE_FULL = ("java", "io", _SERIALIZABLE)
type _Span = tuple[int, int]
type _Candidate = tuple[int, str, tuple[_Span, ...]]


def _is_judged(
    modifiers: tree_types.Modifiers | None, tokens: Sequence[Token]
) -> bool:
    # Say whether a member is private and has no annotation.
    if modifiers is not None and modifiers.annotations:
        return False
    return "private" in modifier_words(modifiers, tokens)


def _body_of(owner: tree_base.Node) -> tuple[tree_base.Node, ...]:
    # Give the members of a type, an anonymous class or an enum
    # constant.
    if isinstance(owner, tree_exprs.ClassCreation):
        return owner.body or ()
    if isinstance(owner, tree_decls.EnumConstant):
        return owner.members or ()
    return owner.members


def _field_candidates(
    member: tree_decls.FieldDecl, tokens: Sequence[Token]
) -> Iterator[_Candidate]:
    # Give each judged declarator of a field, with its own span.
    if not _is_judged(member.modifiers, tokens):
        return
    for declarator in member.declarators:
        text = tokens[declarator.name].text
        if text != _UID:
            yield declarator.name, text, ((declarator.first, declarator.last),)


def _method_candidates(
    body: tuple[tree_base.Node, ...], tokens: Sequence[Token]
) -> Iterator[_Candidate]:
    # Give each judged method name once, with the spans of its
    # overloads.
    groups: dict[str, list[tree_decls.MethodDecl]] = {}
    for member in body:
        if not isinstance(member, tree_decls.MethodDecl):
            continue
        text = tokens[member.name].text
        if text in _SERIALISATION_METHODS:
            continue
        if _is_judged(member.modifiers, tokens):
            groups.setdefault(text, []).append(member)
    for text, group in groups.items():
        spans = tuple((item.first, item.last) for item in group)
        yield group[0].name, text, spans


def _candidates(
    unit: tree_decls.CompilationUnit, tokens: Sequence[Token]
) -> Iterator[_Candidate]:
    # Give each private member to judge, in every kind of body.
    owners = (
        tree_decls.TypeDecl,
        tree_exprs.ClassCreation,
        tree_decls.EnumConstant,
    )
    for found in nodes.below(unit):
        if not isinstance(found, owners):
            continue
        body = _body_of(found)
        for member in body:
            if isinstance(member, tree_decls.FieldDecl):
                yield from _field_candidates(member, tokens)
        yield from _method_candidates(body, tokens)


def _declared_names(unit: tree_decls.CompilationUnit) -> set[int]:
    # Give the name tokens of every field and method in the file.
    found: set[int] = set()
    for item in nodes.below(unit):
        if isinstance(item, tree_decls.MethodDecl):
            found.add(item.name)
        elif isinstance(item, tree_decls.FieldDecl):
            found.update(declarator.name for declarator in item.declarators)
    return found


def _uses(tokens: Sequence[Token], declared: set[int]) -> dict[str, list[int]]:
    # Give the identifier tokens of each name that are not declarations.
    found: dict[str, list[int]] = {}
    for index, item in enumerate(tokens):
        if item.kind == "ident" and index not in declared:
            name = item.text
            found.setdefault(name, []).append(index)
    return found


def _is_used(at: Sequence[int], spans: tuple[_Span, ...]) -> bool:
    # Say whether a name appears outside the spans of its own
    # declarations.
    return any(
        not any(low <= index <= high for low, high in spans) for index in at
    )


class Cls007(base.TreeRule):
    """JAV-CLS-007: a private field or method is used in the file."""

    rule_id = "JAV-CLS-007"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        uses = _uses(tokens, _declared_names(unit))
        findings = [
            base.at_token(
                source, tokens[index], "this private member is never used"
            )
            for index, name, spans in _candidates(unit, tokens)
            if not _is_used(uses.get(name, ()), spans)
        ]
        findings.sort(key=lambda item: (item.line, item.column))
        return base.report(findings)


def _names_serializable(
    kind: tree_types.ClassType, names: jdk.JdkNames, tokens: Sequence[Token]
) -> bool:
    # Say whether a type in `implements` is the JDK `Serializable`.
    written = tuple(tokens[part.name].text for part in kind.segments)
    if written == _SERIALIZABLE_FULL:
        return True
    return written == (_SERIALIZABLE,) and names.is_jdk_name(
        _SERIALIZABLE, "java.io"
    )


def _is_uid(member: tree_base.Node, tokens: Sequence[Token]) -> bool:
    # Say whether a member is the field `static final long
    # serialVersionUID`.
    if not isinstance(member, tree_decls.FieldDecl):
        return False
    if not {"static", "final"} <= modifier_words(member.modifiers, tokens):
        return False
    is_long = isinstance(member.type, tree_types.PrimitiveType) and (
        tokens[member.type.name].text == "long"
    )
    if not is_long:
        return False
    return any(
        tokens[item.name].text == _UID and not item.dimensions
        for item in member.declarators
    )


class Cls008(base.TypeRule):
    """JAV-CLS-008: a serialisable class declares `serialVersionUID`."""

    rule_id = "JAV-CLS-008"

    @override
    def check_type(
        self,
        declaration: tree_decls.TypeDecl,
        enclosing: tuple[tree_decls.TypeDecl, ...],
        source: Source,
    ) -> base.Outcome:
        if not isinstance(declaration, tree_decls.ClassDecl):
            return base.Outcome()
        tokens = source.parsed.tokens
        names = jdk.JdkNames(
            source.parsed.unit, [item.text for item in tokens]
        )
        if not any(
            _names_serializable(item, names, tokens)
            for item in declaration.implements
            if isinstance(item, tree_types.ClassType)
        ):
            return base.report(())
        if any(_is_uid(item, tokens) for item in declaration.members):
            return base.report(())
        return base.report(
            (
                base.at_token(
                    source,
                    tokens[declaration.name],
                    "this serialisable class has no serialVersionUID",
                ),
            )
        )


RULES: tuple[type[base.Rule], ...] = (Cls007, Cls008)
