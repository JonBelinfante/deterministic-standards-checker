# python-kind: library
"""The rules for files of kind test.

TEST-001 is reported at the `@` of an annotation named `Disabled` or
`Ignore` (judged by the last part of its name) that has no string
literal with a character that is not white space as its one argument.
TEST-002 is reported at the first token of a call of `Thread.sleep`,
where `Thread` is the JDK type. Nothing is resolved beyond the
Definitions of the standard. The details name the shape and never print
a value of the file.
"""

__all__ = ["RULES", "Test001", "Test002"]

from collections.abc import Sequence
from typing import cast
from typing import override

from javacheck import jdk
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import (
    escapes,
    tree_base,
    tree_decls,
    tree_exprs,
    tree_types,
)

_SECOND_LAST = -2

_SKIPPED = ("Disabled", "Ignore")
_WHITE = " \t\f\n\r"
_SPACE_ESCAPES = ("t", "n", "r", "f", "s", "\n", "\r")
_LINE_ENDS = ("\n", "\r")
_STRINGS = ("string", "textblock")
_THREAD = "Thread"
_SLEEP = "sleep"


def _is_blank(raw: str) -> bool:
    # Say whether the value of a literal's content is white space only.
    #
    # A backslash with `t`, `n`, `r`, `f` or `s`, or with a line end,
    # makes white space; any other character, or any other escape, does
    # not.
    index = 0
    while index < len(raw):
        char = raw[index]
        if char == "\\":
            if raw[index + 1 : index + 2] not in _SPACE_ESCAPES:
                return False
            index += 1
        elif char not in _WHITE:
            return False
        index += 1
    return True


def _content(token_text: str, kind: str) -> str:
    # Give the text between the quotes of a string or a text block.
    translated = escapes.translate(token_text).text
    if kind != "textblock":
        return translated[1:-1]
    body = translated[3:-3]
    line_end = min(
        (body.find(mark) for mark in _LINE_ENDS if mark in body), default=0
    )
    return body[line_end:]


def _is_reason(
    argument: tree_types.AnnotationArgument, texts: Sequence[str]
) -> bool:
    # Say whether an argument is a string with a visible character.
    value = argument.value
    if not isinstance(value, tree_exprs.Literal) or value.kind not in _STRINGS:
        return False
    return not _is_blank(_content(texts[value.first], value.kind))


def _has_reason(
    annotation: tree_types.Annotation, texts: Sequence[str]
) -> bool:
    # Say whether any argument is a string with a visible character.
    return any(
        _is_reason(argument, texts) for argument in annotation.arguments
    )


class Test001(base.NodeRule):
    """JAV-TEST-001: an `@Disabled` or `@Ignore` carries a reason."""

    rule_id = "JAV-TEST-001"
    profiles = (base.TEST,)
    node_types = (tree_types.Annotation,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        annotation = cast(tree_types.Annotation, node)
        texts = [token.text for token in source.parsed.tokens]
        if texts[annotation.name.parts[-1]] not in _SKIPPED:
            return base.report(())
        if _has_reason(annotation, texts):
            return base.report(())
        detail = "an annotation that skips a test has no reason"
        return base.report((base.at_node(source, annotation, detail),))


def _call_path(
    chain: tree_exprs.MemberChain, texts: Sequence[str]
) -> list[str]:
    # Give the names before the first call of a chain, then its name.
    root = chain.root
    if not isinstance(root, tree_exprs.NameExpression):
        return []
    parts = [texts[root.name]]
    for link in chain.links:
        if not isinstance(link, (tree_exprs.FieldLink, tree_exprs.CallLink)):
            return []
        parts.append(texts[link.name])
        if isinstance(link, tree_exprs.CallLink):
            return parts
    return []


class Test002(base.NodeRule):
    """JAV-TEST-002: no call of `Thread.sleep`."""

    rule_id = "JAV-TEST-002"
    profiles = (base.TEST,)
    node_types = (tree_exprs.MemberChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        texts = [token.text for token in source.parsed.tokens]
        path = _call_path(cast(tree_exprs.MemberChain, node), texts)
        if (
            len(path) < 2
            or path[-1] != _SLEEP
            or path[_SECOND_LAST] != _THREAD
        ):
            return base.report(())
        unit = source.parsed.unit
        unit = cast(tree_decls.CompilationUnit, unit)
        owner = path[:-1]
        if len(owner) > 1:
            same = jdk.is_qualified_jdk_name(owner, jdk.JAVA_LANG)
        else:
            same = jdk.JdkNames(unit, texts).is_jdk_name(
                _THREAD, jdk.JAVA_LANG
            )
        if not same:
            return base.report(())
        detail = "a test calls Thread.sleep"
        return base.report((base.at_node(source, node, detail),))


RULES: tuple[type[base.Rule], ...] = (Test001, Test002)
