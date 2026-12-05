# python-kind: library
"""The security rules (SEC): hazardous calls and secrets in code."""

__all__ = [
    "BindAllInterfaces",
    "FixedTemporaryPath",
    "HashFunctions",
    "NoDebugger",
    "NoMktemp",
    "RULES",
    "SecretsInSource",
    "SqlByFormatting",
    "UnsafeYaml",
    "UnverifiedTls",
    "XmlParsing",
]

import ast
import itertools
from typing import override

from pythoncheck import imports, nodes, sensitive
from pythoncheck.rules import base
from pythoncheck.sources import Source

HASHES = frozenset({"hashlib.md5", "hashlib.sha1"})
SAFE_LOADERS = frozenset(
    {"yaml.SafeLoader", "yaml.CSafeLoader", "SafeLoader", "CSafeLoader"})
XML_PREFIXES = ("xml.etree.", "xml.dom.", "xml.sax.")
XML_PARSERS = frozenset(
    {"parse", "fromstring", "XML", "iterparse", "parseString"})
DEBUGGERS = frozenset({"pdb", "ipdb"})
SQL_WORDS = frozenset({"SELECT", "INSERT", "UPDATE", "DELETE", "WITH"})
TEMPORARY = ("/tmp", "/var/tmp")
ANY_ADDRESS = ".".join("0000")
UNVERIFIED = "ssl._create_unverified_context"


def _is_false(node: ast.AST | None) -> bool:
    # Is a node the constant `False`?
    return (isinstance(node, ast.Constant)
            and isinstance(node.value, bool) and not node.value)


def _keyword(call: ast.Call, name: str) -> ast.AST | None:
    # Give the value of a keyword argument of a call, if it has one.
    for item in call.keywords:
        if item.arg == name:
            return item.value
    return None


def _switches_off(node: ast.Assign, known: dict[str, str]) -> bool:
    # Does a statement set `check_hostname` or `verify_mode` to off?
    for target in node.targets:
        if not isinstance(target, ast.Attribute):
            continue
        if target.attr == "check_hostname" and _is_false(node.value):
            return True
        none = imports.dotted(node.value, known) == "ssl.CERT_NONE"
        if target.attr == "verify_mode" and none:
            return True
    return False


def _is_unverified(node: ast.AST, known: dict[str, str]) -> bool:
    # Does a node switch off the check of a certificate?
    if isinstance(node, ast.Call):
        return _is_false(_keyword(node, "verify"))
    if isinstance(node, ast.Assign):
        return _switches_off(node, known)
    return (isinstance(node, (ast.Name, ast.Attribute))
            and imports.dotted(node, known) == UNVERIFIED)


class UnverifiedTls(base.TreeRule):
    """SEC-001: no `verify=False` and no unverified SSL context."""

    rule_id = "PYT-SEC-001"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        return base.report(
            [node for node in ast.walk(tree) if _is_unverified(node, known)],
            source, "a check of a certificate that is switched off")


class HashFunctions(base.TreeRule):
    """SEC-002: no `hashlib.md5` or `sha1` for security."""

    rule_id = "PYT-SEC-002"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in imports.called(tree, HASHES)
             if not _is_false(_keyword(node, "usedforsecurity"))],
            source, "a hash that is broken for security use")


class NoMktemp(base.TreeRule):
    """SEC-003: no `tempfile.mktemp`."""

    rule_id = "PYT-SEC-003"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            imports.called(tree, frozenset({"tempfile.mktemp"})),
            source, "a temporary name that another process can take")


def _is_safe_load(call: ast.Call, known: dict[str, str]) -> bool:
    # Does a `yaml.load` call pass a safe loader?
    loader = _keyword(call, "Loader")
    if loader is None and len(call.args) > 1:
        loader = call.args[1]
    return loader is not None and imports.dotted(loader, known) in (
        SAFE_LOADERS)


class UnsafeYaml(base.TreeRule):
    """SEC-005: no `yaml.load` without a safe loader."""

    rule_id = "PYT-SEC-005"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        return base.report(
            [node for node in imports.called(tree, frozenset({"yaml.load"}))
             if not _is_safe_load(node, known)],
            source, "a YAML load that can build any object")


def _secrets(statement: ast.AST) -> list[tuple[ast.AST, str]]:
    # List the targets of a statement that are sensitive names given a
    # string, with each name.
    value = getattr(statement, "value", None)
    if not (isinstance(statement, (ast.Assign, ast.AnnAssign))
            and nodes.is_text_constant(value) and value.value):
        return []
    found = []
    for target in nodes.assignment_targets(statement):
        name = getattr(target, "id", None) or getattr(target, "attr", "")
        if sensitive.is_sensitive(name):
            found.append((target, name))
    return found


def _secret_keywords(call: ast.Call) -> list[tuple[ast.AST, str]]:
    # List the keyword arguments that give a string to a sensitive name.
    return [(item.value, item.arg) for item in call.keywords
            if item.arg and sensitive.is_sensitive(item.arg)
            and nodes.is_text_constant(item.value) and item.value.value]


class SecretsInSource(base.TreeRule):
    """SEC-006: no secret written as a string in the source."""

    rule_id = "PYT-SEC-006"
    profiles = base.NOT_TESTS

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found: list[tuple[ast.AST, str]] = []
        for node in ast.walk(tree):
            found.extend(_secrets(node))
            if isinstance(node, ast.Call):
                found.extend(_secret_keywords(node))
        found.sort(key=lambda pair: (pair[0].lineno, pair[0].col_offset))
        return base.Outcome(True, tuple(
            base.at_node(source, node, f"a string assigned to `{name}`")
            for node, name in found))


def _is_xml_parser(path: str) -> bool:
    # Is a path a parsing function of the standard XML modules?
    return (path.startswith(XML_PREFIXES)
            and path.rsplit(".", 1)[-1] in XML_PARSERS)


class XmlParsing(base.TreeRule):
    """SEC-007: no parsing of XML with the standard library."""

    rule_id = "PYT-SEC-007"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        known = imports.aliases(tree)
        return base.report(
            [node for node in base.find(tree, (ast.Call,))
             if _is_xml_parser(imports.dotted(node.func, known))],
            source, "a parse of XML that may not be trusted")


def _imports_debugger(node: ast.AST) -> bool:
    # Is a node an import of `pdb` or `ipdb`?
    if isinstance(node, ast.Import):
        return any(imports.top(item.name) in DEBUGGERS
                   for item in node.names)
    return (isinstance(node, ast.ImportFrom) and not node.level
            and imports.top(node.module or "") in DEBUGGERS)


class NoDebugger(base.TreeRule):
    """SEC-008: no `breakpoint()` and no `pdb`."""

    rule_id = "PYT-SEC-008"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        found = imports.called(tree, frozenset({"breakpoint"}))
        found += [node for node in ast.walk(tree)
                  if _imports_debugger(node)]
        return base.report(found, source, "a debugger left in the code")


def _formatted_text(node: ast.AST) -> str | None:
    # Give the text that `"...".format(...)` starts from, or None.
    func = getattr(node, "func", None)
    if (isinstance(node, ast.Call) and isinstance(func, ast.Attribute)
            and func.attr == "format"):
        return _constant_text(func.value)
    return None


def _leading_text(node: ast.AST) -> str | None:
    # Give the start text of a built string, or None.
    if isinstance(node, ast.JoinedStr):
        return _constant_text(node.values[0]) if node.values else None
    if isinstance(node, ast.BinOp) and isinstance(
            node.op, (ast.Add, ast.Mod)):
        return _constant_text(node.left) or _leading_text(node.left)
    return _formatted_text(node)


def _constant_text(node: ast.AST) -> str | None:
    # Give the text of a string constant, or None.
    return node.value if nodes.is_text_constant(node) else None


def _starts_with_sql(text: str | None) -> bool:
    # Does a text start with a word that begins a query?
    if not text:
        return False
    word = "".join(itertools.takewhile(str.isalpha, text.lstrip()))
    return word.upper() in SQL_WORDS


class SqlByFormatting(base.TreeRule):
    """SEC-009: no SQL built by formatting a string."""

    rule_id = "PYT-SEC-009"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Call,))
             if nodes.call_name(node) == "execute" and node.args
             and _starts_with_sql(_leading_text(node.args[0]))],
            source, "a query built from text")


class BindAllInterfaces(base.TreeRule):
    """SEC-010: no `"0.0.0.0"`."""

    rule_id = "PYT-SEC-010"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        return base.report(
            [node for node in base.find(tree, (ast.Constant,))
             if node.value == ANY_ADDRESS],
            source, "an address that binds every interface")


def _is_temporary(node: ast.Constant) -> bool:
    # Is a constant a path under `/tmp` or `/var/tmp`?
    value = node.value
    return isinstance(value, str) and any(
        value == place or value.startswith(place + "/")
        for place in TEMPORARY)


def _is_assigned_whole(statement: ast.stmt) -> bool:
    # Does a statement assign its value to names, without unpacking it?
    match statement:
        case ast.Assign(targets=targets):
            return all(isinstance(target, ast.Name) for target in targets)
        case ast.AnnAssign(target=ast.Name()):
            return True
        case _:
            return False


def _collection_items(statement: ast.stmt) -> list[ast.expr]:
    # Give the elements of a collection that a statement assigns whole.
    if not _is_assigned_whole(statement):
        return []
    if isinstance(statement.value, ast.Tuple | ast.List | ast.Set):
        return statement.value.elts
    return []


def _listed_folders(tree: ast.Module) -> set[ast.expr]:
    # Give the bare folders that a module-level collection lists.
    items = itertools.chain.from_iterable(map(_collection_items, tree.body))
    return {
        item for item in items
        if isinstance(item, ast.Constant) and item.value in TEMPORARY}


class FixedTemporaryPath(base.TreeRule):
    """SEC-011: no literal path under `/tmp`, except a listed one."""

    rule_id = "PYT-SEC-011"

    @override
    def check_tree(self, tree: ast.Module, source: Source) -> base.Outcome:
        listed = _listed_folders(tree)
        return base.report(
            [node for node in base.find(tree, (ast.Constant,))
             if _is_temporary(node) and node not in listed],
            source, "a fixed path under a temporary folder")


RULES = (
    UnverifiedTls,
    HashFunctions,
    NoMktemp,
    UnsafeYaml,
    SecretsInSource,
    XmlParsing,
    NoDebugger,
    SqlByFormatting,
    BindAllInterfaces,
    FixedTemporaryPath,
)
