#!/usr/bin/env python3
# python-kind: script
"""Build the Claude plugin for the Java checker.

Usage:
    python3.12 -B -m tools.build_plugin [OUTPUT_DIR]

The default folder is `dist/plugin`. It holds a marketplace with the
plugin `java-standard` in it. The hand-written source is `plugin/`.
The build adds what must never drift from the checker: the single file
and its checksum, the standard, the reference files, and the stage of
every rule. Nothing built is kept in git.

Exit codes:
    0  the marketplace was written.
    1  the wrapper has no single digest placeholder.
"""

__all__ = [
    "BIN",
    "BuildError",
    "ENCODING",
    "EXIT_BROKEN",
    "EXIT_OK",
    "FIELD_NAME",
    "FIELD_VERSION",
    "INDENT",
    "MARKETPLACE",
    "NAME",
    "NEWLINE",
    "PLACEHOLDER",
    "PROGRAM_MODE",
    "READ_MODE",
    "ROOT",
    "SKILL",
    "SOURCE",
    "build",
    "copy_file",
    "copy_references",
    "copy_source",
    "main",
    "marketplace",
    "pin_digest",
    "stage_table",
    "version",
    "write_json",
]

import json
from pathlib import Path
import shutil
import sys

from tools import build_zipapp

ROOT = build_zipapp.ROOT
SOURCE = ROOT / "plugin"
NAME = "java-standard"
MARKETPLACE = "javacheck"
ENCODING = "utf-8"
NEWLINE = "\n"
PLACEHOLDER = 'EXPECTED_SHA256 = "unbuilt"'
READ_MODE = 0o644
PROGRAM_MODE = 0o755
EXIT_OK = 0
EXIT_BROKEN = 1
INDENT = 2
FIELD_NAME = "name"
FIELD_VERSION = "version"
BIN = "bin"
SKILL = "skills/java-standard"


class BuildError(Exception):
    """The plugin cannot be built."""


def copy_file(source: Path, target: Path) -> None:
    """Copy a file and fix its mode.

    Args:
        source: The file to copy.
        target: Where to put it. The folders are made.
    """
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    target.chmod(READ_MODE)


def write_json(path: Path, data: object) -> None:
    """Write a JSON file in a fixed layout.

    Args:
        path: The file. The folders are made.
        data: What to write.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=INDENT, sort_keys=True) + NEWLINE
    path.write_text(text, encoding=ENCODING, newline=NEWLINE)


def pin_digest(wrapper: Path, digest: str) -> None:
    """Write the checker's SHA-256 into the wrapper.

    Replacing the checker then takes two changes.

    Args:
        wrapper: The wrapper file.
        digest: The SHA-256 of the checker.

    Raises:
        BuildError: The wrapper has no single placeholder.
    """
    text = wrapper.read_text(encoding=ENCODING)
    if text.count(PLACEHOLDER) != 1:
        message = "check.py has no single EXPECTED_SHA256 placeholder"
        raise BuildError(message)
    pinned = text.replace(PLACEHOLDER, f'EXPECTED_SHA256 = "{digest}"')
    wrapper.write_text(pinned, encoding=ENCODING, newline=NEWLINE)


def stage_table() -> dict[str, int]:
    """Read the stage of every rule from the catalogue.

    Returns:
        The stage of each rule, by identifier.
    """
    path = ROOT / "javacheck" / "data" / "rules.json"
    rules = json.loads(path.read_text(encoding=ENCODING))["rules"]
    return {rule["id"]: rule["stage"] for rule in rules}


def version() -> str:
    """Read the version that the plugin manifest states.

    Returns:
        The version.
    """
    path = SOURCE / ".claude-plugin" / "plugin.json"
    return json.loads(path.read_text(encoding=ENCODING))[FIELD_VERSION]


def marketplace() -> dict[str, object]:
    """Describe the marketplace.

    Returns:
        The content of `marketplace.json`.
    """
    return {
        FIELD_NAME: MARKETPLACE,
        "owner": {FIELD_NAME: "Jon Belinfante"},
        "plugins": [
            {
                FIELD_NAME: NAME,
                "source": f"./{NAME}",
                "description": (
                    "Write Java to the house standard and check "
                    "it with a deterministic checker."
                ),
                FIELD_VERSION: version(),
            }
        ],
    }


def copy_source(plugin: Path) -> None:
    """Copy the hand-written plugin into the marketplace.

    Args:
        plugin: The plugin folder to fill.
    """
    for path in sorted(SOURCE.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            copy_file(path, plugin / path.relative_to(SOURCE))
    (plugin / BIN / "check.py").chmod(PROGRAM_MODE)


def copy_references(plugin: Path) -> None:
    """Copy the standard and the reference files beside the skill.

    Args:
        plugin: The plugin folder.
    """
    references = plugin / SKILL / "references"
    copy_file(ROOT / "docs" / "java-standard.md", references / "standard.md")
    comfort = ROOT / "testdata" / "comfort"
    for path in sorted(comfort.rglob("*.java")):
        copy_file(path, references / "examples" / path.relative_to(comfort))


def build(out_dir: Path) -> str:
    """Write the marketplace, replacing what was there.

    Args:
        out_dir: The folder to write to.

    Returns:
        The SHA-256 of the checker.
    """
    shutil.rmtree(out_dir, ignore_errors=True)
    plugin = out_dir / NAME
    copy_source(plugin)
    digest = build_zipapp.build(plugin / BIN)
    copy_references(plugin)
    pin_digest(plugin / BIN / "check.py", digest)
    write_json(plugin / "data" / "stages.json", stage_table())
    write_json(out_dir / ".claude-plugin" / "marketplace.json", marketplace())
    return digest


def main() -> int:
    """Build into the folder that the command line names.

    Returns:
        The exit code.
    """
    default = ROOT / "dist" / "plugin"
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    try:
        digest = build(target)
    except BuildError as error:
        print(f"build_plugin: {error}", file=sys.stderr)
        return EXIT_BROKEN
    print(f"{digest}  {target}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
