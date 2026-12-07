# python-kind: library
"""The naming rules (NAME) about the names a file binds.

They judge the style of each name, the names of exceptions, constants
and types, the names that hide a builtin, and the names of one letter.
"""

__all__ = [
    "ClassNames",
    "ConstantNames",
    "NoShadowedBuiltins",
    "NoSingleLetterNames",
    "RULES",
    "SnakeCase",
]

import ast

from pythoncheck import names, nodes, scope_model, scopes, standard
from pythoncheck.rules import base
from pythoncheck.sources import Source

WARNING = "Warning"
CLASS = "class"

VARIABLES = frozenset(
    {"assign", "unpack", "annassign", "augassign", "walrus", "for",
     "comprehension", "with", "except", "match"}
)
SNAKE_KINDS = VARIABLES | {"def", "param"}
LOOP_NAMES = "ijk"
NEVER = "lOI"
EXCEPTION_BASES = frozenset(
    {"Exception", "BaseException", "KeyboardInterrupt", "SystemExit",
     "GeneratorExit", "StopIteration", "StopAsyncIteration", WARNING,
     "ExceptionGroup", "BaseExceptionGroup"}
)
EXCEPTION_ENDINGS = ("Error", "Exception", WARNING)


def is_type_binding(binding: scope_model.Binding) -> bool:
    """Say whether a name is assigned a type.

    That is a name assigned `TypeVar(...)`, `NamedTuple(...)` and the
    like, or annotated `TypeAlias`.

    Args:
        binding: The binding.

    Returns:
        True when a name is assigned a type, a type variable or a class.
    """
    statement = binding.statement
    if (isinstance(statement, ast.AnnAssign)
            and nodes.call_name(statement.annotation) == "TypeAlias"):
        return True
    if isinstance(statement, (ast.Assign, ast.AnnAssign)):
        return nodes.call_name(statement.value) in standard.TYPE_FACTORIES
    return False


def exempt_from_snake(
    binding: scope_model.Binding, profile: str | None
) -> bool:
    """May a name be written in a style other than snake case?.

    Args:
        binding: The binding.
        profile: The profile.

    Returns:
        True when it is, and False when it is not.
    """
    name = binding.name
    if names.is_dunder(name) or names.is_mangled(name):
        return True
    if binding.kind == "def":
        return profile == "test" and name in standard.UNITTEST_HOOKS
    if binding.kind in VARIABLES:
        constant = names.is_upper(name)
        shared = binding.scope.kind in ("module", CLASS)
        return (constant and shared) or is_type_binding(binding)
    return False


class SnakeCase(base.TreeRule):
    """NAME-001: names of code and data are in snake case.

    That is functions, methods, variables and parameters.
    """

    rule_id = "PYT-NAME-001"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each name that is not snake case.

        A constant in capitals at module or class level, a name made by
        `TypeVar` and the like, a dunder name, a mangled name and a hook
        of `unittest` in a test are left to other rules or allowed.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each name that is not snake case.
        """
        facts = scopes.analyse(tree)
        return base.Outcome(True, tuple(
            base.at_node(source, bound.node, "a name that is not snake case")
            for bound in facts.bindings
            if bound.kind in SNAKE_KINDS
            and not names.is_snake(bound.name)
            and not exempt_from_snake(bound, source.profile)
        ))


def is_exception_class(node: ast.ClassDef, known: set[object]) -> bool:
    """Say whether a class derives from an exception or.

    Args:
        node: The syntax node.
        known: The names that imports bind, from `aliases`.

    Returns:
        True when a class derives from an exception or from a known one.
    """
    bases = {nodes.call_name(parent) for parent in node.bases}
    return any(
        name in EXCEPTION_BASES
        or name in known
        or name.endswith(EXCEPTION_ENDINGS)
        for name in bases
    )


def exception_fault(node: ast.ClassDef, known: set[object]) -> str:
    """Say what is wrong with the name of an exception class.

    Args:
        node: A class definition.
        known: The names of the exception classes the file has defined.

    Returns:
        A sentence, or an empty string when the class is not an
        exception or its name is right.
    """
    if not is_exception_class(node, known):
        return ""
    bases = {nodes.call_name(parent) for parent in node.bases}
    warning = any(name.endswith(WARNING) for name in bases)
    ending = WARNING if warning else "Error"
    if node.name.endswith(ending):
        return ""
    return f"the name of an exception class does not end in `{ending}`"


def exception_names(tree: ast.Module) -> set[object]:
    """Collect the names of the classes that are exceptions.

    Args:
        tree: The syntax tree of a file.

    Returns:
        The names of the classes that are exceptions.
    """
    known: set[object] = set()
    classes = [
        node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)
    ]
    grown = True
    while grown:
        added = {
            node.name
            for node in classes
            if node.name not in known and is_exception_class(node, known)
        }
        known |= added
        grown = bool(added)
    return known


class ClassNames(base.TreeRule):
    """NAME-002: classes."""

    rule_id = "PYT-NAME-002"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a type name that is not Pascal case.

        An exception class with the wrong ending is reported too.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A type name that is not Pascal case.
        """
        facts = scopes.analyse(tree)
        known = exception_names(tree)
        found = []
        for bound in facts.bindings:
            if not self.is_type_name(bound):
                continue
            if not names.is_pascal(bound.name):
                found.append(base.at_node(
                    source, bound.node, "a type name that is not Pascal case"))
            elif bound.kind == CLASS:
                fault = exception_fault(bound.node, known)
                if fault:
                    found.append(base.at_node(source, bound.node, fault))
        return base.Outcome(True, tuple(found))

    def is_type_name(self, binding: scope_model.Binding) -> bool:
        """Say whether a binding names a class.

        Args:
            binding: The binding.

        Returns:
            True when a binding names a class, an alias or a type
            variable.
        """
        if binding.kind in (CLASS, "alias", "typeparam"):
            return True
        return binding.kind in VARIABLES and is_type_binding(binding)


def is_constant_binding(binding: scope_model.Binding, count: int) -> bool:
    """Say whether a module-level name is assigned a literal once.

    Args:
        binding: The binding.
        count: The count.

    Returns:
        True when a module-level name is assigned a literal once and not
        again.
    """
    if binding.kind not in ("assign", "annassign") or count != 1:
        return False
    value = binding.statement.value
    return value is not None and nodes.is_literal(value)


class ConstantNames(base.TreeRule):
    """NAME-003: a module-level constant is in capitals."""

    rule_id = "PYT-NAME-003"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report a constant that is not in capitals.

        That is a name assigned a literal once at module level.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            A constant that is not in capitals.
        """
        module = scopes.analyse(tree).scopes[0]
        found = []
        for name, group in module.bindings.items():
            first = group[0]
            if names.is_upper(name) or names.is_dunder(name):
                continue
            if is_constant_binding(first, len(group)):
                found.append(base.at_node(
                    source, first.node, "a constant that is not in capitals"
                ))
        return base.Outcome(True, tuple(found))


class NoShadowedBuiltins(base.TreeRule):
    """NAME-004: no name hides a builtin."""

    rule_id = "PYT-NAME-004"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each bound name that is a builtin name.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each bound name that is a builtin name.
        """
        facts = scopes.analyse(tree)
        return base.Outcome(True, tuple(
            base.at_node(source, bound.node, "a name that hides a builtin")
            for bound in facts.bindings
            if bound.kind not in ("future", "global")
            and not names.is_dunder(bound.name)
            and names.shadows_builtin(bound.name)
        ))


def is_allowed_letter(binding: scope_model.Binding) -> bool:
    """Say whether a name of one letter may be used here.

    Args:
        binding: The binding.

    Returns:
        True when it is, and False when it is not.
    """
    name, kind = binding.name, binding.kind
    if name == "_":
        return True
    if name in NEVER:
        return False
    allowed = {
        "for": name in LOOP_NAMES,
        "comprehension": name in LOOP_NAMES,
        "except": name == "e",
        "with": name == "f",
    }
    if kind in allowed:
        return allowed[kind]
    return name.isupper() and is_type_variable(binding)


def is_type_variable(binding: scope_model.Binding) -> bool:
    """Say whether a binding is a type variable.

    Args:
        binding: The binding.

    Returns:
        True when a binding is a type variable, by `TypeVar(...)` or
        `def f[T]`.
    """
    if binding.kind == "typeparam":
        return True
    statement = binding.statement
    value = getattr(statement, "value", None)
    return nodes.call_name(value) in ("TypeVar", "ParamSpec", "TypeVarTuple")


class NoSingleLetterNames(base.TreeRule):
    """NAME-005: no name of one letter, but the few that are allowed."""

    rule_id = "PYT-NAME-005"

    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        """Report each name of one letter that is not allowed.

        Args:
            tree: The syntax tree of a file.
            source: The file being judged.

        Returns:
            Each name of one letter that is not allowed.
        """
        facts = scopes.analyse(tree)
        return base.Outcome(True, tuple(
            base.at_node(source, bound.node, "a name of one letter")
            for bound in facts.bindings
            if len(bound.name) == 1
            and bound.kind not in ("import", "future", "global")
            and not is_allowed_letter(bound)
        ))


RULES = (
    SnakeCase,
    ClassNames,
    ConstantNames,
    NoShadowedBuiltins,
    NoSingleLetterNames,
)
