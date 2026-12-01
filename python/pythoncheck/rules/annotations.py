# python-kind: library
"""The typing rules (TYPE).

They judge the annotations of public functions, the forms of a type,
type aliases, string annotations, type comments and optional parameters.
"""

__all__ = [
    "BuiltinGenerics",
    "NoAnyInSignatures",
    "NoImplicitOptional",
    "NoStringAnnotations",
    "NoTypeComments",
    "ParameterisedGenerics",
    "PublicParametersAnnotated",
    "PublicReturnsAnnotated",
    "RULES",
    "TypeAliasSyntax",
]

import ast
import itertools

from pythoncheck import literals, names, nodes, publicity, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
SELF_NAMES = ("self", "cls")
TYPING_MODULES = frozenset({"typing", "typing_extensions"})
TYPE_FACTORY_CALLS = frozenset({"TypeVar", "ParamSpec", "TypeVarTuple"})
BUILTIN_TYPES = frozenset(
    {"int", "str", "float", "bool", "bytes", "complex", "object", "list",
     "dict", "set", "frozenset", "tuple", "type"}
)
ALIAS_BASES = standard.BARE_GENERICS | standard.TYPING_NAMES | {
    "Literal", "Annotated", "ClassVar", "Final", "Awaitable", "Coroutine",
    "AsyncIterator", "AsyncIterable", "MutableMapping", "MutableSequence",
}


def public_functions(tree: ast.Module) -> list[ast.AST]:
    """List the public functions and methods of a module.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The public functions and methods of a module.
    """
    return [
        item.node for item in publicity.definitions(tree)
        if item.public and item.kind != "class"
    ]


def parameters(function: ast.AST) -> list[ast.arg]:
    """List every parameter of a function, in the order written.

    Args:
        function: The function definition.

    Returns:
        Every parameter of a function, in the order written.
    """
    arguments = function.args
    found = arguments.posonlyargs + arguments.args
    found = found + [arguments.vararg] + arguments.kwonlyargs
    return [item for item in found + [arguments.kwarg] if item is not None]


class PublicParametersAnnotated(base.TreeRule):
    """TYPE-001: a public function annotates every parameter."""

    rule_id = "PYT-TYPE-001"
    profiles = ("S", "L")

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each parameter of a public function with no type.

        A first `self` or `cls` is left out.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each parameter of a public function with no type.
        """
        found = []
        for function in public_functions(tree):
            items = parameters(function)
            if items and items[0].arg in SELF_NAMES and (
                items[0] in function.args.posonlyargs + function.args.args
            ):
                items = items[1:]
            found += [
                base.at_node(source, item, "a parameter with no annotation")
                for item in items if item.annotation is None
            ]
        return base.Outcome(True, tuple(found))


class PublicReturnsAnnotated(base.TreeRule):
    """TYPE-002: every public function has a return annotation."""

    rule_id = "PYT-TYPE-002"
    profiles = ("S", "L")

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each public function with no return annotation.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each public function with no return annotation.
        """
        return base.Outcome(True, tuple(
            base.at_node(source, function, "a function with no return "
                         "annotation")
            for function in public_functions(tree)
            if function.returns is None
        ))


def is_any(node: ast.AST) -> bool:
    """Say whether a node is the name `Any`, or `typing.Any`.

    Args:
        node: The syntax node.

    Returns:
        True when a node is the name `Any`, or `typing.Any`.
    """
    if isinstance(node, ast.Name):
        return node.id == "Any"
    return isinstance(node, ast.Attribute) and node.attr == "Any"


class NoAnyInSignatures(base.TreeRule):
    """TYPE-003: no `Any` in the signature of a public function."""

    rule_id = "PYT-TYPE-003"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each `Any` in a parameter or return annotation.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each `Any` in a parameter or return annotation.
        """
        found = []
        for function in public_functions(tree):
            roots = [i.annotation for i in parameters(function)]
            roots.append(function.returns)
            for root in filter(None, roots):
                found += [
                    base.at_node(source, part, "`Any` in a signature")
                    for part in ast.walk(root) if is_any(part)
                ]
        return base.Outcome(True, tuple(found))


def type_references(
    node: ast.AST, names: frozenset[str],
    owners: frozenset[str] | None = None,
) -> list[ast.AST]:
    """List the names of a set that a type expression refers to.

    A name is a plain name, or the last name of a dotted one. When
    `owners` is given, a dotted name counts only if it starts with one
    of them, so `ast.Tuple` is not `typing.Tuple`.

    Args:
        node: The syntax node.
        names: The names to look for.
        owners: The modules that a dotted name may start with, or None
            for any.

    Returns:
        The names of a set that a type expression refers to.
    """
    found = []
    for part in ast.walk(node):
        if isinstance(part, ast.Name) and part.id in names:
            found.append(part)
        elif isinstance(part, ast.Attribute) and part.attr in names:
            owner = part.value
            if owners is None or (
                isinstance(owner, ast.Name) and owner.id in owners
            ):
                found.append(part)
    return found


def alias_values(tree: ast.Module) -> list[ast.AST]:
    """List the values of the type aliases that a module declares.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The values of the type aliases that a module declares.
    """
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.TypeAlias):
            found.append(node.value)
        elif (isinstance(node, ast.AnnAssign) and node.value is not None
              and nodes.call_name(node.annotation) == "TypeAlias"):
            found.append(node.value)
    return found


class BuiltinGenerics(base.TreeRule):
    """TYPE-004: built-in generics, and `X | None`."""

    rule_id = "PYT-TYPE-004"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each `typing.List`, `Optional` and the like.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each `typing.List`, `Optional` and the like.
        """
        roots = nodes.all_annotations(tree) + alias_values(tree)
        parts = itertools.chain.from_iterable(
            type_references(root, standard.TYPING_NAMES, TYPING_MODULES) for root in roots
        )
        return base.Outcome(True, tuple(
            base.at_node(source, part, "a typing name that a built-in "
                         "form replaces")
            for part in parts
        ))


def is_type_expression(value: ast.AST) -> bool:
    """Say whether a value looks like a type, such as `list[int]`.

    Args:
        value: The value.

    Returns:
        True when a value looks like a type, such as `list[int]`.
    """
    if isinstance(value, ast.Subscript):
        return nodes.call_name(value.value) in ALIAS_BASES
    if isinstance(value, ast.BinOp) and isinstance(value.op, ast.BitOr):
        return all(is_type_part(side) for side in (value.left, value.right))
    return False


def is_type_part(value: ast.AST) -> bool:
    """May a value be one side of `X | Y` in a type?.

    A name counts when it is a builtin type or a class name in Pascal
    case, so `READ | WRITE` is a value and `int | None` is a type.

    Args:
        value: The value.

    Returns:
        True when it is, and False when it is not.
    """
    if isinstance(value, ast.Constant):
        return value.value is None
    if isinstance(value, ast.Name):
        return value.id in BUILTIN_TYPES or (
            names.is_pascal(value.id) and not names.is_upper(value.id)
        )
    if isinstance(value, (ast.Attribute, ast.Subscript)):
        return True
    return is_type_expression(value)


class TypeAliasSyntax(base.TreeRule):
    """TYPE-005: an alias uses `type` or `TypeAlias`.

    A generic uses type parameters.
    """

    rule_id = "PYT-TYPE-005"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a bare assignment of a type, and a `TypeVar` call.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A bare assignment of a type, and a `TypeVar` call.
        """
        found = []
        for statement in tree.body:
            if not isinstance(statement, ast.Assign):
                continue
            if nodes.call_name(statement.value) in TYPE_FACTORY_CALLS and (
                isinstance(statement.value, ast.Call)
            ):
                found.append(base.at_node(
                    source, statement, "a type variable made by a call"))
            elif is_type_expression(statement.value):
                found.append(base.at_node(
                    source, statement, "a type alias that is a bare "
                    "assignment"))
        return base.Outcome(True, tuple(found))


def strings_to_judge(root: ast.AST) -> list[ast.Constant]:
    """List the string constants of an annotation that name a type.

    The strings inside `Literal[...]` and `Annotated[...]` are values,
    and not types.

    Args:
        root: The root folder.

    Returns:
        The string constants of an annotation that name a type.
    """
    found = []
    pending = [root]
    while pending:
        node = pending.pop()
        if isinstance(node, ast.Subscript) and nodes.call_name(
            node.value
        ) in ("Literal", "Annotated"):
            continue
        if nodes.is_text_constant(node):
            found.append(node)
        pending.extend(ast.iter_child_nodes(node))
    return found


def later_definitions(tree: ast.Module) -> dict[str, int]:
    """Give the line where each module-level name is defined.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The line where each module-level name is defined.
    """
    found: dict[str, int] = {}
    for statement in tree.body:
        if isinstance(statement, nodes.DEFINITIONS):
            name = nodes.defined_names(ast.Module([statement], []))
            found.update({item: statement.lineno for item in name})
    return found


class NoStringAnnotations(base.TreeRule):
    """TYPE-006: no string annotation, but for a name defined later."""

    rule_id = "PYT-TYPE-006"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a string annotation that names something not defined.

        Each name in the annotation must be defined further down in the
        file.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each string annotation whose names are not all defined
            further down in the file.
        """
        defined = later_definitions(tree)
        found = []
        for root in nodes.all_annotations(tree):
            for text in strings_to_judge(root):
                wanted = literals.expression_names(text.value)
                if not wanted or any(
                    defined.get(name, 0) <= text.lineno for name in wanted
                ):
                    found.append(base.at_node(
                        source, text, "a string annotation"))
        return base.Outcome(True, tuple(found))


class NoTypeComments(base.TokenRule):
    """TYPE-007: no `# type:` comment."""

    rule_id = "PYT-TYPE-007"

    def check_tokens(
        self, found: tuple[object, ...], source: Source
    ) -> base.Outcome:
        """Report each comment that starts with `type:`.

        Args:
            found: The tokens of the file.
            source: The file being judged.

        Returns:
            Each comment that starts with `type:`.
        """
        return base.Outcome(True, tuple(
            base.at_token(token, "a `# type:` comment")
            for token in found
            if token.kind == "COMMENT"
            and token.text.lstrip("#").strip().startswith("type:")
        ))


def is_none_default(default: ast.AST | None) -> bool:
    """Say whether a default is the constant `None`.

    Args:
        default: The value to use when there is none.

    Returns:
        True when a default is the constant `None`.
    """
    return isinstance(default, ast.Constant) and default.value is None


def accepts_none(annotation: ast.AST) -> bool:
    """Say whether an annotation lists `None`, as in `str | None`.

    Args:
        annotation: The annotation.

    Returns:
        True when an annotation lists `None`, as in `str | None`.
    """
    return any(
        isinstance(part, ast.Constant) and part.value is None
        for part in ast.walk(annotation)
    )


def defaulted(
    function: ast.AST,
) -> list[tuple[ast.arg, ast.AST | None]]:
    """List the parameters of a function with their defaults.

    Args:
        function: The function definition.

    Returns:
        The parameters of a function with their defaults.
    """
    arguments = function.args
    positional = arguments.posonlyargs + arguments.args
    pairs = list(
        zip(reversed(positional), reversed(arguments.defaults), strict=False)
    )
    return pairs + list(
        zip(arguments.kwonlyargs, arguments.kw_defaults, strict=False)
    )


class NoImplicitOptional(base.TreeRule):
    """TYPE-008: a parameter that defaults to `None` lists `None`."""

    rule_id = "PYT-TYPE-008"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a bare `None` default that the annotation forbids.

        The annotation does not list `None`.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            An annotated parameter that defaults to a bare `None`.
        """
        found = []
        for function in ast.walk(tree):
            if not isinstance(function, FUNCTIONS):
                continue
            found += [
                base.at_node(source, item, "an implicit optional parameter")
                for item, default in defaulted(function)
                if is_none_default(default) and item.annotation is not None
                and not accepts_none(item.annotation)
            ]
        return base.Outcome(True, tuple(found))


def bare_generics(root: ast.AST) -> list[ast.AST]:
    """List the generic names of an annotation with no parameters.

    Args:
        root: The root folder.

    Returns:
        The generic names of an annotation with no parameters.
    """
    subscripted = {
        id(part.value) for part in ast.walk(root)
        if isinstance(part, ast.Subscript)
    }
    return [
        part for part in type_references(root, standard.BARE_GENERICS)
        if id(part) not in subscripted
        and not (isinstance(part, ast.Attribute)
                 and id(part.value) in subscripted)
    ]


class ParameterisedGenerics(base.TreeRule):
    """TYPE-009: a generic type has its parameters."""

    rule_id = "PYT-TYPE-009"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each bare generic type in an annotation.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each bare generic type in an annotation.
        """
        parts = itertools.chain.from_iterable(
            bare_generics(root) for root in nodes.all_annotations(tree)
        )
        return base.Outcome(True, tuple(
            base.at_node(source, part, "a generic type with no parameters")
            for part in parts
        ))


RULES = (
    PublicParametersAnnotated,
    PublicReturnsAnnotated,
    NoAnyInSignatures,
    BuiltinGenerics,
    TypeAliasSyntax,
    NoStringAnnotations,
    NoTypeComments,
    NoImplicitOptional,
    ParameterisedGenerics,
)
