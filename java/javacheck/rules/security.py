# python-kind: library
"""The rules of secrets, digests, deserialisation and queries.

SEC-001 reads the first argument of three JDK constructors, SEC-002
the algorithm of `MessageDigest.getInstance`, SEC-003 a `new` of
`ObjectInputStream`, and SEC-004 the first argument of the calls that
send a query. A text block counts as a string literal in all four
(Java reading 22). A finding is at the first token of the thing the
standard names: an argument, a call, or the type name after `new`.
"""

__all__ = ["RULES", "Sec001", "Sec002", "Sec003", "Sec004"]

from collections.abc import Sequence
from typing import cast, override

from javacheck import built_text, jdk, names
from javacheck.jdk_use import JdkUse, JdkUseCacheMixin
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import ascii as ascii_text
from javacheck.syntax import tree_base, tree_exprs, tree_types

_STRINGS = ("string", "textblock")
_BLANKS = " \t"
_NEWLINE = "\n"
_SPEC = "javax.crypto.spec"
_SECRET_SPECS = {
    "SecretKeySpec": _SPEC,
    "PBEKeySpec": _SPEC,
    "IvParameterSpec": _SPEC,
}
_LITERAL_CALLS = ("getBytes", "toCharArray")
_WEAK_DIGESTS = ("md2", "md4", "md5", "sha-1", "sha1")
_DIGEST = ("MessageDigest",)
_OBJECT_STREAM = {"ObjectInputStream": "java.io"}
_QUERY_CALLS = (
    "executeQuery",
    "executeUpdate",
    "executeLargeUpdate",
    "prepareStatement",
    "prepareCall",
    "createQuery",
    "createNativeQuery",
)


def _is_text(node: tree_base.Node) -> bool:
    return isinstance(node, tree_exprs.Literal) and node.kind in _STRINGS


def _is_written_secret(argument: tree_base.Node, use: JdkUse) -> bool:
    # Say whether an argument is a literal, a call on one, or an array.
    if _is_text(argument):
        return True
    if isinstance(argument, tree_exprs.ArrayCreation):
        return argument.initializer is not None
    if (
        not isinstance(argument, tree_exprs.MemberChain)
        or len(argument.links) != 1
    ):
        return False
    link = argument.links[0]
    return (
        _is_text(argument.root)
        and isinstance(link, tree_exprs.CallLink)
        and use.texts[link.name] in _LITERAL_CALLS
    )


class Sec001(JdkUseCacheMixin, base.NodeRule):
    """JAV-SEC-001: no key, password or vector written in the file."""

    rule_id = "JAV-SEC-001"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_exprs.ClassCreation,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        creation = cast("tree_exprs.ClassCreation", node)
        use = self._use(source.parsed)
        declared = creation.type
        if (
            not isinstance(declared, tree_types.ClassType)
            or not creation.arguments
        ):
            return base.report(())
        if not use.is_jdk_type(declared, _SECRET_SPECS):
            return base.report(())
        first = creation.arguments[0]
        if not _is_written_secret(first, use):
            return base.report(())
        detail = "a key, password or vector is written in the file"
        return base.report((base.at_node(source, first, detail),))


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(_BLANKS))


def _text_block_value(spelling: str) -> str:
    # Give the value of a text block: its lines less the common indent.
    body = spelling[3:-3].replace("\r\n", _NEWLINE).replace("\r", _NEWLINE)
    lines = body.split(_NEWLINE)[1:]
    judged = [line for line in lines[:-1] if line.strip(_BLANKS)]
    margin = min(_indent(line) for line in judged + lines[-1:])
    stripped = _NEWLINE.join(line[margin:].rstrip(_BLANKS) for line in lines)
    return _join_continuations(stripped)


def _join_continuations(text: str) -> str:
    # Drop each backslash that ends a line, with the line break after
    # it.
    #
    # A backslash that is itself escaped (`\\`) does not continue the
    # line.
    kept: list[str] = []
    index = 0
    while index < len(text):
        pair = text[index : index + 2]
        if pair == "\\\n":
            index += 2
            continue
        step = 2 if pair.startswith("\\") else 1
        kept.append(text[index : index + step])
        index += step
    return "".join(kept)


def _text_value(literal: tree_exprs.Literal, spelling: str) -> str:
    # Give the exact text a string literal or text block holds.
    if literal.kind == "string":
        return spelling[1:-1]
    return _text_block_value(spelling)


def _weak_digest(argument: tree_base.Node, use: JdkUse) -> bool:
    if (
        not isinstance(argument, tree_exprs.Literal)
        or argument.kind not in _STRINGS
    ):
        return False
    value = _text_value(argument, use.texts[argument.first])
    return ascii_text.fold(value) in _WEAK_DIGESTS


class Sec002(JdkUseCacheMixin, base.NodeRule):
    """JAV-SEC-002: no weak digest in `MessageDigest.getInstance`."""

    rule_id = "JAV-SEC-002"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_exprs.MemberChain,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        chain = cast("tree_exprs.MemberChain", node)
        use = self._use(source.parsed)
        start = use.prefix(chain, _DIGEST, "java.security")
        if start is None or start >= len(chain.links):
            return base.report(())
        link = chain.links[start]
        if (
            not isinstance(link, tree_exprs.CallLink)
            or not link.arguments
            or use.texts[link.name] != "getInstance"
            or not _weak_digest(link.arguments[0], use)
        ):
            return base.report(())
        detail = "a digest that is broken is asked for by name"
        return base.report((base.at_node(source, chain, detail),))


class Sec003(JdkUseCacheMixin, base.NodeRule):
    """JAV-SEC-003: no `new ObjectInputStream`."""

    rule_id = "JAV-SEC-003"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_exprs.ClassCreation,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        declared = cast("tree_exprs.ClassCreation", node).type
        use = self._use(source.parsed)
        if not isinstance(declared, tree_types.ClassType):
            return base.report(())
        if not use.is_jdk_type(declared, _OBJECT_STREAM):
            return base.report(())
        detail = "an object stream is made to read objects from bytes"
        return base.report((base.at_node(source, declared, detail),))


def _is_constant_receiver(
    chain: tree_exprs.MemberChain, spelling: built_text.Spelling
) -> bool:
    # Say whether what `formatted` is called on is a literal or a
    # constant.
    before = chain.links[:-1]
    if not before:
        return built_text.is_constant(chain.root, spelling)
    if not isinstance(chain.root, tree_exprs.NameExpression):
        return False
    if not all(isinstance(link, tree_exprs.FieldLink) for link in before):
        return False
    last = cast("tree_exprs.FieldLink", before[-1])
    return names.is_upper_snake(spelling(last.name))


def _all_constant(
    items: Sequence[tree_base.Node], spelling: built_text.Spelling
) -> bool:
    return all(built_text.is_constant(item, spelling) for item in items)


def _is_built_query(query: tree_base.Node, use: JdkUse) -> bool:
    # Say whether a query is a concatenation or a format with a value in
    # it.
    spelling = use.texts.__getitem__
    if not isinstance(query, tree_exprs.MemberChain):
        return built_text.has_value_operand(query, spelling)
    last = query.links[-1]
    if not isinstance(last, tree_exprs.CallLink):
        return False
    name = use.texts[last.name]
    if name == "formatted":
        return not (
            _is_constant_receiver(query, spelling)
            and _all_constant(last.arguments, spelling)
        )
    start = use.prefix(query, ("String",), jdk.JAVA_LANG)
    return (
        name == "format"
        and start == len(query.links) - 1
        and not _all_constant(last.arguments, spelling)
    )


def _queries(node: tree_base.Node, use: JdkUse) -> list[tree_base.Node]:
    # Give the first argument of each call of a query method in a node.
    calls: list[tuple[int, Sequence[tree_base.Node]]] = []
    if isinstance(node, tree_exprs.UnqualifiedCall):
        calls.append((node.name, node.arguments))
    else:
        calls.extend(
            (link.name, link.arguments)
            for link in cast("tree_exprs.MemberChain", node).links
            if isinstance(link, tree_exprs.CallLink)
        )
    return [
        arguments[0]
        for name, arguments in calls
        if arguments and use.texts[name] in _QUERY_CALLS
    ]


class Sec004(JdkUseCacheMixin, base.NodeRule):
    """JAV-SEC-004: a query is not built from a value."""

    rule_id = "JAV-SEC-004"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_exprs.UnqualifiedCall, tree_exprs.MemberChain)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        use = self._use(source.parsed)
        detail = "a query is built from a value"
        return base.report(
            base.at_node(source, query, detail)
            for query in _queries(node, use)
            if _is_built_query(query, use)
        )


RULES: tuple[type[base.Rule], ...] = (Sec001, Sec002, Sec003, Sec004)
