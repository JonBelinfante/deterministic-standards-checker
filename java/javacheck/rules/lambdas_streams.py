# python-kind: library
"""The rules about the length of a stream chain.

LAMBDA-005 is reported at the first token of a chain that has more than
6 calls after its source, once for each such chain. The source is a call
of `stream()` or `parallelStream()` with no arguments, `Stream.of` or
`Arrays.stream`, where `Stream` and `Arrays` are JDK names. A call
inside an argument or a lambda starts a chain of its own. The details
name the shape and never print a value of the file.
"""

__all__ = ["Lambda005", "RULES"]

from collections.abc import Sequence
from typing import cast, override

from javacheck import jdk
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_exprs

_LIMIT = 6
_NO_ARGUMENT = ("stream", "parallelStream")
_STREAM = ("Stream", "java.util.stream")
_ARRAYS = ("Arrays", "java.util")


def _is_jdk(
    parts: Sequence[str], where: tuple[str, str], names: jdk.JdkNames
) -> bool:
    # Say whether dotted names are a JDK type, imported or fully
    # qualified.
    name, package = where
    if len(parts) == 1:
        return parts[0] == name and names.is_jdk_name(name, package)
    return parts[-1] == name and jdk.is_qualified_jdk_name(parts, package)


def _receiver_parts(
    root: tree_base.Node, links: Sequence[tree_base.Node], texts: Sequence[str]
) -> list[str] | None:
    # Give the dotted names of a receiver, or None when it is not a
    # name.
    if not isinstance(root, tree_exprs.NameExpression):
        return None
    if not all(isinstance(link, tree_exprs.FieldLink) for link in links):
        return None
    return [texts[root.name]] + [
        texts[cast(tree_exprs.FieldLink, link).name] for link in links
    ]


def _is_source(
    link: tree_exprs.CallLink,
    receiver: list[str] | None,
    texts: Sequence[str],
    names: jdk.JdkNames,
) -> bool:
    # Say whether a call link starts a stream chain.
    name = texts[link.name]
    if name in _NO_ARGUMENT and not link.arguments:
        return True
    if receiver is None or name not in ("of", "stream"):
        return False
    return _is_jdk(receiver, _STREAM if name == "of" else _ARRAYS, names)


def _starts_with_stream(root: tree_base.Node, texts: Sequence[str]) -> bool:
    # Say whether the root is a call of `stream()` with no receiver.
    return (
        isinstance(root, tree_exprs.UnqualifiedCall)
        and texts[root.name] in _NO_ARGUMENT
        and not root.arguments
    )


def _unwrap(
    root: tree_base.Node, links: tuple[tree_base.Node, ...]
) -> tuple[tree_base.Node, tuple[tree_base.Node, ...]]:
    # Look through the brackets round the root of a chain.
    #
    # The parser drops the brackets and leaves the chain in them as the
    # root of the longer chain (reading 16: brackets are transparent).
    while isinstance(root, tree_exprs.MemberChain):
        root, links = root.root, root.links + links
    return root, links


def _run_of_calls(links: Sequence[tree_base.Node]) -> int:
    # Count the calls up to the first link that is not a call.
    count = 0
    for link in links:
        if not isinstance(link, tree_exprs.CallLink):
            break
        count += 1
    return count


def _calls_after_source(
    chain: tree_exprs.MemberChain, texts: Sequence[str], names: jdk.JdkNames
) -> int | None:
    # Count the calls after the first source of a chain, or None.
    root, links = _unwrap(chain.root, chain.links)
    if _starts_with_stream(root, texts):
        return _run_of_calls(links)
    for index, link in enumerate(links):
        if not isinstance(link, tree_exprs.CallLink):
            continue
        receiver = _receiver_parts(root, links[:index], texts)
        if _is_source(link, receiver, texts, names):
            return _run_of_calls(links[index + 1 :])
    return None


class Lambda005(base.NodeRule):
    """JAV-LAMBDA-005: a stream chain has at most 6 calls."""

    rule_id = "JAV-LAMBDA-005"
    profiles = (base.APPLICATION, base.LIBRARY)
    node_types = (tree_exprs.MemberChain,)

    _seen: tuple[Source, jdk.JdkNames, list[str]] | None = None

    def _facts(self, source: Source) -> tuple[jdk.JdkNames, list[str]]:
        seen = self._seen
        if seen is None or seen[0] is not source:
            unit = source.parsed.unit
            unit = cast(tree_decls.CompilationUnit, unit)
            texts = [token.text for token in source.parsed.tokens]
            seen = (source, jdk.JdkNames(unit, texts), texts)
            self._seen = seen
        return seen[1], seen[2]

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        chain = cast(tree_exprs.MemberChain, node)
        outer = parents[-1]
        if isinstance(outer, tree_exprs.MemberChain) and outer.root is chain:
            return base.report(())
        names, texts = self._facts(source)
        count = _calls_after_source(chain, texts, names)
        if count is None or count <= _LIMIT:
            return base.report(())
        detail = "a stream chain has more than 6 calls after its source"
        return base.report((base.at_node(source, chain, detail),))


RULES: tuple[type[base.Rule], ...] = (Lambda005,)
