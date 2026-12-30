# python-kind: library
"""The rules of text: a locale, a character set and a fixed format.

The calls are read from the tree, which keeps `text.getBytes()` as the
name `text` and one call link. API-010 asks `declared_types` for the
type every declaration of a name has, and API-011 asks `built_text`
whether a format is built from a value. A finding is at the first token
of the call, or at the type name after `new` (Java decision Q177).
"""

__all__ = ["Api009", "Api010", "Api011", "RULES"]

from collections.abc import Sequence
from typing import cast, override

from javacheck import built_text, declared_types, jdk, names
from javacheck.jdk_use import JdkUse, JdkUseCacheMixin
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_exprs, tree_types
from javacheck.syntax.parse import Parsed

_STRING_NAME = "String"

_CASE_METHODS = ("toLowerCase", "toUpperCase")
_JAVA_IO = "java.io"
_FILE_STREAMS = dict.fromkeys(("FileReader", "FileWriter"), _JAVA_IO)
_STRING = {_STRING_NAME: jdk.JAVA_LANG}
_LOCALE_CALLS = ("of", "forLanguageTag")
_BOOLEANS = ("true", "false")


def _is_call(link: tree_base.Node, wanted: Sequence[str], use: JdkUse) -> bool:
    return (
        isinstance(link, tree_exprs.CallLink)
        and use.texts[link.name] in wanted
    )


def _without_locale(node: tree_base.Node, use: JdkUse) -> int:
    # Count the calls of `toLowerCase` or `toUpperCase` with no
    # argument.
    if isinstance(node, tree_exprs.UnqualifiedCall):
        return int(
            use.texts[node.name] in _CASE_METHODS and not node.arguments
        )
    chain = cast(tree_exprs.MemberChain, node)
    return sum(
        1
        for link in chain.links
        if _is_call(link, _CASE_METHODS, use)
        and not cast(tree_exprs.CallLink, link).arguments
    )


class Api009(JdkUseCacheMixin, base.NodeRule):
    """JAV-API-009: `toLowerCase` and `toUpperCase` take a locale."""

    rule_id = "JAV-API-009"
    node_types = (tree_exprs.UnqualifiedCall, tree_exprs.MemberChain)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        count = _without_locale(node, self._use(source.parsed))
        detail = "a case conversion has no locale"
        return base.report([base.at_node(source, node, detail)] * count)


def _is_boolean(argument: tree_base.Node) -> bool:
    return (
        isinstance(argument, tree_exprs.Literal) and argument.kind in _BOOLEANS
    )


def _is_file_stream(
    declared: tree_types.ClassType,
    arguments: Sequence[tree_base.Node],
    use: JdkUse,
) -> bool:
    # Say whether a creation is a `FileReader` or `FileWriter` that
    # names no set.
    if not use.is_jdk_type(declared, _FILE_STREAMS):
        return False
    return len(arguments) == 1 or (
        len(arguments) == 2 and _is_boolean(arguments[1])
    )


def _is_string_of_bytes(
    declared: tree_types.ClassType,
    arguments: Sequence[tree_base.Node],
    use: JdkUse,
    types: dict[str, tuple[str, ...]],
) -> bool:
    # Say whether a creation is `new String(x)` of a name declared
    # `byte[]`.
    if not use.is_jdk_type(declared, _STRING) or len(arguments) != 1:
        return False
    argument = arguments[0]
    if not isinstance(argument, tree_exprs.NameExpression):
        return False
    return declared_types.one_type(types, use.texts[argument.name]) == "byte[]"


def _is_string_name(
    name: int, use: JdkUse, types: dict[str, tuple[str, ...]]
) -> bool:
    return declared_types.one_type(types, use.texts[name]) == _STRING_NAME


def _is_string_receiver(
    chain: tree_exprs.MemberChain,
    use: JdkUse,
    types: dict[str, tuple[str, ...]],
) -> bool:
    # Say whether the receiver of the first link is a literal or a
    # `String`.
    root = chain.root
    if isinstance(root, tree_exprs.Literal):
        return root.kind in ("string", "textblock")
    if isinstance(root, tree_exprs.NameExpression):
        return _is_string_name(root.name, use, types)
    first = chain.links[0]
    if isinstance(root, tree_exprs.ThisExpression) and isinstance(
        first, tree_exprs.FieldLink
    ):
        return _is_string_name(first.name, use, types)
    return False


def _bytes_without_set(
    chain: tree_exprs.MemberChain,
    use: JdkUse,
    types: dict[str, tuple[str, ...]],
) -> bool:
    # Say whether a chain starts with `getBytes()` on a `String`.
    skip = int(isinstance(chain.root, tree_exprs.ThisExpression))
    if len(chain.links) <= skip:
        return False
    link = chain.links[skip]
    if (
        not _is_call(link, ("getBytes",), use)
        or cast(tree_exprs.CallLink, link).arguments
    ):
        return False
    return _is_string_receiver(chain, use, types)


class Api010(JdkUseCacheMixin, base.NodeRule):
    """JAV-API-010: a character set is named where text meets bytes."""

    rule_id = "JAV-API-010"
    node_types = (tree_exprs.MemberChain, tree_exprs.ClassCreation)
    _types: tuple[Parsed, dict[str, tuple[str, ...]]] | None = None

    def _declared(self, parsed: Parsed) -> dict[str, tuple[str, ...]]:
        seen = self._types
        if seen is None or seen[0] is not parsed:
            unit = cast(tree_decls.CompilationUnit, parsed.unit)
            tokens = parsed.tokens
            found = declared_types.declared_types(
                unit, lambda index: tokens[index].text
            )
            seen = (parsed, found)
            self._types = seen
        return seen[1]

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        use = self._use(source.parsed)
        types = self._declared(source.parsed)
        if isinstance(node, tree_exprs.MemberChain):
            if _bytes_without_set(node, use, types):
                detail = "bytes are made from a String with no character set"
                return base.report((base.at_node(source, node, detail),))
            return base.report(())
        creation = cast(tree_exprs.ClassCreation, node)
        declared = cast(tree_types.ClassType, creation.type)
        arguments = creation.arguments
        if _is_file_stream(declared, arguments, use):
            detail = "a file is read or written with no character set"
        elif _is_string_of_bytes(declared, arguments, use, types):
            detail = "a String is made from bytes with no character set"
        else:
            return base.report(())
        return base.report((base.at_node(source, declared, detail),))


def _is_locale_name(expression: tree_base.Node, use: JdkUse) -> bool:
    # Say whether an expression is `Locale.` and an upper-case name, or
    # a call.
    if not isinstance(expression, tree_exprs.MemberChain):
        return False
    root, links = expression.root, expression.links
    if (
        len(links) != 1
        or not isinstance(root, tree_exprs.NameExpression)
        or use.texts[root.name] != "Locale"
    ):
        return False
    link = links[0]
    if isinstance(link, tree_exprs.FieldLink):
        return names.is_upper_snake(use.texts[link.name])
    return _is_call(link, _LOCALE_CALLS, use)


def _is_locale(expression: tree_base.Node, use: JdkUse) -> bool:
    # Say whether a first argument is one of the four forms of a locale.
    if isinstance(expression, tree_exprs.ClassCreation):
        declared = expression.type
        return (
            isinstance(declared, tree_types.ClassType)
            and use.texts[declared.segments[-1].name] == "Locale"
        )
    return _is_locale_name(expression, use)


def _format_of(
    arguments: Sequence[tree_base.Node], use: JdkUse
) -> tree_base.Node | None:
    # Give the argument of `String.format` that is the format.
    if not arguments:
        return None
    if not _is_locale(arguments[0], use):
        return arguments[0]
    return arguments[1] if len(arguments) > 1 else None


def _receiver(
    chain: tree_exprs.MemberChain, index: int
) -> tree_base.Node | None:
    # Give the receiver of `formatted` when it is the root of the chain.
    return chain.root if index == 0 else None


def _formats(
    chain: tree_exprs.MemberChain, use: JdkUse
) -> list[tree_base.Node | None]:
    # Give the format of each `String.format` and `formatted` call of a
    # chain.
    found: list[tree_base.Node | None] = []
    start = use.prefix(chain, (_STRING_NAME,), jdk.JAVA_LANG)
    for index, link in enumerate(chain.links):
        if not isinstance(link, tree_exprs.CallLink):
            continue
        name = use.texts[link.name]
        if name == "format" and start == index:
            found.append(_format_of(link.arguments, use))
        elif name == "formatted":
            found.append(_receiver(chain, index))
    return found


class Api011(JdkUseCacheMixin, base.NodeRule):
    """JAV-API-011: a format is not built from a value."""

    rule_id = "JAV-API-011"
    node_types = (tree_exprs.MemberChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        use = self._use(source.parsed)
        spelling = use.texts.__getitem__
        detail = "a format is built from a value"
        found = [
            base.at_node(source, item, detail)
            for item in _formats(cast(tree_exprs.MemberChain, node), use)
            if item is not None
            and built_text.has_value_operand(item, spelling)
        ]
        return base.report(found)


RULES: tuple[type[base.Rule], ...] = (Api009, Api010, Api011)
