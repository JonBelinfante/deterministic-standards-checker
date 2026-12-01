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
    "Analysis",
    "Binding",
    "Capture",
    "Read",
    "Reassignment",
    "Redefinition",
    "Scope",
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
from dataclasses import dataclass, field
import sys
import warnings

from pythoncheck import standard

RECURSION_LIMIT = 20000
IMPLICIT = frozenset(
    {
        "__builtins__", "__cached__", "__class__", "__doc__", "__file__",
        "__loader__", "__module__", "__name__", "__package__", "__path__",
        "__qualname__", "__spec__",
    }
)
LOCAL_KINDS = frozenset(
    {
        "assign", "unpack", "annassign", "augassign", "walrus", "with",
        "except", "match",
    }
)
REDEFINED_KINDS = frozenset(
    {"assign", "unpack", "annassign", "walrus", "def", "class", "import"}
)
LOOP_KINDS = ("for", "comprehension")
FUNCTIONS = ("function", "lambda")
PARSE_FAULTS = (SyntaxError, ValueError, RecursionError, MemoryError)


@dataclass(eq=False)
class Scope:
    """A place where names are bound.

    Attributes:
        kind: "module", "class", "function", "lambda", "comprehension"
            or "type" (the scope of the type parameters of a
            definition).
        node: The syntax node that opens the scope.
        parent: The scope around it, or None for the module.
        bindings: The bindings by name, in the order they are made.
        declared_global: Names declared `global` in this scope.
        declared_nonlocal: Names declared `nonlocal` in this scope.
    """

    kind: str
    node: ast.AST
    parent: "Scope | None"
    bindings: dict[str, object] = field(default_factory=dict)
    declared_global: set[object] = field(default_factory=set)
    declared_nonlocal: set[object] = field(default_factory=set)


@dataclass(frozen=True, eq=False)
class Binding:
    """A place where a name is given a value.

    Attributes:
        name: The name.
        kind: "import", "future", "param", "assign", "unpack",
            "annassign", "augassign", "walrus", "for", "comprehension",
            "with", "except", "match", "def", "class", "alias",
            "typeparam" or "global".
        node: The node that carries the position of the binding.
        scope: The scope that holds the name.
        statement: The statement that makes the binding.
        block: The number of the list of statements it is in.
        after: The line and column where the binding takes effect, the
            end of its statement.
    """

    name: str
    kind: str
    node: ast.AST
    scope: Scope
    statement: ast.AST
    block: int
    after: tuple[object, ...]

    @property
    def position(self) -> tuple[object, ...]:
        """The line and column of the node.

        Returns:
            The result.
        """
        return place(self.node)


@dataclass(eq=False)
class Read:
    """A place where a name is used.

    Attributes:
        name: The name.
        node: The node that carries the position of the read.
        scope: The scope the read is in.
        strict: False for a name found in a string annotation.
        home: The scope that binds the name, or None.
        status: "scope" when a scope binds it, "builtin" when it is a
            builtin or an implicit name, and "undefined" otherwise.
    """

    name: str
    node: ast.AST
    scope: Scope
    strict: bool
    home: "Scope | None" = None
    status: str = "undefined"


@dataclass(frozen=True)
class Analysis:
    """The result of reading a module.

    Attributes:
        scopes: Every scope, in tree order, the module first.
        bindings: Every binding, in tree order.
        reads: Every read, in tree order.
        uses: The reads by (home scope, name).
        exported: The names listed in `__all__`.
        wildcard: Whether a `from x import *` was found.
    """

    scopes: tuple[object, ...]
    bindings: tuple[object, ...]
    reads: tuple[object, ...]
    uses: dict[str, object]
    exported: frozenset[object]
    wildcard: bool


@dataclass(frozen=True)
class Redefinition:
    """A name bound twice in one block with no use between.

    Attributes:
        first: The first binding.
        second: The binding that replaces it.
    """

    first: Binding
    second: Binding


@dataclass(frozen=True)
class Capture:
    """A function made in a loop that reads the loop variable.

    Attributes:
        function: The function or lambda node.
        loop: The binding of the loop variable.
        read: The first read of it inside the function.
    """

    function: ast.AST
    loop: Binding
    read: Read


@dataclass(frozen=True)
class Reassignment:
    """A loop variable bound again inside its own loop.

    Attributes:
        loop: The binding of the loop variable.
        again: The binding inside the loop body.
    """

    loop: Binding
    again: Binding


def place(node: ast.AST) -> tuple[object, ...]:
    """Give the line and column where a node starts.

    Args:
        node: The syntax node.

    Returns:
        The line and column where a node starts.
    """
    return (node.lineno, node.col_offset)


def finish(node: ast.AST) -> tuple[object, ...]:
    """Give the line and column where a node ends.

    Args:
        node: The syntax node.

    Returns:
        The line and column where a node ends.
    """
    return (node.end_lineno, node.end_col_offset)


def all_arguments(arguments: ast.arguments) -> list[object]:
    """List every parameter of a signature, in the order it is written.

    Args:
        arguments: The arguments.

    Returns:
        Every parameter of a signature, in the order it is written.
    """
    found = arguments.posonlyargs + arguments.args
    found = found + [arguments.vararg] + arguments.kwonlyargs
    return [item for item in found + [arguments.kwarg] if item is not None]


class Builder(ast.NodeVisitor):
    """Walk a module once and note its scopes, bindings and reads."""

    def __init__(self, module: ast.Module) -> None:
        """Start with the module scope open.

        Args:
            module: The syntax tree of a file.
        """
        self.scopes: list[object] = []
        self.bindings: list[object] = []
        self.reads: list[object] = []
        self.scope: Scope | None = None
        self.scope = self.enter("module", module)
        self.blocks = 0
        self.block = 0
        self.statement: ast.AST = module
        self.annotation = 0
        self.wildcard = False

    def enter(self, kind: str, node: ast.AST) -> Scope:
        """Open a scope inside the current one and make it current.

        Args:
            kind: The kind.
            node: The syntax node.

        Returns:
            The result.
        """
        scope = Scope(kind, node, self.scope)
        self.scopes.append(scope)
        self.scope = scope
        return scope

    def read(self, name: str, node: ast.AST, strict: bool = True) -> None:
        """Note that a name is read here.

        Args:
            name: The name.
            node: The syntax node.
            strict: The strict.
        """
        self.reads.append(Read(name, node, self.scope, strict))

    def bind(self, name: str, kind: str, node: ast.AST) -> None:
        """Note that a name is bound here, in the scope that owns it.

        Args:
            name: The name.
            kind: The kind.
            node: The syntax node.
        """
        scope = self.scope
        if name in scope.declared_nonlocal:
            return
        if name in scope.declared_global:
            scope, kind = self.scopes[0], "global"
        while kind == "walrus" and scope.kind == "comprehension":
            scope = scope.parent
        binding = Binding(
            name, kind, node, scope, self.statement, self.block,
            finish(self.statement),
        )
        scope.bindings.setdefault(name, []).append(binding)
        self.bindings.append(binding)

    def bind_target(self, target: ast.AST, kind: str, nested: bool = False):
        """Bind the names of an assignment target, or read what it uses.

        Args:
            target: The assignment target.
            kind: The kind.
            nested: The nested.
        """
        if isinstance(target, ast.Name):
            plain = kind == "assign" and nested
            self.bind(target.id, "unpack" if plain else kind, target)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for item in target.elts:
                self.bind_target(item, kind, True)
        elif isinstance(target, ast.Starred):
            self.bind_target(target.value, kind, True)
        else:
            self.visit(target)

    def generic_visit(self, node: ast.AST) -> None:
        """Visit every field of a node.

        Args:
            node: The syntax node.
        """
        for _, value in ast.iter_fields(node):
            self.visit_value(value)

    def visit_value(self, value: object) -> None:
        """Visit a node, or each item of a list.

        Args:
            value: The value.
        """
        if isinstance(value, ast.AST):
            self.visit(value)
        elif isinstance(value, list) and value:
            if isinstance(value[0], ast.stmt):
                self.run_block(value)
            else:
                for item in value:
                    self.visit_value(item)

    def run_block(self, statements: list[object]) -> None:
        """Visit a list of statements as one numbered block.

        Args:
            statements: The statements.
        """
        saved = (self.block, self.statement)
        self.blocks += 1
        self.block = self.blocks
        for statement in statements:
            self.statement = statement
            self.visit(statement)
        self.block, self.statement = saved

    def visit_Name(self, node: ast.Name) -> None:
        """A name is read here.

        Targets are bound by `bind_target`.

        Args:
            node: The syntax node.
        """
        self.read(node.id, node)

    def visit_Import(self, node: ast.Import) -> None:
        """Bind the first part of each dotted name, or its alias.

        Args:
            node: The syntax node.
        """
        for alias in node.names:
            name = alias.asname or alias.name.split(".")[0]
            self.bind(name, "import", alias)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        """Bind each imported name, or note a wildcard.

        Args:
            node: The syntax node.
        """
        kind = "future" if node.module == "__future__" else "import"
        for alias in node.names:
            if alias.name == "*":
                self.wildcard = True
            else:
                self.bind(alias.asname or alias.name, kind, alias)

    def visit_Assign(self, node: ast.Assign) -> None:
        """Read the value, then bind the targets.

        Args:
            node: The syntax node.
        """
        self.visit(node.value)
        for target in node.targets:
            self.bind_target(target, "assign")

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        """Bind a target that has a value.

        A bare annotation binds nothing.

        Args:
            node: The syntax node.
        """
        self.annotate(node.annotation)
        if node.value is not None:
            self.visit(node.value)
            self.bind_target(node.target, "annassign")
        elif not isinstance(node.target, ast.Name):
            self.visit(node.target)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        """An augmented assignment reads its target and binds it again.

        Args:
            node: The syntax node.
        """
        self.visit(node.value)
        if isinstance(node.target, ast.Name):
            self.read(node.target.id, node.target)
        self.bind_target(node.target, "augassign")

    def visit_NamedExpr(self, node: ast.NamedExpr) -> None:
        """Read the value, then bind the name.

        Args:
            node: The syntax node.
        """
        self.visit(node.value)
        self.bind_target(node.target, "walrus")

    def visit_For(self, node: ast.For) -> None:
        """Read the iterable, bind the target, then walk the bodies.

        Args:
            node: The syntax node.
        """
        self.visit(node.iter)
        self.bind_target(node.target, "for")
        self.visit_value(node.body)
        self.visit_value(node.orelse)

    visit_AsyncFor = visit_For

    def visit_With(self, node: ast.With) -> None:
        """Read each context and bind its `as` target.

        Args:
            node: The syntax node.
        """
        for item in node.items:
            self.visit(item.context_expr)
            if item.optional_vars is not None:
                self.bind_target(item.optional_vars, "with")
        self.visit_value(node.body)

    visit_AsyncWith = visit_With

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        """Read the exception type and bind the `as` name.

        Args:
            node: The syntax node.
        """
        if node.type is not None:
            self.visit(node.type)
        if node.name:
            self.bind(node.name, "except", node)
        self.visit_value(node.body)

    def visit_Global(self, node: ast.Global) -> None:
        """Note the names that this scope shares with the module.

        Args:
            node: The syntax node.
        """
        self.scope.declared_global.update(node.names)

    def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
        """Note the names that this scope shares with a function around.

        Args:
            node: The syntax node.
        """
        self.scope.declared_nonlocal.update(node.names)

    def annotate(self, node: ast.AST | None) -> None:
        """Visit an annotation, where a string is read as an expression.

        Args:
            node: The syntax node.
        """
        if node is not None:
            self.annotation += 1
            self.visit(node)
            self.annotation -= 1

    def visit_Constant(self, node: ast.Constant) -> None:
        """A string inside an annotation may name something.

        Args:
            node: The syntax node.
        """
        if self.annotation and isinstance(node.value, str):
            for name in string_names(node.value):
                self.read(name, node, strict=False)

    def open_type_scope(self, node: ast.AST) -> None:
        """Open the scope of the type parameters of a definition.

        Args:
            node: The syntax node.
        """
        if node.type_params:
            self.enter("type", node)
            self.visit_value(node.type_params)

    def visit_TypeVar(self, node: ast.TypeVar) -> None:
        """Bind a type parameter, then read its bound and default.

        Args:
            node: The syntax node.
        """
        self.bind(node.name, "typeparam", node)
        self.generic_visit(node)

    visit_ParamSpec = visit_TypeVar
    visit_TypeVarTuple = visit_TypeVar

    def visit_TypeAlias(self, node: ast.TypeAlias) -> None:
        """Bind the alias, and read its value with its type parameters.

        Args:
            node: The syntax node.
        """
        outer = self.scope
        self.bind_target(node.name, "alias")
        self.open_type_scope(node)
        self.visit(node.value)
        self.scope = outer

    def visit_defaults(self, arguments: ast.arguments) -> None:
        """Read the defaults of a signature, in the scope around it.

        Args:
            arguments: The arguments.
        """
        for default in arguments.defaults + arguments.kw_defaults:
            self.visit_value(default)

    def bind_parameters(self, arguments: ast.arguments) -> None:
        """Bind every parameter in the scope that is open.

        Args:
            arguments: The arguments.
        """
        for item in all_arguments(arguments):
            self.bind(item.arg, "param", item)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        """Bind the name, read the signature, and walk the body.

        Args:
            node: The syntax node.
        """
        outer = self.scope
        self.bind(node.name, "def", node)
        self.visit_value(node.decorator_list)
        self.open_type_scope(node)
        self.visit_defaults(node.args)
        for item in all_arguments(node.args):
            self.annotate(item.annotation)
        self.annotate(node.returns)
        self.enter("function", node)
        self.bind_parameters(node.args)
        self.visit_value(node.body)
        self.scope = outer

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node: ast.Lambda) -> None:
        """Read the defaults outside, then the body inside.

        Args:
            node: The syntax node.
        """
        outer = self.scope
        self.visit_defaults(node.args)
        self.enter("lambda", node)
        self.bind_parameters(node.args)
        self.visit(node.body)
        self.scope = outer

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Bind the name, read the bases, and walk the body.

        Args:
            node: The syntax node.
        """
        outer = self.scope
        self.bind(node.name, "class", node)
        self.visit_value(node.decorator_list)
        self.open_type_scope(node)
        self.visit_value(node.bases)
        self.visit_value(node.keywords)
        self.enter("class", node)
        self.visit_value(node.body)
        self.scope = outer

    def comprehension(self, node: ast.AST, parts: list[object]) -> None:
        """Walk a comprehension.

        Its first iterable is read outside it.

        Args:
            node: The syntax node.
            parts: The parts.
        """
        outer = self.scope
        self.visit(node.generators[0].iter)
        self.enter("comprehension", node)
        for index, generator in enumerate(node.generators):
            if index:
                self.visit(generator.iter)
            self.bind_target(generator.target, "comprehension")
            self.visit_value(generator.ifs)
        for part in parts:
            self.visit(part)
        self.scope = outer

    def visit_ListComp(self, node: ast.ListComp) -> None:
        """Walk a list comprehension.

        Args:
            node: The syntax node.
        """
        self.comprehension(node, [node.elt])

    visit_SetComp = visit_ListComp
    visit_GeneratorExp = visit_ListComp

    def visit_DictComp(self, node: ast.DictComp) -> None:
        """Walk a dictionary comprehension.

        Args:
            node: The syntax node.
        """
        self.comprehension(node, [node.key, node.value])

    def pattern(self, node: ast.AST, name: str | None) -> None:
        """Bind the name that a pattern captures, then walk the pattern.

        Args:
            node: The syntax node.
            name: The name.
        """
        if name:
            self.bind(name, "match", node)
        self.generic_visit(node)

    def visit_MatchAs(self, node: ast.MatchAs) -> None:
        """Bind the name of an `as` pattern.

        Args:
            node: The syntax node.
        """
        self.pattern(node, node.name)

    def visit_MatchStar(self, node: ast.MatchStar) -> None:
        """Bind the name of a star pattern.

        Args:
            node: The syntax node.
        """
        self.pattern(node, node.name)

    def visit_MatchMapping(self, node: ast.MatchMapping) -> None:
        """Bind the rest name of a mapping pattern.

        Args:
            node: The syntax node.
        """
        self.pattern(node, node.rest)


def string_names(text: str) -> list[object]:
    """List the names in a string that is read as an expression.

    A string that is not an expression gives no names. Warnings are
    discarded.

    Args:
        text: The text.

    Returns:
        The names in a string that is read as an expression.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(text.strip(), mode="eval")
        except PARSE_FAULTS:
            return []
    return [
        number.id for number in ast.walk(tree) if isinstance(number, ast.Name)
    ]


def lookup(scope: Scope, name: str) -> Scope | None:
    """Find the scope that binds a name for a read in a scope.

    Args:
        scope: The scope.
        name: The name.

    Returns:
        The scope that binds a name for a read in a scope.
    """
    if name in scope.declared_global:
        root = scopes_root(scope)
        return root if name in root.bindings else None
    current = scope.parent if name in scope.declared_nonlocal else scope
    previous = None
    while current is not None:
        if sees(current, scope, previous) and name in current.bindings:
            return current
        previous, current = current, current.parent
    return None


def scopes_root(scope: Scope) -> Scope:
    """Find the module scope.

    Args:
        scope: The scope.

    Returns:
        The module scope.
    """
    while scope.parent is not None:
        scope = scope.parent
    return scope


def sees(current: Scope, start: Scope, previous: Scope | None) -> bool:
    """Can a read that starts in one scope see the names of another?.

    A class scope is seen from its own body, and from the scope of its
    type parameters, and from nowhere else.

    Args:
        current: The current.
        start: The place to start from.
        previous: The previous.

    Returns:
        True when it is, and False when it is not.
    """
    if current.kind != "class" or current is start:
        return True
    return previous is start and start.kind == "type"


def resolve(read: Read) -> None:
    """Find where a read's name is bound.

    Args:
        read: The read.
    """
    read.home = lookup(read.scope, read.name)
    if read.home is not None:
        read.status = "scope"
    elif read.name in standard.BUILTINS_UNION or read.name in IMPLICIT:
        read.status = "builtin"


def exported(module: ast.Module) -> frozenset[object]:
    """Collect the names in the `__all__` of a module.

    Args:
        module: The syntax tree of a file.

    Returns:
        The names in the `__all__` of a module.
    """
    names = set()
    for statement in module.body:
        value = all_value(statement)
        if isinstance(value, (ast.List, ast.Tuple)):
            names.update(strings(value.elts))
    return frozenset(names)


def all_value(statement: ast.AST) -> ast.AST | None:
    """Give the value assigned to `__all__` by a statement, if any.

    Args:
        statement: The statement.

    Returns:
        The value assigned to `__all__` by a statement, if any.
    """
    if isinstance(statement, ast.Assign):
        targets = statement.targets
    elif isinstance(statement, (ast.AugAssign, ast.AnnAssign)):
        targets = [statement.target]
    else:
        return None
    named = any(
        isinstance(target, ast.Name)
        and target.id == "__all__"
        for target in targets
    )
    return statement.value if named else None


def strings(items: list[object]) -> list[object]:
    """List the text of the string constants among some nodes.

    Args:
        items: The items.

    Returns:
        The text of the string constants among some nodes.
    """
    return [
        item.value
        for item in items
        if isinstance(item, ast.Constant) and isinstance(item.value, str)
    ]


def analyse(module: ast.Module) -> Analysis:
    """Read a module and say what each scope binds and reads.

    Args:
        module: The syntax tree of a file.

    Returns:
        The scopes, bindings and reads, with each read resolved.
    """
    limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(limit, RECURSION_LIMIT))
    try:
        builder = Builder(module)
        builder.visit(module)
    finally:
        sys.setrecursionlimit(limit)
    uses: dict[str, object] = {}
    for read in builder.reads:
        resolve(read)
        if read.home is not None:
            uses.setdefault((read.home, read.name), []).append(read)
    return Analysis(
        tuple(builder.scopes), tuple(builder.bindings),
        tuple(builder.reads), uses, exported(module), builder.wildcard,
    )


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
    return tuple(
        Reassignment(loop, again)
        for loop in facts.bindings
        if loop.kind == "for"
        for again in loop.scope.bindings[loop.name]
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
