# python-kind: library
"""The rules of Javadoc: required, well formed, and attached.

DOC-001 wants a Javadoc comment on each public API declaration (what
is public API is decided by `javacheck.publicity`, and which comment
belongs to which declaration by `javacheck.javadoc`). DOC-002 judges
every Javadoc comment for an empty summary or an empty tag. DOC-003
and DOC-004 judge the `@param` and `@return` tags of the comment of a
method that DOC-001 covers. DOC-005 finds the Javadoc comments that
belong to no declaration. A finding of DOC-001 is at the name token of
the declaration; the others are at the `/**` of the comment. The
details name things and quote no value.
"""

__all__ = [
    "Doc001",
    "Doc002",
    "Doc003",
    "Doc004",
    "Doc005",
    "Doc006",
    "Doc007",
    "RULES",
]

from collections.abc import Iterator
from typing import override

from javacheck import javadoc, nodes, publicity
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax.tokens import Comment
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import (
    CompactConstructorDecl,
    CompilationUnit,
    ConstructorDecl,
    FieldDecl,
    MethodDecl,
    RecordDecl,
    TypeDecl,
)
from javacheck.syntax.tree_stmts import LocalClassStatement

_THROWS = "throws"
_DOT = "."

_OVERRIDE = ("Override", "java.lang.Override")
_TAGS_WITH_WORDS = frozenset(("param", "return", _THROWS))
_METHODS = (MethodDecl, ConstructorDecl, CompactConstructorDecl)
type _Found = tuple[Node, tuple[Node, ...]]
_NO_COMMENT = "A public or protected {} has no Javadoc comment."


def _is_override(node: Node, source: Source) -> bool:
    modifiers = getattr(node, "modifiers", None)
    tokens = source.parsed.tokens
    return any(
        publicity.has_annotation(modifiers, tokens, name) for name in _OVERRIDE
    )


def _public(unit: CompilationUnit, source: Source) -> Iterator[_Found]:
    tokens = source.parsed.tokens
    for found, parents in nodes.walk(unit):
        if publicity.is_public_api(found, parents, tokens):
            yield found, parents


def _at_comment(source: Source, comment: Comment, detail: str) -> base.Finding:
    line, column = source.parsed.decoded.lines.position(comment.start)
    return base.Finding(line, column, detail)


def _name_tokens(node: Node) -> tuple[int, ...]:
    if isinstance(node, FieldDecl):
        return tuple(item.name for item in node.declarators)
    return (getattr(node, "name"),)


def _kind_of(node: Node) -> str:
    if isinstance(node, FieldDecl):
        return "field"
    if isinstance(node, TypeDecl):
        return "type"
    return "method or constructor"


def _name_findings(node: Node, source: Source) -> list[base.Finding]:
    tokens = source.parsed.tokens
    detail = _NO_COMMENT.format(_kind_of(node))
    return [
        base.at_token(source, tokens[index], detail)
        for index in _name_tokens(node)
    ]


def _documented_methods(
    unit: CompilationUnit, source: Source
) -> Iterator[tuple[Node, tuple[Node, ...], Comment]]:
    # The covered methods and constructors that have a comment and are
    # not exempt: not `@Override`, and no `{@inheritDoc}` in it.
    attached = javadoc.attach(unit, source.parsed.comments)
    for found, parents in _public(unit, source):
        comment = attached.comment_of(found)
        if comment is None or not isinstance(found, _METHODS):
            continue
        if _is_override(found, source):
            continue
        if not javadoc.read(comment).inherits:
            yield found, parents, comment


class Doc001(base.TreeRule):
    """JAV-DOC-001: public API has a Javadoc comment."""

    rule_id = "JAV-DOC-001"
    profiles = (base.APPLICATION, base.LIBRARY)

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        attached = javadoc.attach(unit, source.parsed.comments)
        found: list[base.Finding] = []
        judged = False
        for node, _ in _public(unit, source):
            if _is_override(node, source):
                continue
            judged = True
            if attached.comment_of(node) is None:
                found.extend(_name_findings(node, source))
        return base.report(found) if judged else base.Outcome()


def _empty_tag(doc: javadoc.Javadoc) -> bool:
    return any(
        tag.name in _TAGS_WITH_WORDS and not tag.description
        for tag in doc.tags
    )


def _fault_of(doc: javadoc.Javadoc) -> str:
    if not doc.first_sentence:
        return "A Javadoc comment has no summary."
    if _empty_tag(doc):
        return "A Javadoc tag has no description."
    return ""


class Doc002(base.TreeRule):
    """JAV-DOC-002: a comment has a summary and no empty tag."""

    rule_id = "JAV-DOC-002"

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        comments = [
            item for item in source.parsed.comments if item.kind == "javadoc"
        ]
        faults = [(item, _fault_of(javadoc.read(item))) for item in comments]
        return (
            base.report(
                _at_comment(source, item, fault)
                for item, fault in faults
                if fault
            )
            if comments
            else base.Outcome()
        )


def _value_parameters(
    node: Node, parents: tuple[Node, ...], source: Source
) -> list[str]:
    tokens = source.parsed.tokens
    if isinstance(node, CompactConstructorDecl):
        owner = parents[-1]
        items = owner.components if isinstance(owner, RecordDecl) else ()
    else:
        items = getattr(node, "parameters")
    names = [tokens[item.name].text for item in items]
    return [name for name in names if name != "this"]


def _param_names(doc: javadoc.Javadoc) -> list[str]:
    return [
        tag.argument
        for tag in doc.tags
        if tag.name == "param" and not tag.is_type_parameter
    ]


class Doc003(base.TreeRule):
    """JAV-DOC-003: the `@param` tags match the parameters in order."""

    rule_id = "JAV-DOC-003"
    profiles = (base.APPLICATION, base.LIBRARY)

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        found = []
        judged = False
        for node, parents, comment in _documented_methods(unit, source):
            judged = True
            wanted = _value_parameters(node, parents, source)
            if _param_names(javadoc.read(comment)) != wanted:
                found.append(
                    _at_comment(
                        source,
                        comment,
                        "The @param tags do not match the parameters.",
                    )
                )
        return base.report(found) if judged else base.Outcome()


def _returns_value(node: Node, source: Source) -> bool:
    if not isinstance(node, MethodDecl):
        return False
    first = source.parsed.tokens[node.return_type.first].text
    return first != "void" or node.dimensions > 0


def _has_return(doc: javadoc.Javadoc) -> bool:
    return any(tag.name == "return" for tag in (*doc.tags, *doc.inline_tags))


class Doc004(base.TreeRule):
    """JAV-DOC-004: a method that returns a value has `@return`."""

    rule_id = "JAV-DOC-004"
    profiles = (base.APPLICATION, base.LIBRARY)

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        found = []
        judged = False
        for node, _, comment in _documented_methods(unit, source):
            if not _returns_value(node, source):
                continue
            judged = True
            if not _has_return(javadoc.read(comment)):
                found.append(
                    _at_comment(
                        source, comment, "The Javadoc has no @return tag."
                    )
                )
        return base.report(found) if judged else base.Outcome()


def _before_local_class(
    unit: CompilationUnit, attached: javadoc.Attachment
) -> list[Comment]:
    # A local class is not a declaration here: its comment dangles.
    return [
        comment
        for found, parents in nodes.walk(unit)
        if isinstance(found, TypeDecl)
        and isinstance(parents[-1], LocalClassStatement)
        and (comment := attached.comment_of(found)) is not None
    ]


class Doc005(base.TreeRule):
    """JAV-DOC-005: a Javadoc comment is before a declaration."""

    rule_id = "JAV-DOC-005"

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        attached = javadoc.attach(unit, source.parsed.comments)
        loose = sorted(
            (*attached.dangling, *_before_local_class(unit, attached)),
            key=lambda item: item.start,
        )
        return base.report(
            _at_comment(
                source, item, "A Javadoc comment is not before a declaration."
            )
            for item in loose
        )


def _has_author(doc: javadoc.Javadoc) -> bool:
    return any(tag.name == "author" for tag in doc.tags)


class Doc006(base.TreeRule):
    """JAV-DOC-006: no Javadoc comment has an `@author` tag."""

    rule_id = "JAV-DOC-006"

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        comments = [
            item for item in source.parsed.comments if item.kind == "javadoc"
        ]
        return (
            base.report(
                _at_comment(
                    source, item, "A Javadoc comment has an @author tag."
                )
                for item in comments
                if _has_author(javadoc.read(item))
            )
            if comments
            else base.Outcome()
        )


def _thrown_names(node: Node, source: Source) -> list[str]:
    tokens = source.parsed.tokens
    return [
        "".join(
            tokens[index].text for index in range(item.first, item.last + 1)
        )
        for item in getattr(node, "throws", ())
    ]


def _same_type(clause: str, tagged: str) -> bool:
    # A simple name and a qualified one meet at the last segment; two
    # qualified names must be the same.
    if _DOT in clause and _DOT in tagged:
        return clause == tagged
    return clause.rsplit(_DOT, 1)[-1] == tagged.rsplit(_DOT, 1)[-1]


def _tagged_types(doc: javadoc.Javadoc) -> list[str]:
    return [
        tag.argument for tag in doc.tags if tag.name in (_THROWS, "exception")
    ]


def _is_untagged(clause: str, tagged: list[str]) -> bool:
    return not any(_same_type(clause, item) for item in tagged)


class Doc007(base.TreeRule):
    """JAV-DOC-007: each type of a `throws` has a `@throws` tag."""

    rule_id = "JAV-DOC-007"
    profiles = (base.APPLICATION, base.LIBRARY)

    @override
    def check_tree(
        self, unit: CompilationUnit, source: Source
    ) -> base.Outcome:
        found = []
        judged = False
        for node, _, comment in _documented_methods(unit, source):
            thrown = _thrown_names(node, source)
            if not thrown:
                continue
            judged = True
            tagged = _tagged_types(javadoc.read(comment))
            if any(_is_untagged(name, tagged) for name in thrown):
                found.append(
                    _at_comment(
                        source,
                        comment,
                        "The Javadoc has no @throws tag for a type of the "
                        "throws clause.",
                    )
                )
        return base.report(found) if judged else base.Outcome()


RULES: tuple[type[base.Rule], ...] = (
    Doc001,
    Doc002,
    Doc003,
    Doc004,
    Doc005,
    Doc006,
    Doc007,
)
