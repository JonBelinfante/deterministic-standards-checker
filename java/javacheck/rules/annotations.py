# python-kind: library
"""The rules of the annotations: their lines and their short forms.

ANN-001 judges the annotations that stand before the modifiers of a
type, a method or a constructor, and reports the `@` of each one that
shares a line with other code. A method needs a modifier word to be
judged: a leading annotation of a method with none may be a type
annotation. ANN-002 to ANN-004 judge each annotation, wherever it is,
and report its `@`, once for each annotation. ANN-004 also judges the
default value of an element of an annotation type, and reports the
opening brace of the array there, which has no annotation to point at.
The details name things and quote no value.
"""

__all__ = ["Ann001", "Ann002", "Ann003", "Ann004", "RULES"]

from collections.abc import Iterator
from typing import cast, override

from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_types


def _leading(node: tree_base.Node) -> Iterator[tree_types.Annotation]:
    # The annotations before the first modifier word of a declaration.
    modifiers = getattr(node, "modifiers", None)
    if modifiers is None:
        return
    if not modifiers.words and isinstance(node, tree_decls.MethodDecl):
        return
    stop = min(modifiers.words) if modifiers.words else node.last + 1
    for annotation in modifiers.annotations:
        if annotation.first < stop:
            yield annotation


def _line_of(source: Source, offset: int) -> int:
    return source.parsed.decoded.lines.position(offset)[0]


def _shares_line(annotation: tree_types.Annotation, source: Source) -> bool:
    # Say whether code is on a line of the annotation, before or after.
    tokens = source.parsed.tokens
    own = _line_of(source, tokens[annotation.first].start)
    if annotation.first > 0:
        before = tokens[annotation.first - 1]
        if _line_of(source, before.end - 1) == own:
            return True
    # A parsed annotation of a declaration is always followed by a
    # token.
    stop = _line_of(source, tokens[annotation.last].end - 1)
    return _line_of(source, tokens[annotation.last + 1].start) == stop


def _is_value(argument: tree_types.AnnotationArgument, source: Source) -> bool:
    # Say whether an argument is written with the name `value`.
    if argument.name is None:
        return False
    return source.parsed.tokens[argument.name].text == "value"


def _one_element(value: tree_base.Node) -> bool:
    # Say whether a value is braces round exactly one element.
    return (
        isinstance(value, tree_types.ElementArray) and len(value.values) == 1
    )


class Ann001(base.NodeRule):
    """JAV-ANN-001."""

    rule_id = "JAV-ANN-001"
    node_types = (
        tree_decls.TypeDecl,
        tree_decls.MethodDecl,
        tree_decls.ConstructorDecl,
        tree_decls.CompactConstructorDecl,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        """Report each leading annotation that shares a line.

        Args:
            node: The node.
            parents: The parents.
            source: The source.

        Returns:
            The result.
        """
        return base.report(
            base.at_node(source, found, "annotation shares its line")
            for found in _leading(node)
            if _shares_line(found, source)
        )


class Ann002(base.NodeRule):
    """JAV-ANN-002."""

    rule_id = "JAV-ANN-002"
    node_types = (tree_types.Annotation,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        """Report a marker annotation written with brackets.

        Args:
            node: The node.
            parents: The parents.
            source: The source.

        Returns:
            The result.
        """
        node = cast(tree_types.Annotation, node)
        faulty = node.has_brackets and not node.arguments
        return base.report(
            [base.at_node(source, node, "marker annotation has brackets")]
            if faulty
            else []
        )


class Ann003(base.NodeRule):
    """JAV-ANN-003."""

    rule_id = "JAV-ANN-003"
    node_types = (tree_types.Annotation,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        """Report a lone argument that is named `value`.

        Args:
            node: The node.
            parents: The parents.
            source: The source.

        Returns:
            The result.
        """
        node = cast(tree_types.Annotation, node)
        faulty = len(node.arguments) == 1 and _is_value(
            node.arguments[0], source
        )
        return base.report(
            [base.at_node(source, node, "sole argument is named value")]
            if faulty
            else []
        )


def _default(
    method: tree_decls.MethodDecl, source: Source
) -> list[base.Finding]:
    value = method.default_value
    if value is None or not _one_element(value):
        return []
    return [base.at_node(source, value, "array of one element has braces")]


class Ann004(base.NodeRule):
    """JAV-ANN-004."""

    rule_id = "JAV-ANN-004"
    node_types = (tree_types.Annotation, tree_decls.MethodDecl)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        """Report an array of one element that has braces.

        Args:
            node: The node.
            parents: The parents.
            source: The source.

        Returns:
            The result.
        """
        if isinstance(node, tree_decls.MethodDecl):
            return base.report(_default(node, source))
        node = cast(tree_types.Annotation, node)
        faulty = any(_one_element(item.value) for item in node.arguments)
        return base.report(
            [base.at_node(source, node, "array of one element has braces")]
            if faulty
            else []
        )


RULES: tuple[type[base.Rule], ...] = (Ann001, Ann002, Ann003, Ann004)
