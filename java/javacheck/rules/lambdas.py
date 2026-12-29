# python-kind: library
"""The rules about lambdas: anonymous classes and method references.

LAMBDA-001 is reported at the `new` keyword of the anonymous class and
LAMBDA-002 at the first token of the lambda, once for each (Java
decisions Q162 and Q164). A functional interface is a JDK name told from
a same-file name with `javacheck.jdk`, or an interface the file declares
with one abstract method of its own body. The details name the shape and
never print a value of the file.
"""

__all__ = ["Lambda001", "Lambda002", "RULES"]

from collections import Counter
from collections.abc import Sequence
import itertools
from typing import cast, override

from javacheck import jdk, nodes
from javacheck.rules import base
from javacheck.sources import Source
from javacheck.syntax import ascii as ascii_text
from javacheck.syntax import (
    tree_base,
    tree_decls,
    tree_exprs,
    tree_stmts,
    tree_types,
)

_FUNCTION = "java.util.function"


def _jdk_methods() -> dict[str, tuple[str, str]]:
    # Give each judged JDK interface with its package and its one
    # method.
    groups = {
        "accept": "BiConsumer Consumer DoubleConsumer IntConsumer LongConsumer"
        " ObjDoubleConsumer ObjIntConsumer ObjLongConsumer",
        "apply": "BiFunction BinaryOperator DoubleFunction Function"
        " IntFunction LongFunction UnaryOperator",
        "test": "BiPredicate DoublePredicate IntPredicate LongPredicate"
        " Predicate",
        "get": "Supplier",
        "getAsBoolean": "BooleanSupplier",
        "getAsDouble": "DoubleSupplier",
        "getAsInt": "IntSupplier",
        "getAsLong": "LongSupplier",
        "applyAsDouble": "DoubleBinaryOperator DoubleUnaryOperator"
        " IntToDoubleFunction LongToDoubleFunction ToDoubleBiFunction"
        " ToDoubleFunction",
        "applyAsInt": "DoubleToIntFunction IntBinaryOperator"
        " IntUnaryOperator LongToIntFunction ToIntBiFunction ToIntFunction",
        "applyAsLong": "DoubleToLongFunction IntToLongFunction"
        " LongBinaryOperator LongUnaryOperator ToLongBiFunction"
        " ToLongFunction",
    }
    found: dict[str, tuple[str, str]] = {}
    for method, names in groups.items():
        found.update((name, (_FUNCTION, method)) for name in names.split(" "))
    found["Runnable"] = (jdk.JAVA_LANG, "run")
    found["Callable"] = ("java.util.concurrent", "call")
    found["Comparator"] = ("java.util", "compare")
    return found


_JDK = _jdk_methods()


class _Facts:
    """What a file says about its names, made once for each file.

    Attributes:
        texts: The text of each token of the file.
        names: The JDK names the file's imports and package give.
        declared: The types the file declares, by simple name.
        methods: How many methods of each name the file declares.
    """

    def __init__(self, source: Source) -> None:
        unit = source.parsed.unit
        unit = cast(tree_decls.CompilationUnit, unit)
        self.texts = [token.text for token in source.parsed.tokens]
        self.names = jdk.JdkNames(unit, self.texts)
        self.declared: dict[str, list[tree_decls.TypeDecl]] = {}
        self.methods: Counter[str] = Counter()
        for found in nodes.below(unit):
            if isinstance(found, tree_decls.TypeDecl):
                name = self.texts[found.name]
                self.declared.setdefault(name, []).append(found)
            elif isinstance(found, tree_decls.MethodDecl):
                self.methods[self.texts[found.name]] += 1


class _LookupMixin:
    """Remember the facts of the file a rule judged last."""

    _seen: tuple[Source, _Facts] | None = None

    def _facts(self, source: Source) -> _Facts:
        seen = self._seen
        if seen is None or seen[0] is not source:
            seen = (source, _Facts(source))
            self._seen = seen
        return seen[1]


def _one_abstract(
    declaration: tree_decls.TypeDecl, texts: Sequence[str]
) -> str | None:
    # Give the name of the one abstract method of an interface body.
    if not isinstance(declaration, tree_decls.InterfaceDecl):
        return None
    found = [
        texts[member.name]
        for member in declaration.members
        if isinstance(member, tree_decls.MethodDecl) and member.body is None
    ]
    return found[0] if len(found) == 1 else None


def _jdk_method(parts: Sequence[str], facts: _Facts) -> str | None:
    # Give the method of the JDK interface a name refers to, if it does.
    entry = _JDK.get(parts[-1])
    if entry is None:
        return None
    if len(parts) > 1:
        return entry[1] if jdk.is_qualified_jdk_name(parts, entry[0]) else None
    return entry[1] if facts.names.is_jdk_name(parts[0], entry[0]) else None


def _interface_method(
    creation: tree_exprs.ClassCreation, facts: _Facts
) -> str | None:
    # Give the one method of the functional interface a creation names.
    declared = cast(tree_types.ClassType, creation.type)
    parts = [facts.texts[segment.name] for segment in declared.segments]
    method = _jdk_method(parts, facts)
    if method is not None or len(parts) > 1:
        return method
    found = facts.declared.get(parts[0], [])
    return _one_abstract(found[0], facts.texts) if len(found) == 1 else None


def _only_method(
    creation: tree_exprs.ClassCreation, name: str, texts: Sequence[str]
) -> tree_decls.MethodDecl | None:
    # Give the method of the body when it is the only member and has the
    # name.
    body = creation.body
    if body is None or len(body) != 1:
        return None
    member = body[0]
    if (
        isinstance(member, tree_decls.MethodDecl)
        and texts[member.name] == name
    ):
        return member
    return None


def _uses_own_object(method: tree_decls.MethodDecl, facts: _Facts) -> bool:
    # Say whether the body has `this`, `super` or a call of its own
    # method.
    texts = facts.texts[method.first : method.last + 1]
    if "this" in texts or "super" in texts:
        return True
    own = facts.texts[method.name]
    return any(
        isinstance(found, tree_exprs.UnqualifiedCall)
        and facts.texts[found.name] == own
        for found in nodes.below(method)
    )


def _pattern_names(node: tree_base.Node) -> tuple[int, ...]:
    # Give the name tokens a node declares as parameters or locals.
    if isinstance(node, tree_stmts.LocalVariableStatement):
        return tuple(item.name for item in node.declarators)
    named = (
        tree_types.Parameter,
        tree_types.TypePattern,
        tree_stmts.CatchClause,
        tree_stmts.ForEachStatement,
    )
    if isinstance(node, named):
        return (node.name,)
    if isinstance(node, tree_stmts.Resource) and node.name is not None:
        return (node.name,)
    return ()


def _declared_inside(
    method: tree_decls.MethodDecl, texts: Sequence[str]
) -> set[str]:
    # Give the names of the parameters and locals of the method.
    names = {texts[item.name] for item in method.parameters}
    for found in nodes.below(method):
        names.update(texts[token] for token in _pattern_names(found))
    return names


def _before(node: tree_base.Node, creation: tree_base.Node) -> bool:
    return node.first < creation.first


def _statement_names(
    statements: Sequence[tree_base.Node], creation: tree_base.Node
) -> tuple[int, ...]:
    # Give the locals declared before the creation by some statements.
    found: list[int] = []
    for statement in statements:
        if isinstance(statement, tree_stmts.LocalVariableStatement):
            found.extend(
                item.name
                for item in statement.declarators
                if _before(item, creation)
            )
    return tuple(found)


def _scope_names(
    scope: tree_base.Node, creation: tree_base.Node
) -> tuple[int, ...]:
    # Give the name tokens one enclosing node brings into scope.
    if isinstance(
        scope,
        (tree_decls.MethodDecl, tree_decls.ConstructorDecl, tree_exprs.Lambda),
    ):
        return tuple(item.name for item in scope.parameters)
    if isinstance(
        scope, (tree_stmts.ForEachStatement, tree_stmts.CatchClause)
    ):
        return (scope.name,)
    if isinstance(scope, tree_stmts.TryStatement):
        return _resource_names(scope, creation)
    return _statement_names(_statements_of(scope), creation)


def _statements_of(scope: tree_base.Node) -> Sequence[tree_base.Node]:
    # Give the statements a block, a switch or a for statement holds.
    if isinstance(scope, tree_stmts.Block):
        return scope.statements
    if isinstance(
        scope, (tree_stmts.SwitchStatement, tree_stmts.SwitchExpression)
    ):
        return list(
            itertools.chain.from_iterable(case.body for case in scope.cases)
        )
    return scope.init if isinstance(scope, tree_stmts.ForStatement) else ()


def _patterns_in(parts: Sequence[tree_base.Node]) -> tuple[int, ...]:
    # Give the names of the pattern variables written in some nodes.
    below = itertools.chain.from_iterable(
        (part, *nodes.below(part)) for part in parts
    )
    return tuple(
        found.name
        for found in below
        if isinstance(found, tree_types.TypePattern)
    )


def _tested_by(
    scope: tree_base.Node, creation: tree_base.Node
) -> tuple[tree_base.Node, ...]:
    # Give the parts of a node whose pattern variables reach the
    # creation.
    if isinstance(scope, tree_stmts.SwitchCase):
        parts = tuple(scope.labels)
    elif isinstance(scope, tree_exprs.AndChain):
        parts = tuple(scope.operands)
    elif isinstance(scope, (tree_stmts.IfBranch, tree_exprs.Conditional)):
        parts = (scope.condition,)
    else:
        parts = ()
    return tuple(part for part in parts if part.last < creation.first)


def _resource_names(
    scope: tree_stmts.TryStatement, creation: tree_base.Node
) -> tuple[int, ...]:
    # Give the resources declared before the creation.
    return tuple(
        item.name
        for item in scope.resources
        if item.name is not None and _before(item, creation)
    )


_BOUNDARIES = (
    tree_decls.MethodDecl,
    tree_decls.ConstructorDecl,
    tree_decls.CompactConstructorDecl,
    tree_decls.Initializer,
)


def _is_boundary(scope: tree_base.Node, creation: tree_base.Node) -> bool:
    # Say whether a node holds a method or a class body round a
    # creation.
    #
    # The arguments of an anonymous creation are not in its body.
    if isinstance(scope, (_BOUNDARIES, tree_decls.TypeDecl)):
        return True
    if not isinstance(scope, tree_exprs.ClassCreation) or not scope.body:
        return False
    return creation.first >= scope.body[0].first


def _nearest(
    parents: tuple[tree_base.Node, ...], creation: tree_base.Node
) -> tuple[tree_base.Node, ...]:
    # Keep the parents inside the nearest enclosing method or class
    # body.
    #
    # A creation always lies in a type, so a boundary always exists.
    index = max(
        position
        for position, scope in enumerate(parents)
        if _is_boundary(scope, creation)
    )
    if isinstance(parents[index], _BOUNDARIES):
        return parents[index:]
    return parents[index + 1 :]


def _in_scope(
    creation: tree_base.Node,
    parents: tuple[tree_base.Node, ...],
    texts: Sequence[str],
) -> set[str]:
    # Give the names of the parameters and locals in scope at a
    # creation.
    names: set[str] = set()
    for scope in _nearest(parents, creation):
        tokens = _scope_names(scope, creation) + _patterns_in(
            _tested_by(scope, creation)
        )
        names.update(texts[token] for token in tokens)
    return names


class Lambda001(_LookupMixin, base.NodeRule):
    """JAV-LAMBDA-001: an anonymous functional class is a lambda."""

    rule_id = "JAV-LAMBDA-001"
    node_types = (tree_exprs.ClassCreation,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        creation = cast(tree_exprs.ClassCreation, node)
        if creation.body is None or isinstance(
            parents[-1], tree_exprs.NewLink
        ):
            return base.Outcome()
        facts = self._facts(source)
        name = _interface_method(creation, facts)
        method = (
            None if name is None else _only_method(creation, name, facts.texts)
        )
        if method is None or _uses_own_object(method, facts):
            return base.report(())
        inside = _declared_inside(method, facts.texts)
        if inside & _in_scope(creation, parents, facts.texts):
            return base.report(())
        detail = "an anonymous class of a functional interface is not a lambda"
        return base.report((base.at_node(source, creation, detail),))


def _is_upper_name(node: tree_base.Node, texts: Sequence[str]) -> bool:
    # Say whether a node is a simple name that starts with a capital.
    return isinstance(node, tree_exprs.NameExpression) and ascii_text.is_upper(
        texts[node.name][0]
    )


def _same_names(
    arguments: Sequence[tree_base.Node],
    lambda_: tree_exprs.Lambda,
    texts: Sequence[str],
) -> bool:
    # Say whether the arguments are the parameters, unchanged and in
    # order.
    if len(arguments) != len(lambda_.parameters):
        return False
    return all(
        isinstance(argument, tree_exprs.NameExpression)
        and texts[argument.name] == texts[parameter.name]
        for argument, parameter in zip(
            arguments, lambda_.parameters, strict=True
        )
    )


def _declared_once(name: int, facts: _Facts) -> bool:
    # Say whether the file declares at most one method of a name.
    return facts.methods[facts.texts[name]] <= 1


def _is_upper_field(link: tree_base.Node, facts: _Facts) -> bool:
    # Say whether a link is a dot and a name that starts with a capital.
    return isinstance(link, tree_exprs.FieldLink) and ascii_text.is_upper(
        facts.texts[link.name][0]
    )


def _chain_arguments(
    body: tree_exprs.MemberChain, facts: _Facts
) -> Sequence[tree_base.Node] | None:
    # Give the arguments of a call on a capitalised name, or None.
    link = body.links[-1]
    if not isinstance(link, tree_exprs.CallLink):
        return None
    if not _is_upper_name(body.root, facts.texts):
        return None
    if not all(_is_upper_field(item, facts) for item in body.links[:-1]):
        return None
    return link.arguments if _declared_once(link.name, facts) else None


def _plain_creation(
    body: tree_exprs.ClassCreation, texts: Sequence[str]
) -> Sequence[tree_base.Node] | None:
    # Give the arguments of a creation of a capitalised type, no body.
    declared = cast(tree_types.ClassType, body.type)
    first = texts[declared.segments[0].name]
    if body.body is not None or not ascii_text.is_upper(first[0]):
        return None
    return body.arguments


def _arguments_of(
    body: tree_base.Node, facts: _Facts
) -> Sequence[tree_base.Node] | None:
    # Give the arguments of the call that is the whole body, if it is
    # one
    # of the three forms of the rule.
    if isinstance(body, tree_exprs.MemberChain):
        return _chain_arguments(body, facts)
    if isinstance(body, tree_exprs.ClassCreation):
        return _plain_creation(body, facts.texts)
    if isinstance(body, tree_exprs.UnqualifiedCall) and _declared_once(
        body.name, facts
    ):
        return body.arguments
    return None


class Lambda002(_LookupMixin, base.NodeRule):
    """JAV-LAMBDA-002: a lambda that passes on its parameters."""

    rule_id = "JAV-LAMBDA-002"
    node_types = (tree_exprs.Lambda,)

    @override
    def check_node(
        self,
        node: tree_base.Node,
        parents: tuple[tree_base.Node, ...],
        source: Source,
    ) -> base.Outcome:
        lambda_ = cast(tree_exprs.Lambda, node)
        facts = self._facts(source)
        arguments = _arguments_of(lambda_.body, facts)
        if arguments is None or not _same_names(
            arguments, lambda_, facts.texts
        ):
            return base.report(())
        detail = (
            "a lambda that only passes its parameters is a method reference"
        )
        return base.report((base.at_node(source, lambda_, detail),))


RULES: tuple[type[base.Rule], ...] = (Lambda001, Lambda002)
