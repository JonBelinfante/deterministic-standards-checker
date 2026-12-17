#!/usr/bin/env python3
# python-kind: script
"""Add the stubs for one rule, or register rules that already exist.

Usage:
    rule_skeleton FLAVOUR RULE-ID --base CLASS --module NAME [--apply]
    rule_skeleton FLAVOUR RULE-ID... --register [--apply]

Run it as `python3 -B -m tools.agent_tools.rule_skeleton`. Without
`--apply` it lists the files it would write and writes nothing.

The first form writes the rule's class in rules/NAME.py, a test class in
tests/test_rules_NAME.py and, for a new module, the module's entries in
rules/registry.py. The second form writes only the registry entries, for
classes copied from another worktree. It works on a flavour whose
registry lists family modules, as Python's does.

Exit codes:
    0  the files were written, or would be.
    2  an unknown flavour or rule, a class that already exists, a
       registry it does not know, or an edit it cannot make safely.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import re
import sys

from tools.agent_tools import common, golden, skeleton_text

ROOT = Path(__file__).resolve().parents[2]
ENCODING = "utf-8"
EXIT_OK = 0
EXIT_USAGE = 2
FLAG = "store_true"
RULES_DIR = "rules"
MODULE_NAME = re.compile(r"[a-z][a-z0-9_]*")


def _read(path: Path) -> str:
    return path.read_text(encoding=ENCODING)


def _package(flavour: common.Flavour) -> Path:
    return ROOT / flavour.folder / flavour.package


def _module_of(flavour: common.Flavour, rule: str) -> str | None:
    wanted = f'rule_id = "{rule}"'
    paths = sorted((_package(flavour) / RULES_DIR).glob("*.py"))
    found = [path.stem for path in paths if wanted in _read(path)]
    return found[0] if found else None


def _check_rule(flavour: common.Flavour, rule: str) -> None:
    golden.folder_of(ROOT, flavour, rule)
    path = _package(flavour) / "data" / "rules.json"
    known = {entry["id"] for entry in json.loads(_read(path))[RULES_DIR]}
    if rule not in known:
        message = f"{rule} is not in the flavour's rules.json"
        raise common.UsageError(message)


def _registry(flavour: common.Flavour, modules: set[str]) -> dict[Path, str]:
    path = _package(flavour) / RULES_DIR / "registry.py"
    before = _read(path)
    if "\nFAMILIES" not in before:
        message = (f"the {flavour.name} registry lists classes, not family "
                   "modules, which rule_skeleton does not support")
        raise common.UsageError(message)
    text = before
    for module in sorted(modules):
        text = skeleton_text.with_item(
            text, skeleton_text.IMPORTED, module, "import of the families"
        )
        text = skeleton_text.with_item(
            text, skeleton_text.FAMILIES, module, "FAMILIES"
        )
    return {path: text} if text != before else {}


def _test_file(
    flavour: common.Flavour, stub: skeleton_text.Stub, module: str
) -> dict[Path, str]:
    path = ROOT / flavour.folder / "tests" / f"test_rules_{module}.py"
    imported = f"from {flavour.package}.rules import {module}"
    case = (
        f"\n\nclass The{stub.name}Rule(unittest.TestCase):\n"
        "    def test_it_is_one_of_the_rules_of_its_module(self):\n"
        f"        self.assertIn({module}.{stub.name}, {module}.RULES)\n"
    )
    if not path.exists():
        head = (
            "# python-kind: test\n"
            f'"""Tests of the rules in rules/{module}.py."""\n\n'
            f"import unittest\n\n{imported}\n"
        )
        return {path: head + case}
    text = _read(path)
    if imported not in text.splitlines():
        message = f"add this import to {path.name} first: {imported}"
        raise common.UsageError(message)
    return {path: f"{text}\n{case}"}


def _stub(
    flavour: common.Flavour, rule: str, base: str
) -> skeleton_text.Stub:
    text = _package(flavour) / RULES_DIR / "base.py"
    document = text.exists() and "\nclass NodeRule" in _read(text)
    bases = skeleton_text.DOCUMENT_BASES if document else skeleton_text.BASES
    if base not in bases:
        message = f"the {flavour.name} rules have no base class {base}"
        raise common.UsageError(message)
    family, number = rule.split("-")[1:]
    name = f"{family.capitalize()}{number}"
    return skeleton_text.Stub(flavour.package, rule, name, base, document)


def _create(
    flavour: common.Flavour, arguments: argparse.Namespace
) -> dict[Path, str]:
    (rule,) = arguments.rules
    existing = _module_of(flavour, rule)
    if existing:
        message = f"{rule} already has a class, in rules/{existing}.py"
        raise common.UsageError(message)
    stub = _stub(flavour, rule, arguments.base)
    module = arguments.module
    path = _package(flavour) / RULES_DIR / f"{module}.py"
    files = _registry(flavour, {module})
    if path.exists():
        files[path] = skeleton_text.add_class(_read(path), stub)
    else:
        files[path] = skeleton_text.new_module(stub)
    files.update(_test_file(flavour, stub, module))
    return files


def _register(
    flavour: common.Flavour, arguments: argparse.Namespace
) -> dict[Path, str]:
    modules = set()
    for rule in arguments.rules:
        module = _module_of(flavour, rule)
        if not module:
            message = f"{rule} has no class to register"
            raise common.UsageError(message)
        modules.add(module)
    return _registry(flavour, modules)


def _check_form(arguments: argparse.Namespace) -> None:
    if arguments.register:
        return
    complete = arguments.base and arguments.module
    if not complete or len(arguments.rules) != 1:
        message = "give one RULE-ID with --base and --module, or --register"
        raise common.UsageError(message)
    if not MODULE_NAME.fullmatch(arguments.module):
        message = f"not a module name: {arguments.module}"
        raise common.UsageError(message)


def _plan(
    flavour: common.Flavour, arguments: argparse.Namespace
) -> dict[Path, str]:
    _check_form(arguments)
    for rule in arguments.rules:
        _check_rule(flavour, rule)
    make = _register if arguments.register else _create
    return make(flavour, arguments)


def _parse(
    argv: Sequence[str], flavours: dict[str, common.Flavour]
) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="rule_skeleton", description="Add the stubs for a rule."
    )
    parser.add_argument("flavour", choices=sorted(flavours))
    parser.add_argument(RULES_DIR, nargs="+", metavar="RULE-ID")
    bases = skeleton_text.BASES.keys() | skeleton_text.DOCUMENT_BASES
    parser.add_argument("--base", choices=sorted(bases))
    parser.add_argument("--module", metavar="NAME")
    parser.add_argument("--register", action=FLAG)
    parser.add_argument("--apply", action=FLAG)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Plan the edits, and make them if asked to.

    Every edit is worked out before the first file is written, so a
    refusal leaves nothing behind.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    flavours = common.load_flavours()
    arguments = _parse(sys.argv[1:] if argv is None else argv, flavours)
    try:
        files = _plan(flavours[arguments.flavour], arguments)
    except common.UsageError as error:
        print(f"rule_skeleton: {error}", file=sys.stderr)
        return EXIT_USAGE
    if arguments.apply:
        for path, text in files.items():
            path.write_text(text, encoding=ENCODING)
    names = sorted(path.relative_to(ROOT).as_posix() for path in files)
    report = {"applied": arguments.apply, "files": names}
    sys.stdout.write(common.render(report))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
