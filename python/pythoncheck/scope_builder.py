# python-kind: library
"""Facts about scopes: the reader that walks a module once.

The reader notes each scope, binding and read of a module. It walks the
syntax tree itself and never uses `symtable` (see `scopes.py`).
"""

__all__ = ["Builder", "string_names"]

import ast
import warnings

from pythoncheck.scope_model import (
    Binding,
    PARSE_FAULTS,
    Read,
    Scope,
    all_arguments,
    finish,
)

COMPREHENSION = "comprehension"


class StatementMixin:
    """The reading of statements that bind a name."""

    def _visit_import(self, node: ast.Import) -> None:
        # Bind the first part of each dotted name, or its alias.
        for alias in node.names:
            name = alias.asname or alias.name.split(".")[0]
            self._bind(name, "import", alias)

    def _visit_import_from(self, node: ast.ImportFrom) -> None:
        # Bind each imported name, or note a wildcard.
        kind = "future" if node.module == "__future__" else "import"
        for alias in node.names:
            if alias.name == "*":
                self.wildcard = True
            else:
                self._bind(alias.asname or alias.name, kind, alias)

    def _visit_assign(self, node: ast.Assign) -> None:
        # Read the value, then bind the targets.
        self.visit(node.value)
        for target in node.targets:
            self._bind_target(target, "assign")

    def _visit_ann_assign(self, node: ast.AnnAssign) -> None:
        # Bind a target that has a value. A bare annotation binds
        # nothing.
        self._annotate(node.annotation)
        if node.value is not None:
            self.visit(node.value)
            self._bind_target(node.target, "annassign")
        elif not isinstance(node.target, ast.Name):
            self.visit(node.target)

    def _visit_aug_assign(self, node: ast.AugAssign) -> None:
        # An augmented assignment reads its target and binds it again.
        self.visit(node.value)
        if isinstance(node.target, ast.Name):
            self._read(node.target.id, node.target)
        self._bind_target(node.target, "augassign")

    def _visit_named_expr(self, node: ast.NamedExpr) -> None:
        # Read the value, then bind the name.
        self.visit(node.value)
        self._bind_target(node.target, "walrus")

    def _visit_for(self, node: ast.For) -> None:
        # Read the iterable, bind the target, then walk the bodies.
        self.visit(node.iter)
        self._bind_target(node.target, "for")
        self._visit_value(node.body)
        self._visit_value(node.orelse)

    _visit_async_for = _visit_for

    def _visit_with(self, node: ast.With) -> None:
        # Read each context and bind its `as` target.
        for item in node.items:
            self.visit(item.context_expr)
            if item.optional_vars is not None:
                self._bind_target(item.optional_vars, "with")
        self._visit_value(node.body)

    _visit_async_with = _visit_with

    def _visit_except_handler(self, node: ast.ExceptHandler) -> None:
        # Read the exception type and bind the `as` name.
        if node.type is not None:
            self.visit(node.type)
        if node.name:
            self._bind(node.name, "except", node)
        self._visit_value(node.body)

    def _visit_global(self, node: ast.Global) -> None:
        # Note the names that this scope shares with the module.
        self.scope.declared_global.update(node.names)

    def _visit_nonlocal(self, node: ast.Nonlocal) -> None:
        # Note the names that this scope shares with a function around.
        self.scope.declared_nonlocal.update(node.names)


class DefinitionMixin:
    """The reading of functions, classes and type parameters."""

    def _open_type_scope(self, node: ast.AST) -> None:
        # Open the scope of the type parameters of a definition.
        if node.type_params:
            self._enter("type", node)
            self._visit_value(node.type_params)

    def _visit_type_var(self, node: ast.TypeVar) -> None:
        # Bind a type parameter, then read its bound and default.
        self._bind(node.name, "typeparam", node)
        self._generic_visit(node)

    _visit_param_spec = _visit_type_var

    _visit_type_var_tuple = _visit_type_var

    def _visit_type_alias(self, node: ast.TypeAlias) -> None:
        # Bind the alias, and read its value with its type parameters.
        outer = self.scope
        self._bind_target(node.name, "alias")
        self._open_type_scope(node)
        self.visit(node.value)
        self.scope = outer

    def _visit_defaults(self, arguments: ast.arguments) -> None:
        # Read the defaults of a signature, in the scope around it.
        for default in arguments.defaults + arguments.kw_defaults:
            self._visit_value(default)

    def _bind_parameters(self, arguments: ast.arguments) -> None:
        # Bind every parameter in the scope that is open.
        for item in all_arguments(arguments):
            self._bind(item.arg, "param", item)

    def _visit_function_def(self, node: ast.FunctionDef) -> None:
        # Bind the name, read the signature, and walk the body.
        outer = self.scope
        self._bind(node.name, "def", node)
        self._visit_value(node.decorator_list)
        self._open_type_scope(node)
        self._visit_defaults(node.args)
        for item in all_arguments(node.args):
            self._annotate(item.annotation)
        self._annotate(node.returns)
        self._enter("function", node)
        self._bind_parameters(node.args)
        self._visit_value(node.body)
        self.scope = outer

    _visit_async_function_def = _visit_function_def

    def _visit_lambda(self, node: ast.Lambda) -> None:
        # Read the defaults outside, then the body inside.
        outer = self.scope
        self._visit_defaults(node.args)
        self._enter("lambda", node)
        self._bind_parameters(node.args)
        self.visit(node.body)
        self.scope = outer

    def _visit_class_def(self, node: ast.ClassDef) -> None:
        # Bind the name, read the bases, and walk the body.
        outer = self.scope
        self._bind(node.name, "class", node)
        self._visit_value(node.decorator_list)
        self._open_type_scope(node)
        self._visit_value(node.bases)
        self._visit_value(node.keywords)
        self._enter("class", node)
        self._visit_value(node.body)
        self.scope = outer


class ExpressionMixin:
    """The reading of comprehensions and patterns."""

    def _comprehension(self, node: ast.AST, parts: list[object]) -> None:
        # Walk a comprehension. Its first iterable is read outside it.
        outer = self.scope
        self.visit(node.generators[0].iter)
        self._enter(COMPREHENSION, node)
        for index, generator in enumerate(node.generators):
            if index:
                self.visit(generator.iter)
            self._bind_target(generator.target, COMPREHENSION)
            self._visit_value(generator.ifs)
        for part in parts:
            self.visit(part)
        self.scope = outer

    def _visit_list_comp(self, node: ast.ListComp) -> None:
        # Walk a list comprehension.
        self._comprehension(node, [node.elt])

    _visit_set_comp = _visit_list_comp

    _visit_generator_exp = _visit_list_comp

    def _visit_dict_comp(self, node: ast.DictComp) -> None:
        # Walk a dictionary comprehension.
        self._comprehension(node, [node.key, node.value])

    def _pattern(self, node: ast.AST, name: str | None) -> None:
        # Bind the name that a pattern captures, then walk the pattern.
        if name:
            self._bind(name, "match", node)
        self._generic_visit(node)

    def _visit_match_as(self, node: ast.MatchAs) -> None:
        # Bind the name of an `as` pattern.
        self._pattern(node, node.name)

    def _visit_match_star(self, node: ast.MatchStar) -> None:
        # Bind the name of a star pattern.
        self._pattern(node, node.name)

    def _visit_match_mapping(self, node: ast.MatchMapping) -> None:
        # Bind the rest name of a mapping pattern.
        self._pattern(node, node.rest)


class Builder(StatementMixin, DefinitionMixin, ExpressionMixin):
    """Walk a module once and note its scopes, bindings and reads.

    Attributes:
        handlers: The method that reads each class of node.
        scopes: Every scope, in tree order.
        bindings: Every binding, in tree order.
        reads: Every read, in tree order.
        scope: The scope that is open.
        statement: The statement that is read now.
        blocks: How many lists of statements have been numbered.
        block: The number of the list of statements that is read now.
        annotation: How deep inside an annotation the reading is.
        wildcard: Whether a `from x import *` was found.
    """

    def __init__(self, module: ast.Module) -> None:
        """Start with the module scope open.

        Args:
            module: The syntax tree of a file.
        """
        self.handlers = self._make_handlers()
        self.scopes: list[object] = []
        self.bindings: list[object] = []
        self.reads: list[object] = []
        self.scope: Scope | None = None
        self.scope = self._enter("module", module)
        self.blocks = 0
        self.block = 0
        self.statement: ast.AST = module
        self.annotation = 0
        self.wildcard = False

    def _enter(self, kind: str, node: ast.AST) -> Scope:
        # Open a scope inside the current one and make it current.
        scope = Scope(kind, node, self.scope)
        self.scopes.append(scope)
        self.scope = scope
        return scope

    def _read(
        self, name: str, node: ast.AST, *, strict: bool = True
    ) -> None:
        # Note that a name is read here.
        self.reads.append(Read(name, node, self.scope, strict))

    def _bind(self, name: str, kind: str, node: ast.AST) -> None:
        # Note that a name is bound here, in the scope that owns it.
        scope = self.scope
        if name in scope.declared_nonlocal:
            return
        if name in scope.declared_global:
            scope, kind = self.scopes[0], "global"
        while kind == "walrus" and scope.kind == COMPREHENSION:
            scope = scope.parent
        binding = Binding(
            name, kind, node, scope, self.statement, self.block,
            finish(self.statement),
        )
        scope.bindings.setdefault(name, []).append(binding)
        self.bindings.append(binding)

    def _bind_target(
        self, target: ast.AST, kind: str, *, nested: bool = False
    ) -> None:
        # Bind the names of an assignment target, or read what it uses.
        if isinstance(target, ast.Name):
            plain = kind == "assign" and nested
            self._bind(target.id, "unpack" if plain else kind, target)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for item in target.elts:
                self._bind_target(item, kind, nested=True)
        elif isinstance(target, ast.Starred):
            self._bind_target(target.value, kind, nested=True)
        else:
            self.visit(target)

    def visit(self, node: ast.AST) -> None:
        """Visit a node with the handler for its class.

        Args:
            node: The node to visit.
        """
        self.handlers.get(type(node), self._generic_visit)(node)

    def _generic_visit(self, node: ast.AST) -> None:
        # Visit every field of a node.
        for _, value in ast.iter_fields(node):
            self._visit_value(value)

    def _visit_value(self, value: object) -> None:
        # Visit a node, or each item of a list.
        if isinstance(value, ast.AST):
            self.visit(value)
        elif isinstance(value, list) and value:
            if isinstance(value[0], ast.stmt):
                self._run_block(value)
            else:
                for item in value:
                    self._visit_value(item)

    def _run_block(self, statements: list[object]) -> None:
        # Visit a list of statements as one numbered block.
        saved = (self.block, self.statement)
        self.blocks += 1
        self.block = self.blocks
        for statement in statements:
            self.statement = statement
            self.visit(statement)
        self.block, self.statement = saved

    def _annotate(self, node: ast.AST | None) -> None:
        # Visit an annotation, where a string is read as an expression.
        if node is not None:
            self.annotation += 1
            self.visit(node)
            self.annotation -= 1

    def _visit_name(self, node: ast.Name) -> None:
        # A name is read here. Targets are bound by `bind_target`.
        self._read(node.id, node)

    def _visit_constant(self, node: ast.Constant) -> None:
        # A string inside an annotation may name something.
        if self.annotation and isinstance(node.value, str):
            for name in string_names(node.value):
                self._read(name, node, strict=False)

    def _make_handlers(self) -> dict[type[ast.AST], object]:
        # Map each class of node to the method that reads it.
        return {
            ast.Name: self._visit_name,
            ast.Import: self._visit_import,
            ast.ImportFrom: self._visit_import_from,
            ast.Assign: self._visit_assign,
            ast.AnnAssign: self._visit_ann_assign,
            ast.AugAssign: self._visit_aug_assign,
            ast.NamedExpr: self._visit_named_expr,
            ast.For: self._visit_for,
            ast.AsyncFor: self._visit_async_for,
            ast.With: self._visit_with,
            ast.AsyncWith: self._visit_async_with,
            ast.ExceptHandler: self._visit_except_handler,
            ast.Global: self._visit_global,
            ast.Nonlocal: self._visit_nonlocal,
            ast.Constant: self._visit_constant,
            ast.TypeVar: self._visit_type_var,
            ast.ParamSpec: self._visit_param_spec,
            ast.TypeVarTuple: self._visit_type_var_tuple,
            ast.TypeAlias: self._visit_type_alias,
            ast.FunctionDef: self._visit_function_def,
            ast.AsyncFunctionDef: self._visit_async_function_def,
            ast.Lambda: self._visit_lambda,
            ast.ClassDef: self._visit_class_def,
            ast.ListComp: self._visit_list_comp,
            ast.SetComp: self._visit_set_comp,
            ast.GeneratorExp: self._visit_generator_exp,
            ast.DictComp: self._visit_dict_comp,
            ast.MatchAs: self._visit_match_as,
            ast.MatchStar: self._visit_match_star,
            ast.MatchMapping: self._visit_match_mapping,
        }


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
