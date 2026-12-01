# python-kind: library
"""Facts about scopes.

The names each scope binds, reads and leaves unused.

The module walks the syntax tree itself and never uses `symtable`. On
Python 3.14 an annotation has its own scope, so a forward reference is
not an undefined name there and is one on 3.12. Here a name is defined
when any statement of its scope binds it, wherever the statement is, so
every interpreter gives one answer (Python decision 005).

A name is looked up in its own scope, then in the enclosing function
scopes and the module, and then among the builtins. A class scope is
seen only from its own body. Names in string annotations count as uses
and are never reported as undefined.
"""

__all__ = [
    "analyse",
    "loop_closures",
    "reassigned_targets",
    "redefined",
    "undefined",
    "unused_imports",
    "unused_locals",
    "unused_loop_variables",
]

import ast
import itertools

from pythoncheck import scope_resolve
from pythoncheck.scope_model import (
    Analysis,
    Binding,
    Capture,
    FUNCTIONS,
    LOCAL_KINDS,
    LOOP_KINDS,
    REDEFINED_KINDS,
    Read,
    Reassignment,
    Redefinition,
    finish,
    place,
)

def analyse(module: ast.Module) -> Analysis:
    """Read a module and resolve every read in it.

    Args:
        module: The syntax tree of a file.

    Returns:
        The scopes, bindings and reads of the module.
    """
    return scope_resolve.analyse(module)


def is_used(facts: Analysis, binding: Binding) -> bool:
    """Say whether the name is of a binding read anywhere that resolves.

    Args:
        facts: The result of `analyse`.
        binding: The binding.

    Returns:
        True when the name is of a binding read anywhere that resolves
        to its scope.
    """
    return (binding.scope, binding.name) in facts.uses


def unused_imports(facts: Analysis) -> tuple[object, ...]:
    """Find the imports whose name is never read (SCOPE-001).

    A name listed in `__all__` counts as read. `__future__` imports are
    left out.

    Args:
        facts: The result of `analyse`.

    Returns:
        The bindings, in tree order.
    """
    return tuple(
        fact
        for fact in facts.bindings
        if fact.kind == "import"
        and not is_used(facts, fact)
        and not (fact.scope.kind == "module" and fact.name in facts.exported)
    )


def unused_locals(facts: Analysis) -> tuple[object, ...]:
    """Find the local variables of a function that are never read.

    (SCOPE-002).

    Names that start with an underscore are left out.

    Args:
        facts: The result of `analyse`.

    Returns:
        The bindings, in tree order.
    """
    return tuple(
        fact
        for fact in facts.bindings
        if fact.scope.kind == "function"
        and fact.kind in LOCAL_KINDS
        and not fact.name.startswith("_")
        and not is_used(facts, fact)
    )


def undefined(facts: Analysis) -> tuple[object, ...]:
    """Find the reads of a name that nothing defines (SCOPE-003).

    With a wildcard import the names are unknown, so none is reported.

    Args:
        facts: The result of `analyse`.

    Returns:
        The reads, in tree order.
    """
    if facts.wildcard:
        return ()
    return tuple(
        fact
        for fact in facts.reads
        if fact.status == "undefined"
        and fact.strict
    )


def read_between(facts: Analysis, first: Binding, second: Binding) -> bool:
    """Say whether the name is read after one binding takes effect.

    Args:
        facts: The result of `analyse`.
        first: The first one.
        second: The second one.

    Returns:
        True when the name is read after one binding takes effect and
        before the next.
    """
    found = facts.uses.get((first.scope, first.name), [])
    return any(first.after < place(raw.node) < second.after for raw in found)


def redefined(facts: Analysis) -> tuple[object, ...]:
    """Find names bound twice in one block with no read between.

    (SCOPE-004).

    Only two bindings of the same block are compared, so a name bound in
    both branches of an `if`, or in a `try` and its `except`, is not
    found.

    Args:
        facts: The result of `analyse`.

    Returns:
        The pairs, in tree order of the second binding.
    """
    groups: dict[str, object] = {}
    for binding in facts.bindings:
        key = (binding.scope, binding.name, binding.block)
        groups.setdefault(key, []).append(binding)
    found = []
    for group in groups.values():
        for first, second in zip(group, group[1:], strict=False):
            if {first.kind, second.kind} <= REDEFINED_KINDS:
                if not read_between(facts, first, second):
                    found.append(Redefinition(first, second))
    found.sort(key=lambda item: item.second.position)
    return tuple(found)


def inside(outer: ast.AST, node: ast.AST) -> bool:
    """Say whether a node starts inside the span of another.

    Args:
        outer: The outer.
        node: The syntax node.

    Returns:
        True when a node starts inside the span of another.
    """
    return place(outer) <= place(node) < finish(outer)


def loop_closures(facts: Analysis) -> tuple[object, ...]:
    """Find functions made in a loop that read its variable (SCOPE-005).

    A parameter with the same name, as in `lambda i=i: i`, hides the
    loop variable, so it is not found.

    Args:
        facts: The result of `analyse`.

    Returns:
        One capture for each function and loop variable, in tree order.
    """
    found: dict[str, object] = {}
    for read in facts.reads:
        capture = capture_of(read)
        if capture is not None:
            found.setdefault((capture.function, read.name), capture)
    return tuple(found.values())


def capture_of(read: Read) -> Capture | None:
    """Say whether a read is of a loop variable from inside a closure.

    Args:
        read: The read.

    Returns:
        True when a read is of a loop variable from inside a closure.
    """
    home = read.home
    if read.scope.kind not in FUNCTIONS or home in (None, read.scope):
        return None
    function = read.scope
    while function.parent is not home:
        function = function.parent
    for binding in home.bindings[read.name]:
        if binding.kind in LOOP_KINDS and in_loop(binding, function.node):
            return Capture(function.node, binding, read)
    return None


def in_loop(binding: Binding, function: ast.AST) -> bool:
    """Say whether a function is made inside the loop.

    Args:
        binding: The binding.
        function: The function definition.

    Returns:
        True when a function is made inside the loop that binds a loop
        variable.
    """
    if binding.kind == "comprehension":
        return inside(binding.scope.node, function)
    return in_statement(binding.statement, function)


def reassigned_targets(facts: Analysis) -> tuple[object, ...]:
    """Find loop variables bound again inside their own loop.

    (SCOPE-007).

    Args:
        facts: The result of `analyse`.

    Returns:
        The pairs, in tree order of the second binding.
    """
    loops = [loop for loop in facts.bindings if loop.kind == "for"]
    pairs = itertools.chain.from_iterable(
        [(loop, again) for again in loop.scope.bindings[loop.name]]
        for loop in loops
    )
    return tuple(
        Reassignment(loop, again)
        for loop, again in pairs
        if again is not loop and in_statement(loop.statement, again.node)
    )


def in_statement(loop: ast.AST, node: ast.AST) -> bool:
    """Say whether a node is inside the body or `else`.

    Args:
        loop: The loop.
        node: The syntax node.

    Returns:
        True when a node is inside the body or `else` of a loop
        statement.
    """
    return any(inside(item, node) for item in loop.body + loop.orelse)


def unused_loop_variables(facts: Analysis) -> tuple[object, ...]:
    """Find loop variables that are never read (SCOPE-008).

    A `for` variable counts as read when it is read after its target. A
    comprehension variable counts as read when anything reads it.

    Args:
        facts: The result of `analyse`.

    Returns:
        The bindings, in tree order.
    """
    return tuple(
        fact
        for fact in facts.bindings
        if fact.kind in LOOP_KINDS and not read_after(facts, fact)
    )


def read_after(facts: Analysis, binding: Binding) -> bool:
    """Say whether the name is.

    Args:
        facts: The result of `analyse`.
        binding: The binding.

    Returns:
        True when the name is of a loop variable read where it can still
        be seen.
    """
    found = facts.uses.get((binding.scope, binding.name), [])
    if binding.kind == "comprehension":
        return bool(found)
    return any(place(raw.node) > binding.position for raw in found)
