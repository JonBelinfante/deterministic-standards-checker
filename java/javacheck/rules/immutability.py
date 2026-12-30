# python-kind: library
"""The rules on how fields are declared: final, public, static.

IMM-001 to IMM-004 judge the fields of a type and report at the name
token of each field. Implicit modifiers count (Java decision Q178): a
field of an interface or an annotation type is `static final`, and
`public` too.
"""

__all__ = ["Imm001", "Imm002", "Imm003", "Imm004", "RULES"]

from collections.abc import Iterator, Sequence
from typing import cast, override

from javacheck import members, nodes
from javacheck.jdktypes import JdkLookupMixin
from javacheck.publicity import modifier_words
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_exprs, tree_types
from javacheck.syntax.tokens import Token

_STATIC = "static"
_FINAL = "final"

_CONSTANTS = (tree_decls.InterfaceDecl, tree_decls.AnnotationTypeDecl)
_STEPS = frozenset(("++", "--"))
_STARTS = (
    tree_decls.ConstructorDecl,
    tree_decls.CompactConstructorDecl,
    tree_decls.Initializer,
    tree_decls.FieldDecl,
)
_COLLECTIONS = frozenset(
    (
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


def _declared(
    node: tree_base.Node, source: Source
) -> Iterator[
    tuple[tree_decls.FieldDecl, tree_types.VariableDeclarator, frozenset[str]]
]:
    # Each field of a type with the modifier words it has by the
    # language.
    decl = cast(tree_decls.TypeDecl, node)
    tokens = source.parsed.tokens
    held = isinstance(decl, _CONSTANTS)
    for field, declarator in members.declared_fields(decl):
        words = modifier_words(field.modifiers, tokens)
        if held:
            words = words | {"public", _STATIC, _FINAL}
        yield field, declarator, words


def _has_annotation(field: tree_decls.FieldDecl) -> bool:
    return field.modifiers is not None and bool(field.modifiers.annotations)


def _at_name(
    source: Source, declarator: tree_types.VariableDeclarator, detail: str
) -> base.Finding:
    return base.at_token(source, source.parsed.tokens[declarator.name], detail)


def _target_name(target: tree_base.Node) -> int | None:
    # The token of the name that an assignment or a step changes.
    if isinstance(target, tree_exprs.NameExpression):
        return target.name
    if isinstance(target, tree_exprs.MemberChain):
        link = target.links[-1]
        return link.name if isinstance(link, tree_exprs.FieldLink) else None
    return None


def _changed(node: tree_base.Node, tokens: Sequence[Token]) -> int | None:
    # The token of the name that a node assigns or steps, if it does.
    if isinstance(node, tree_exprs.Assignment):
        return _target_name(node.target)
    if isinstance(node, tree_exprs.PostfixExpression):
        return _target_name(node.operand)
    if isinstance(node, tree_exprs.PrefixExpression):
        stepped = tokens[node.operator].text in _STEPS
        return _target_name(node.operand) if stepped else None
    return None


def _context(parents: tuple[tree_base.Node, ...]) -> tuple[bool, int]:
    # Say whether a node is in construction, and which type owns it.
    construction = None
    owner = 0
    for parent in reversed(parents):
        if construction is None:
            if isinstance(parent, tree_decls.MethodDecl):
                construction = False
            elif isinstance(parent, _STARTS):
                construction = True
        if isinstance(parent, tree_decls.TypeDecl):
            owner = id(parent)
            break
    return bool(construction), owner


type _Changes = tuple[frozenset[str], dict[int, set[str]]]


def _changes(source: Source) -> _Changes:
    # The names changed outside construction, and those changed inside.
    #
    # The second is by owning type.
    unit = source.parsed.unit
    tokens = source.parsed.tokens
    unit = cast(tree_decls.CompilationUnit, unit)
    elsewhere: set[str] = set()
    inside: dict[int, set[str]] = {}
    for node, parents in nodes.walk(unit):
        name = _changed(node, tokens)
        if name is None:
            continue
        construction, owner = _context(parents)
        if construction:
            inside.setdefault(owner, set()).add(tokens[name].text)
        else:
            elsewhere.add(tokens[name].text)
    return frozenset(elsewhere), inside


class Imm001(base.NodeRule):
    """JAV-IMM-001: a private field set only when built is `final`."""

    rule_id = "JAV-IMM-001"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.TypeDecl,)
    _seen: tuple[Source, _Changes] | None = None

    def _changes(self, source: Source) -> _Changes:
        seen = self._seen
        if seen is None or seen[0] is not source:
            seen = (source, _changes(source))
            self._seen = seen
        return seen[1]

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        elsewhere, inside = self._changes(source)
        set_here = inside.get(id(node), set())
        detail = (
            "a private field that never changes after construction is "
            "not final"
        )
        found = []
        for field, declarator, words in _declared(node, source):
            name = tokens[declarator.name].text
            if not words.issuperset({"private"}) or words & {_STATIC, _FINAL}:
                continue
            if _has_annotation(field) or name in elsewhere:
                continue
            if declarator.initializer is not None or name in set_here:
                found.append(_at_name(source, declarator, detail))
        return base.report(found)


class Imm002(base.NodeRule):
    """JAV-IMM-002: no public field is non-final, unless annotated."""

    rule_id = "JAV-IMM-002"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.TypeDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        detail = "a public field is not final"
        return base.report(
            _at_name(source, declarator, detail)
            for field, declarator, words in _declared(node, source)
            if "public" in words
            and _FINAL not in words
            and not _has_annotation(field)
        )


class Imm003(base.NodeRule):
    """JAV-IMM-003: no static field is non-final."""

    rule_id = "JAV-IMM-003"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.TypeDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        detail = "a static field is not final"
        return base.report(
            _at_name(source, declarator, detail)
            for _, declarator, words in _declared(node, source)
            if _STATIC in words and _FINAL not in words
        )


class Imm004(JdkLookupMixin, base.NodeRule):
    """JAV-IMM-004: a static final field is not a new JDK collection."""

    rule_id = "JAV-IMM-004"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_decls.TypeDecl,)

    def _is_new_collection(
        self, value: tree_base.Node | None, source: Source
    ) -> bool:
        if not isinstance(value, tree_exprs.ClassCreation):
            return False
        if not isinstance(value.type, tree_types.ClassType):
            return False
        return self.is_jdk_type(value.type, _COLLECTIONS, source.parsed)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        detail = "a static final field starts as a new JDK collection"
        return base.report(
            _at_name(source, declarator, detail)
            for _, declarator, words in _declared(node, source)
            if words >= {_STATIC, _FINAL}
            and self._is_new_collection(declarator.initializer, source)
        )


RULES: tuple[type[base.Rule], ...] = (Imm001, Imm002, Imm003, Imm004)
