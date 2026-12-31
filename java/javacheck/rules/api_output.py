# python-kind: library
"""The rules of printing and of boxed primitive classes.

API-007 reads a chain such as `System.err.println(x)`, which the tree
keeps as the name `System` and its links, with `jdk_use` to tell the JDK
`System` from one the file declares or imports. API-008 reads each `new`
of a class type. A finding is at the first token of the call or at the
type name after `new` (Java decision Q177).
"""

__all__ = ["Api007", "Api008", "RULES"]

from collections.abc import Sequence
from typing import cast, override

from javacheck import jdk, names
from javacheck.jdk_use import JdkUse, JdkUseCacheMixin
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import tree_base, tree_decls, tree_exprs, tree_types

_STREAMS = ("out", "err")
_PRINTING = frozenset(
    {"print", "println", "printf", "format", "write", "append"}
)
_STACK_TRACE = "printStackTrace"
_LOGGER = "Logger"
_TOP_LEVEL = 2
_BOXES = dict.fromkeys(
    (
        "Integer",
        "Long",
        "Short",
        "Byte",
        "Character",
        "Boolean",
        "Float",
        "Double",
    ),
    jdk.JAVA_LANG,
)


def _stream_length(chain: tree_exprs.MemberChain, use: JdkUse) -> int | None:
    # Count the links that finish `System.out` or `System.err` at a
    # start.
    index = use.prefix(chain, ("System",), jdk.JAVA_LANG)
    if index is None or index >= len(chain.links):
        return None
    link = chain.links[index]
    if (
        isinstance(link, tree_exprs.FieldLink)
        and use.texts[link.name] in _STREAMS
    ):
        return index + 1
    return None


def _is_stream(expression: tree_base.Node, use: JdkUse) -> bool:
    # Say whether an expression is exactly `System.out` or `System.err`.
    if not isinstance(expression, tree_exprs.MemberChain):
        return False
    return _stream_length(expression, use) == len(expression.links)


def _prints_trace(arguments: Sequence[tree_base.Node], use: JdkUse) -> bool:
    # Say whether the arguments of `printStackTrace` are exactly a
    # stream.
    return len(arguments) == 1 and _is_stream(arguments[0], use)


def _calls(chain: tree_exprs.MemberChain, use: JdkUse) -> int:
    # Count the calls in a chain that print to a standard stream.
    start = _stream_length(chain, use)
    count = 0
    for index, link in enumerate(chain.links):
        if not isinstance(link, tree_exprs.CallLink):
            continue
        name = use.texts[link.name]
        if name == _STACK_TRACE:
            count += _prints_trace(link.arguments, use)
        elif name in _PRINTING:
            count += start == index
    return count


def _in_logger(
    parents: tuple[tree_base.Node, ...], source: Source
) -> bool:
    # Say whether a node is in a top-level type whose last word is
    # `Logger`.
    top = parents[1] if len(parents) >= _TOP_LEVEL else None
    if not isinstance(top, tree_decls.TypeDecl):
        return False
    name = source.parsed.tokens[top.name].text
    return names.last_word(name) == _LOGGER


class Api007(JdkUseCacheMixin, base.NodeRule):
    """JAV-API-007: a library does not print to the console."""

    rule_id = "JAV-API-007"
    profiles = (base.LIBRARY,)
    node_types = (tree_exprs.UnqualifiedCall, tree_exprs.MemberChain)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        if _in_logger(parents, source):
            return base.report(())
        use = self._use(source.parsed)
        if isinstance(node, tree_exprs.UnqualifiedCall):
            named = use.texts[node.name] == _STACK_TRACE
            count = int(named and _prints_trace(node.arguments, use))
        else:
            count = _calls(cast(tree_exprs.MemberChain, node), use)
        detail = "a library prints to a standard stream"
        return base.report([base.at_node(source, node, detail)] * count)


class Api008(JdkUseCacheMixin, base.NodeRule):
    """JAV-API-008: no `new` of a boxed primitive class."""

    rule_id = "JAV-API-008"
    node_types = (tree_exprs.ClassCreation,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        declared = cast(tree_exprs.ClassCreation, node).type
        use = self._use(source.parsed)
        judged = isinstance(
            declared, tree_types.ClassType
        ) and use.is_jdk_type(declared, _BOXES)
        if not judged or isinstance(parents[-1], tree_exprs.NewLink):
            return base.report(())
        detail = "a boxed primitive class is created with new"
        return base.report((base.at_node(source, declared, detail),))


RULES: tuple[type[base.Rule], ...] = (Api007, Api008)
