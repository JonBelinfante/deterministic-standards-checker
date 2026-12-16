# python-kind: library
"""The text that rule_skeleton writes, and the edits it makes to text.

Nothing here reads or writes a file.
"""

from __future__ import annotations

__all__ = [
    "BASES",
    "FAMILIES",
    "IMPORTED",
    "Stub",
    "add_class",
    "new_module",
    "with_item",
]

from dataclasses import dataclass
import re

from tools.agent_tools import common

# Group 1 of each is the inside of the brackets.
IMPORTED = re.compile(r"(?ms)^from \w+\.rules import \((.*?)\)")
FAMILIES = re.compile(r"(?ms)^FAMILIES\b[^=]*= \((.*?)\)")
RULES = re.compile(r"(?ms)^RULES\b[^=]*= \((.*?)\)")
EXPORTS = re.compile(r"(?ms)^__all__ = \[(.*?)\]")
ANCHOR = re.compile(r"^RULES\b", re.MULTILINE)


@dataclass(frozen=True)
class Stub:
    """The class to be written for one rule.

    Attributes:
        package: The checker's package.
        rule: The full rule identifier.
        name: The class name.
        base: The base class.
    """

    package: str
    rule: str
    name: str
    base: str


# Each base class: its hook's parameters, and whether it needs `ast`.
BASES = {
    "Rule": ("check_source(self, source: Source)", False),
    "TreeRule": ("check_tree(\n        self, tree: ast.Module, source: Source"
                 "\n    )", True),
    "TokenRule": ("check_tokens(\n        self, found: tuple[object, ...], "
                  "source: Source\n    )", False),
}


def _imports(stub: Stub) -> list[str]:
    needs_ast = BASES[stub.base][1]
    lines = ["import ast"] if needs_ast else []
    lines.append("from typing import override")
    return lines + [
        "",
        f"from {stub.package}.rules import base",
        f"from {stub.package}.sources import Source",
    ]


def _class_text(stub: Stub) -> str:
    hook = BASES[stub.base][0]
    return (
        f"class {stub.name}(base.{stub.base}):\n"
        f'    """{stub.rule}."""\n\n'
        f'    rule_id = "{stub.rule}"\n\n'
        f"    @override\n"
        f"    def {hook} -> base.Outcome:\n"
        f"        return base.Outcome()\n"
    )


def new_module(stub: Stub) -> str:
    """Write a whole family module that holds one rule.

    Args:
        stub: The class to write.

    Returns:
        The text of the module.
    """
    imports = "\n".join(_imports(stub))
    return (
        "# python-kind: library\n"
        f'"""The rules of this module."""\n\n'
        f'__all__ = [\n    "{stub.name}",\n    "RULES",\n]\n\n'
        f"{imports}\n\n\n"
        f"{_class_text(stub)}\n\n"
        f"RULES: tuple[type[base.Rule], ...] = (\n    {stub.name},\n)\n"
    )


def with_item(
    text: str, pattern: re.Pattern[str], item: str, what: str
) -> str:
    """Add one item to a bracketed list in some source text.

    Args:
        text: The source text.
        pattern: A pattern whose group 1 is the inside of the brackets.
        item: The item to add, as it is written.
        what: What the list is called, for a refusal.

    Returns:
        The text with the items one to a line, sorted, the new one among
        them.

    Raises:
        UsageError: The list is not there exactly once.
    """
    found = list(pattern.finditer(text))
    if len(found) != 1:
        message = f"expected one {what}, found {len(found)}"
        raise common.UsageError(message)
    start, end = found[0].span(1)
    items = [part.strip() for part in found[0].group(1).split(",")]
    wanted = sorted({part for part in items if part} | {item})
    body = "".join(f"\n    {part}," for part in wanted)
    return f"{text[:start]}{body}\n{text[end:]}"


def add_class(text: str, stub: Stub) -> str:
    """Add a rule class to a family module that already exists.

    Args:
        text: The text of the module.
        stub: The class to add.

    Returns:
        The text with the class before `RULES`, and its name in `RULES`
        and `__all__`.

    Raises:
        UsageError: The module lacks an import the class needs, or has
            no `RULES`.
    """
    lines = text.splitlines()
    missing = [line for line in _imports(stub) if line not in lines]
    if missing:
        message = f"add this import to the module first: {missing[0]}"
        raise common.UsageError(message)
    anchor = list(ANCHOR.finditer(text))
    if len(anchor) != 1:
        message = f"expected one RULES, found {len(anchor)}"
        raise common.UsageError(message)
    at = anchor[0].start()
    text = f"{text[:at]}{_class_text(stub)}\n\n{text[at:]}"
    text = with_item(text, RULES, stub.name, "RULES")
    return with_item(text, EXPORTS, f'"{stub.name}"', "__all__")
