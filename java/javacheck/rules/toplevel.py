# python-kind: library
"""The rules about the top of a file: main, package, types, overloads.

STRUCT-004 and STRUCT-005 say where `main` is and is not allowed,
STRUCT-006 wants a package, STRUCT-007 wants one top-level type, and
STRUCT-011 keeps overloads together.
"""

__all__ = [
    "RULES",
    "Struct004",
    "Struct005",
    "Struct006",
    "Struct007",
    "Struct011",
]

from collections.abc import Sequence
from typing import override

from javacheck import members
from javacheck.publicity import modifier_words
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_exprs, tree_types
from javacheck.syntax.tokens import Token

MAIN = "main"
STRING = "String"
PACKAGE_INFO = "package-info.java"


def _name_of(method: tree_decls.MethodDecl, source: Source) -> str:
    return source.parsed.tokens[method.name].text


def _is_string(node: tree_base.Node | None, tokens: Sequence[Token]) -> bool:
    # Say whether a type is `String`, or `java.lang.String`.
    #
    # Args:
    #     node: A type, or None.
    #     tokens: The tokens of the file.
    #
    # Returns:
    #     True for `String` and `java.lang.String` with no type
    #     arguments.
    if not isinstance(node, tree_types.ClassType):
        return False
    spelled = [tokens[segment.name].text for segment in node.segments]
    plain = all(segment.arguments is None for segment in node.segments)
    return plain and spelled in ([STRING], ["java", "lang", STRING])


def _dimensions(parameter: tree_types.Parameter) -> int:
    # Count the array dimensions a parameter has.
    #
    # Args:
    #     parameter: A parameter.
    #
    # Returns:
    #     The dimensions on the type, after the name and from varargs.
    found = parameter.dimensions + (1 if parameter.is_varargs else 0)
    if isinstance(parameter.type, tree_types.ArrayType):
        found += parameter.type.dimensions
    return found


def _element(parameter: tree_types.Parameter) -> tree_base.Node | None:
    if isinstance(parameter.type, tree_types.ArrayType):
        return parameter.type.element
    return parameter.type


def _takes_string_array(
    method: tree_decls.MethodDecl, tokens: Sequence[Token]
) -> bool:
    if len(method.parameters) != 1:
        return False
    parameter = method.parameters[0]
    return _dimensions(parameter) == 1 and _is_string(
        _element(parameter), tokens
    )


def _returns_void(
    method: tree_decls.MethodDecl, tokens: Sequence[Token]
) -> bool:
    kind = method.return_type
    return (
        isinstance(kind, tree_types.PrimitiveType)
        and tokens[kind.name].text == "void"
        and method.dimensions == 0
    )


def _is_entry_point(
    method: tree_decls.MethodDecl, tokens: Sequence[Token]
) -> bool:
    words = modifier_words(method.modifiers, tokens)
    return (
        {"public", "static"} <= words
        and _returns_void(method, tokens)
        and _takes_string_array(method, tokens)
    )


def _no_type() -> base.Outcome:
    # The outcome for a file with no top-level type.
    return base.report(
        [base.Finding(1, 1, "the file declares no top-level type, so no main")]
    )


def _no_main(top: tree_decls.TypeDecl, source: Source) -> base.Outcome:
    # The outcome for a top-level type with no method named main.
    return base.report(
        [
            base.at_token(
                source,
                source.parsed.tokens[top.name],
                "the top-level type declares no method named main",
            )
        ]
    )


class Struct004(base.TreeRule):
    """JAV-STRUCT-004: an application has one `main` entry point."""

    rule_id = "JAV-STRUCT-004"
    profiles = (base.APPLICATION,)

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Judge the `main` methods of the top-level type.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            One finding for a missing `main`, and for each `main` that
            is wrong or comes after the first.
        """
        if not unit.types:
            return _no_type()
        top = unit.types[0]
        mains = [
            method
            for method in members.methods(top)
            if _name_of(method, source) == MAIN
        ]
        if not mains:
            return _no_main(top, source)
        found: list[base.Finding] = []
        for position, method in enumerate(mains):
            found.extend(self._faults(method, position, source))
        return base.report(found)

    def _faults(
        self, method: tree_decls.MethodDecl, position: int, source: Source
    ) -> list[base.Finding]:
        tokens = source.parsed.tokens
        at = tokens[method.name]
        found: list[base.Finding] = []
        if not _is_entry_point(method, tokens):
            found.append(
                base.at_token(
                    source,
                    at,
                    "main is not public static void with one String array"
                    " parameter",
                )
            )
        if position > 0:
            found.append(
                base.at_token(
                    source, at, "the type declares a further method named main"
                )
            )
        return found


class Struct005(base.NodeRule):
    """JAV-STRUCT-005: a library or test declares no `main`."""

    rule_id = "JAV-STRUCT-005"
    profiles = (base.LIBRARY, base.TEST)
    node_types = (tree_decls.MethodDecl,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        """Judge one method.

        Args:
            node: A method.
            parents: The nodes around it.
            source: The file being judged.

        Returns:
            A finding when the method is named main.
        """
        found = []
        if isinstance(node, tree_decls.MethodDecl) and (
            _name_of(node, source) == MAIN
        ):
            found.append(
                base.at_token(
                    source,
                    source.parsed.tokens[node.name],
                    "a library or test declares a method named main",
                )
            )
        return base.report(found)


class Struct006(base.TreeRule):
    """JAV-STRUCT-006: the file declares a package."""

    rule_id = "JAV-STRUCT-006"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Judge the package declaration.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            A finding at line 1, column 1 when there is no package.
        """
        if unit.package is not None:
            return base.report([])
        return base.report(
            [base.Finding(1, 1, "the file is in the unnamed package")]
        )


class Struct007(base.TreeRule):
    """JAV-STRUCT-007: the file declares exactly one top-level type."""

    rule_id = "JAV-STRUCT-007"

    @override
    def check_tree(
        self, unit: tree_decls.CompilationUnit, source: Source
    ) -> base.Outcome:
        """Judge the top-level types.

        Args:
            unit: The compilation unit.
            source: The file being judged.

        Returns:
            A finding for each type after the first, or one at line 1,
            column 1 for a file with none that is not package-info.
        """
        if not unit.types:
            if source.path.rsplit("/", 1)[-1] == PACKAGE_INFO:
                return base.report([])
            return base.report(
                [base.Finding(1, 1, "the file declares no top-level type")]
            )
        tokens = source.parsed.tokens
        return base.report(
            base.at_token(
                source,
                tokens[extra.name],
                "the file declares a further top-level type",
            )
            for extra in unit.types[1:]
        )


def _body_of(node: tree_base.Node) -> tuple[tree_base.Node, ...]:
    # Give the members of a type or of an anonymous class.
    #
    # Args:
    #     node: A type, a class creation or an enum constant.
    #
    # Returns:
    #     The members, or none when there is no body.
    if isinstance(node, tree_decls.TypeDecl):
        return node.members
    if isinstance(node, tree_exprs.ClassCreation):
        return node.body or ()
    return node.members or ()


class Struct011(base.NodeRule):
    """JAV-STRUCT-011: overloads are declared next to each other."""

    rule_id = "JAV-STRUCT-011"
    node_types = (
        tree_decls.TypeDecl,
        tree_exprs.ClassCreation,
        tree_decls.EnumConstant,
    )

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        """Judge the body of a type or of an anonymous class.

        Args:
            node: A type declaration or a class creation.
            parents: The nodes around it.
            source: The file being judged.

        Returns:
            A finding for each method that shares a name with an
            earlier one and does not follow it directly.
        """
        seen: set[str] = set()
        previous: str | None = None
        found: list[base.Finding] = []
        for member in _body_of(node):
            if not isinstance(member, tree_decls.MethodDecl):
                previous = None
                continue
            name = _name_of(member, source)
            if name in seen and previous != name:
                found.append(
                    base.at_token(
                        source,
                        source.parsed.tokens[member.name],
                        "an overload is not next to the one before it",
                    )
                )
            seen.add(name)
            previous = name
        return base.report(found)


RULES: tuple[type[base.Rule], ...] = (
    Struct004,
    Struct005,
    Struct006,
    Struct007,
    Struct011,
)
