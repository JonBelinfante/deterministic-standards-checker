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
    "Name007",
    "Name008",
    "Name009",
    "Name010",
    "RULES",
]

from collections.abc import Callable
from typing import override

from javacheck import jdk, names
from javacheck.publicity import modifier_words
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import ascii as ascii_sets
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)
from javacheck.syntax.tokens import Lexed

_SERIAL = "serialVersionUID"
_TEST = "test"
_PACKAGE_OF = {
    **dict.fromkeys(
        (
            "Boolean",
            "Byte",
            "Short",
            "Integer",
            "Long",
            "Character",
            "Float",
            "Double",
            "String",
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
_PACKAGE_PART = ascii_sets.LOWER.union(ascii_sets.DIGITS)
_ASCII_NAME = ascii_sets.LETTERS | ascii_sets.DIGITS | frozenset("_")
_IDENT = "ident"
_SHORT_VARIABLE = 2
_CATCH_LETTERS = frozenset("e")
_COUNTER_LETTERS = frozenset("ijk")
_TEST_ENDINGS = ("Test", "Tests", "IT")


def _judge_token(
    source: Source, index: int, fits: Callable[[str], bool], detail: str
) -> base.Outcome:
    # Judge the name at a token and report it at that token.
    token = source.parsed.tokens[index]
    if fits(token.text):
        return base.report(())
    return base.report((base.at_token(source, token, detail),))


def _is_constant(
    field: tree_decls.FieldDecl,
    parents: tuple[tree_base.Node, ...],
    source: Source,
) -> bool:
    # Say whether a field is static and final, written or implied.
    if isinstance(
        parents[-1], (tree_decls.InterfaceDecl, tree_decls.AnnotationTypeDecl)
    ):
        return True
    words = modifier_words(field.modifiers, source.parsed.tokens)
    return {"static", "final"} <= words


class Name001(base.NodeRule):
    """JAV-NAME-001: type names are UpperCamelCase."""

    rule_id = "JAV-NAME-001"
    node_types = (tree_decls.TypeDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return _judge_token(
            source,
            node.name,
            names.is_upper_camel,
            "a type name is not UpperCamelCase",
        )


class Name002(base.NodeRule):
    """JAV-NAME-002: method names are lowerCamelCase."""

    rule_id = "JAV-NAME-002"
    node_types = (tree_decls.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if source.profile == _TEST:
            return _judge_token(
                source,
                node.name,
                names.is_test_method_name,
                "a method name in a test is not lowerCamelCase parts",
            )
        return _judge_token(
            source,
            node.name,
            names.is_lower_camel,
            "a method name is not lowerCamelCase",
        )


def _value_names(node: tree_base.Node) -> tuple[int, ...]:
    # The name tokens a declaration of values introduces.
    if isinstance(
        node, (tree_decls.FieldDecl, tree_stmts.LocalVariableStatement)
    ):
        return tuple(declarator.name for declarator in node.declarators)
    if isinstance(node, tree_stmts.Resource):
        return () if node.name is None else (node.name,)
    return (node.name,)


def _is_lower_or_constant(name: str) -> bool:
    return names.is_lower_camel(name) or names.is_upper_snake(name)


class Name003(base.NodeRule):
    """JAV-NAME-003: values are lowerCamelCase; constants, caps."""

    rule_id = "JAV-NAME-003"
    node_types = (
        tree_decls.FieldDecl,
        tree_types.Parameter,
        tree_stmts.LocalVariableStatement,
        tree_stmts.ForEachStatement,
        tree_stmts.CatchClause,
        tree_types.TypePattern,
        tree_stmts.Resource,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        fits = names.is_lower_camel
        detail = "a name of a value is not lowerCamelCase"
        if isinstance(node, tree_decls.FieldDecl) and _is_constant(
            node, parents, source
        ):
            fits = _is_lower_or_constant
            detail = (
                "a constant is in neither lowerCamelCase nor UPPER_SNAKE_CASE"
            )
        return base.combine(
            _judge_token(source, index, fits, detail)
            for index in _value_names(node)
        )


def _is_listed(
    declared: tree_base.Node, unit: tree_base.Node, source: Source
) -> bool:
    # Say whether a type is a primitive or a listed JDK type.
    if isinstance(declared, tree_types.PrimitiveType):
        return True
    return isinstance(declared, tree_types.ClassType) and _is_listed_class(
        declared, unit, source
    )


def _is_listed_class(
    declared: tree_types.ClassType, unit: tree_base.Node, source: Source
) -> bool:
    # Say whether a class type is a listed JDK type.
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
    node_types = (tree_decls.FieldDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if not _is_constant(node, parents, source):
            return base.Outcome()
        if not _is_listed(node.type, parents[0], source):
            return base.Outcome()
        return base.combine(
            _judge_token(
                source,
                declarator.name,
                _is_constant_name,
                "a constant of a listed type is not UPPER_SNAKE_CASE",
            )
            for declarator in node.declarators
            if declarator.dimensions == 0
        )


class Name005(base.NodeRule):
    """JAV-NAME-005: enum constants are UPPER_SNAKE_CASE."""

    rule_id = "JAV-NAME-005"
    node_types = (tree_decls.EnumConstant,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return _judge_token(
            source,
            node.name,
            names.is_upper_snake,
            "an enum constant is not UPPER_SNAKE_CASE",
        )


def _is_package_part(part: str) -> bool:
    return part[0] in ascii_sets.LOWER and all(
        char in _PACKAGE_PART for char in part
    )


class Name006(base.NodeRule):
    """JAV-NAME-006: a package name is lower-case ASCII."""

    rule_id = "JAV-NAME-006"
    node_types = (tree_decls.PackageDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        tokens = source.parsed.tokens
        if all(
            _is_package_part(tokens[part].text) for part in node.name.parts
        ):
            return base.report(())
        return base.report(
            (
                base.at_node(
                    source, node.name, "a package name is not lower case"
                ),
            )
        )


def _is_type_variable_name(name: str) -> bool:
    # Say whether a name is a capital and a digit, or class-style ending
    # in T.
    if (
        len(name) <= _SHORT_VARIABLE
        and name[0] in ascii_sets.UPPER
        and (len(name) == 1 or name[1] in ascii_sets.DIGITS)
    ):
        return True
    return name.endswith("T") and names.is_upper_camel(name)


class Name007(base.NodeRule):
    """JAV-NAME-007: a type variable is a capital, a digit, or `T`."""

    rule_id = "JAV-NAME-007"
    node_types = (tree_types.TypeParameter,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        return _judge_token(
            source,
            node.name,
            _is_type_variable_name,
            "a type variable is neither a capital with a digit "
            "nor a name ending in T",
        )


def _is_ascii_name(name: str) -> bool:
    return all(char in _ASCII_NAME for char in name)


class Name008(base.TokenRule):
    """JAV-NAME-008: an identifier is ASCII letters, digits, `_`."""

    rule_id = "JAV-NAME-008"

    @override
    def check_tokens(self, found: Lexed, source: Source) -> base.Outcome:
        detail = (
            "an identifier is not made of ASCII letters, digits and "
            "underscores"
        )
        return base.report(
            base.at_token(source, token, detail)
            for token in found.tokens
            if token.kind == _IDENT and not _is_ascii_name(token.text)
        )


def _declared_names(node: tree_base.Node) -> tuple[int, ...]:
    # The name tokens a declaration introduces, a label included.
    if isinstance(node, tree_stmts.LabeledStatement):
        return (node.label,)
    return _value_names(node)


def _exempt_letters(
    node: tree_base.Node, parents: tuple[tree_base.Node, ...]
) -> frozenset[str]:
    # The single letters that a declaration may use.
    if isinstance(node, tree_types.Parameter) and isinstance(
        parents[-1], tree_exprs.Lambda
    ):
        return ascii_sets.LETTERS
    if isinstance(node, tree_stmts.CatchClause):
        return _CATCH_LETTERS
    if isinstance(node, tree_stmts.LocalVariableStatement) and isinstance(
        parents[-1], tree_stmts.ForStatement
    ):
        return _COUNTER_LETTERS
    return frozenset()


class Name009(base.NodeRule):
    """JAV-NAME-009: no declared name is a single letter."""

    rule_id = "JAV-NAME-009"
    node_types = (
        tree_decls.FieldDecl,
        tree_types.Parameter,
        tree_stmts.LocalVariableStatement,
        tree_stmts.ForEachStatement,
        tree_stmts.CatchClause,
        tree_types.TypePattern,
        tree_stmts.Resource,
        tree_decls.MethodDecl,
        tree_decls.TypeDecl,
        tree_decls.EnumConstant,
        tree_stmts.LabeledStatement,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        allowed = _exempt_letters(node, parents)

        def fits(name: str) -> bool:
            return not names.is_single_letter(name) or name in allowed

        return base.combine(
            _judge_token(
                source, index, fits, "a declared name is a single letter"
            )
            for index in _declared_names(node)
        )


def _has_test_ending(name: str) -> bool:
    return name.endswith(_TEST_ENDINGS)


class Name010(base.TreeRule):
    """JAV-NAME-010: a test's first type ends in a test word."""

    rule_id = "JAV-NAME-010"
    profiles = (base.TEST,)

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        if not unit.types:
            return base.Outcome()
        return _judge_token(
            source,
            unit.types[0].name,
            _has_test_ending,
            "the first top-level type of a test does not end in "
            "Test, Tests or IT",
        )


RULES: tuple[type[base.Rule], ...] = (
    Name001,
    Name002,
    Name003,
    Name004,
    Name005,
    Name006,
    Name007,
    Name008,
    Name009,
    Name010,
)
