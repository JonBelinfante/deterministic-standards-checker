# python-kind: library
"""The naming rules of types, methods, values, constants and packages.

Every case is decided by `javacheck.names`, which reads only ASCII
(Java decision 013). A finding is at the token of the name; a package is
at the first token of its name (Java decision Q123).
"""

__all__ = [
    "Name001",
    "Name002",
    "Name003",
    "Name004",
    "Name005",
    "Name006",
    "RULES",
]

from collections.abc import Callable
from typing import override

from javacheck import jdk, names
from javacheck.publicity import modifier_words
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import ascii as ascii_sets
from javacheck.syntax import tree

_SERIAL = "serialVersionUID"
_TEST = "test"
_PACKAGE_OF = {
    **dict.fromkeys(
        (
            "Boolean", "Byte", "Short", "Integer", "Long", "Character",
            "Float", "Double", "String",
        ),
        "java.lang",
    ),
    **dict.fromkeys(("BigInteger", "BigDecimal"), "java.math"),
    **dict.fromkeys(
        ("Duration", "Instant", "LocalDate", "LocalTime", "LocalDateTime"),
        "java.time",
    ),
    "Pattern": "java.util.regex",
    "Path": "java.nio.file",
}
_PACKAGE_PART = ascii_sets.LOWER | ascii_sets.DIGITS


def _judge_token(
    source: Source,
    index: int,
    fits: Callable[[str], bool],
    detail: str,
) -> base.Outcome:
    """Judge the name at a token and report it at that token."""
    token = source.parsed.tokens[index]
    if fits(token.text):
        return base.report(())
    return base.report((base.at_token(source, token, detail),))


def _is_constant(
    field: tree.FieldDecl, parents: tuple[tree.Node, ...], source: Source
) -> bool:
    """Say whether a field is static and final, written or implied."""
    if isinstance(parents[-1], (tree.InterfaceDecl, tree.AnnotationTypeDecl)):
        return True
    words = modifier_words(field.modifiers, source.parsed.tokens)
    return {"static", "final"} <= words


class Name001(base.NodeRule):
    """JAV-NAME-001: type names are UpperCamelCase."""

    rule_id = "JAV-NAME-001"
    node_types = (tree.TypeDecl,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return _judge_token(
            source, node.name, names.is_upper_camel,
            "a type name is not UpperCamelCase",
        )


class Name002(base.NodeRule):
    """JAV-NAME-002: method names are lowerCamelCase, with parts in a test."""

    rule_id = "JAV-NAME-002"
    node_types = (tree.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if source.profile == _TEST:
            return _judge_token(
                source, node.name, names.is_test_method_name,
                "a method name in a test is not lowerCamelCase parts",
            )
        return _judge_token(
            source, node.name, names.is_lower_camel,
            "a method name is not lowerCamelCase",
        )


def _value_names(node: tree.Node) -> tuple[int, ...]:
    """The name tokens a declaration of values introduces."""
    if isinstance(node, (tree.FieldDecl, tree.LocalVariableStatement)):
        return tuple(declarator.name for declarator in node.declarators)
    if isinstance(node, tree.Resource):
        return () if node.name is None else (node.name,)
    return (node.name,)


def _is_lower_or_constant(name: str) -> bool:
    return names.is_lower_camel(name) or names.is_upper_snake(name)


class Name003(base.NodeRule):
    """JAV-NAME-003: values are lowerCamelCase; a constant may be capitals."""

    rule_id = "JAV-NAME-003"
    node_types = (
        tree.FieldDecl,
        tree.Parameter,
        tree.LocalVariableStatement,
        tree.ForEachStatement,
        tree.CatchClause,
        tree.TypePattern,
        tree.Resource,
    )

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        fits = names.is_lower_camel
        detail = "a name of a value is not lowerCamelCase"
        if isinstance(node, tree.FieldDecl) and _is_constant(node, parents, source):
            fits = _is_lower_or_constant
            detail = "a constant is in neither lowerCamelCase nor UPPER_SNAKE_CASE"
        return base.combine(
            _judge_token(source, index, fits, detail)
            for index in _value_names(node)
        )


def _is_listed(declared: tree.Node, unit: tree.Node, source: Source) -> bool:
    """Say whether a type is a primitive or a listed JDK type."""
    if isinstance(declared, tree.PrimitiveType):
        return True
    if not isinstance(declared, tree.ClassType):
        return False
    texts = [token.text for token in source.parsed.tokens]
    parts = [texts[segment.name] for segment in declared.segments]
    package = _PACKAGE_OF.get(parts[-1])
    if package is None:
        return False
    if len(parts) > 1:
        return jdk.is_qualified_jdk_name(parts, package)
    return jdk.JdkNames(unit, texts).is_jdk_name(parts[0], package)


def _is_constant_name(name: str) -> bool:
    return name == _SERIAL or names.is_upper_snake(name)


class Name004(base.NodeRule):
    """JAV-NAME-004: a constant of a listed type is UPPER_SNAKE_CASE."""

    rule_id = "JAV-NAME-004"
    node_types = (tree.FieldDecl,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not _is_constant(node, parents, source):
            return base.Outcome()
        if not _is_listed(node.type, parents[0], source):
            return base.Outcome()
        return base.combine(
            _judge_token(
                source, declarator.name, _is_constant_name,
                "a constant of a listed type is not UPPER_SNAKE_CASE",
            )
            for declarator in node.declarators
            if declarator.dimensions == 0
        )


class Name005(base.NodeRule):
    """JAV-NAME-005: enum constants are UPPER_SNAKE_CASE."""

    rule_id = "JAV-NAME-005"
    node_types = (tree.EnumConstant,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return _judge_token(
            source, node.name, names.is_upper_snake,
            "an enum constant is not UPPER_SNAKE_CASE",
        )


def _is_package_part(part: str) -> bool:
    return part[0] in ascii_sets.LOWER and all(char in _PACKAGE_PART for char in part)


class Name006(base.NodeRule):
    """JAV-NAME-006: a package name is lower-case ASCII, with no underscore."""

    rule_id = "JAV-NAME-006"
    node_types = (tree.PackageDecl,)

    @override
    def check_node(
        self,
        node: tree.Node,
        parents: tuple[tree.Node, ...],
        source: Source,
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        if all(_is_package_part(tokens[part].text) for part in node.name.parts):
            return base.report(())
        return base.report(
            (base.at_node(source, node.name, "a package name is not lower case"),)
        )


RULES: tuple[type[base.Rule], ...] = (
    Name001,
    Name002,
    Name003,
    Name004,
    Name005,
    Name006,
)
