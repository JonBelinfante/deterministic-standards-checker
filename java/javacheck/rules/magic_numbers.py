# python-kind: library
"""The rule about a number written in code: it is named or it is plain.

A finding is at the literal, or at the `-` of a negative one. Whether a
literal is allowed depends on where it stands: the parents of a literal
say whether it is in an initialiser, an annotation, a subscript, a case
label, an operand of a bit operator or a constant of an enum.
"""

__all__ = ["Num001", "RULES"]

from typing import override

from javacheck import literals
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

PLAIN_VALUES = frozenset({-1, 0, 1, 2})
_BIT_CHAINS = (
    tree_exprs.BitAndChain,
    tree_exprs.BitOrChain,
    tree_exprs.BitXorChain,
    tree_exprs.ShiftChain,
)
_BIT_ASSIGNMENTS = frozenset({"&=", "|=", "^=", "<<=", ">>=", ">>>="})
_MEMBERS = (
    tree_decls.MethodDecl,
    tree_decls.ConstructorDecl,
    tree_decls.CompactConstructorDecl,
    tree_decls.Initializer,
)
_INTERFACES = (tree_decls.InterfaceDecl, tree_decls.AnnotationTypeDecl)


def _text_of(literal: tree_exprs.Literal, source: Source) -> str:
    return source.parsed.tokens[literal.first].text


def _value(
    literal: tree_exprs.Literal, text: str, *, negative: bool
) -> int | None:
    # The whole value of a literal with its sign, or None.
    found = (
        literals.integral_value(text)
        if literal.kind == "float"
        else literals.whole_value(text)
    )
    if found is None:
        return None
    return -found if negative else found


def _is_hexadecimal_or_binary(text: str) -> bool:
    return text[:2] in ("0x", "0X", "0b", "0B")


def _holds(
    items: tuple[tree_base.Node, ...] | None, unit: tree_base.Node
) -> bool:
    return any(item is unit for item in items or ())


def _is_operand(
    unit: tree_base.Node, parent: tree_base.Node, source: Source
) -> bool:
    # Say whether the unit is a direct operand of a bit operator.
    if isinstance(parent, _BIT_CHAINS):
        return _holds(parent.operands, unit)
    if isinstance(parent, tree_exprs.Assignment):
        operator = source.parsed.tokens[parent.operator].text
        return parent.value is unit and operator in _BIT_ASSIGNMENTS
    return False


def _is_whole(unit: tree_base.Node, parent: tree_base.Node) -> bool:
    # Say whether the unit is the whole subscript, label or argument.
    if isinstance(parent, tree_exprs.IndexLink):
        return parent.index is unit
    if isinstance(parent, tree_stmts.SwitchCase):
        return _holds(parent.labels, unit)
    if isinstance(parent, tree_decls.EnumConstant):
        return _holds(parent.arguments, unit)
    return False


def _is_final(modifiers: tree_types.Modifiers | None, source: Source) -> bool:
    return "final" in modifier_words(modifiers, source.parsed.tokens)


def _field_names_it(
    field: tree_decls.FieldDecl, owner: tree_base.Node, source: Source
) -> bool:
    # Say whether the initialiser of a field may hold a bare number.
    if isinstance(owner, _INTERFACES):
        return True
    words = modifier_words(field.modifiers, source.parsed.tokens)
    return "static" not in words or "final" in words


def _declaration_allows(
    index: int, above: tuple[tree_base.Node, ...], source: Source
) -> bool:
    # Say whether the declarator at an index holds a bare number.
    holder = above[index - 1]
    if isinstance(holder, tree_decls.FieldDecl):
        return _field_names_it(holder, above[index - 2], source)
    return isinstance(holder, tree_stmts.LocalVariableStatement) and _is_final(
        holder.modifiers, source
    )


def _decide(
    above: tuple[tree_base.Node, ...], index: int, source: Source
) -> bool | None:
    # What the node at an index says of a number inside it, if it does.
    found = above[index]
    if isinstance(found, tree_types.Annotation):
        return True
    if isinstance(found, (tree_decls.EnumConstant, *_MEMBERS)):
        return False
    if isinstance(found, tree_types.VariableDeclarator):
        return _declaration_allows(index, above, source)
    return None


def _context_allows(above: tuple[tree_base.Node, ...], source: Source) -> bool:
    # Walk outwards from a literal to the first thing that decides.
    decisions = (
        _decide(above, index, source) for index in reversed(range(len(above)))
    )
    return next((found for found in decisions if found is not None), False)


def _is_negated(
    node: tree_base.Node, parents: tuple[tree_base.Node, ...], source: Source
) -> bool:
    # Say whether a `-` stands directly before the literal.
    parent = parents[-1]
    return (
        isinstance(parent, tree_exprs.PrefixExpression)
        and parent.operand is node
        and source.parsed.tokens[parent.operator].text == "-"
    )


def _is_allowed(
    unit: tree_base.Node,
    above: tuple[tree_base.Node, ...],
    literal: tree_exprs.Literal,
    text: str,
    *,
    negative: bool,
    source: Source,
) -> bool:
    # Say whether the number may stand where it does.
    if _is_hexadecimal_or_binary(text):
        return True
    if _value(literal, text, negative=negative) in PLAIN_VALUES:
        return True
    parent = above[-1]
    return (
        _is_whole(unit, parent)
        or _is_operand(unit, parent, source)
        or _context_allows(above + (unit,), source)
    )


class Num001(base.NodeRule):
    """JAV-NUM-001: a number is named, plain or where it is named."""

    rule_id = "JAV-NUM-001"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_exprs.Literal,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if node.kind not in ("int", "float"):
            return base.Outcome()
        text = _text_of(node, source)
        negative = _is_negated(node, parents, source)
        unit = parents[-1] if negative else node
        above = parents[:-1] if negative else parents
        if _is_allowed(
            unit, above, node, text, negative=negative, source=source
        ):
            return base.report(())
        token = source.parsed.tokens[unit.first]
        return base.report(
            (base.at_token(source, token, "this number has no name"),)
        )


RULES: tuple[type[base.Rule], ...] = (Num001,)
