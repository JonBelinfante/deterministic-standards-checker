#!/usr/bin/env python3
# python-kind: script
"""Build the Claude plugin for the Bash checker.

Usage:
    python3 -B -m tools.build_plugin [OUTPUT_DIR]
    python3 -B -m tools.build_plugin --install [TARGET_DIR]

The default folder is `dist/plugin`. With `--install` the default is
`$HOME/.claude/local-marketplaces/bashcheck`. It holds a marketplace
with the plugin `bash-standard` in it. The hand-written source is
`plugin/`. The build adds what must never drift from the checker: the
single file and its checksum, the standard, the reference files, and
the stage of every rule. Nothing built is kept in git.

Exit codes:
    0  the marketplace was written.
    1  the wrapper has no single digest placeholder.
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys

from tools import build_zipapp

ROOT = build_zipapp.ROOT
SOURCE = ROOT / "plugin"
NAME = "bash-standard"
MARKETPLACE = "bashcheck"
ENCODING = "utf-8"
NEWLINE = "\n"
PLACEHOLDER = 'EXPECTED_SHA256 = "unbuilt"'
READ_MODE = 0o644
PROGRAM_MODE = 0o755
EXIT_OK = 0
EXIT_BROKEN = 1
INDENT = 2
FIELD_NAME = "name"
BIN = "bin"
SKILL = "skills/bash-standard"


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
    with path.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(text)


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
    with wrapper.open("w", encoding=ENCODING, newline=NEWLINE) as handle:
        handle.write(pinned)


def stage_table() -> dict[str, int]:
    """Read the stage of every rule from the catalogue.

    Returns:
        The stage of each rule, by identifier.
    """
    path = ROOT / "bashcheck" / "data" / "rules.json"
    rules = json.loads(path.read_text(encoding=ENCODING))["rules"]
    return {rule["id"]: rule["stage"] for rule in rules}


def version() -> str:
    """Read the version that the plugin manifest states.

    Returns:
        The version.
    """
    path = SOURCE / ".claude-plugin" / "plugin.json"
    return json.loads(path.read_text(encoding=ENCODING))["version"]


def marketplace() -> dict[str, object]:
    """Describe the marketplace.

    Returns:
        The content of `marketplace.json`.
    """
    return {
        FIELD_NAME: MARKETPLACE,
        "owner": {FIELD_NAME: "Jon Belinfante"},
        "plugins": [{
            FIELD_NAME: NAME,
            "source": f"./{NAME}",
            "description": ("Write Bash to the house standard and che"
                            "ck it with a deterministic checker."),
            "version": version(),
        }],
    }


def default_target() -> Path:
    """Find where the plugin is installed by default.

    Returns:
        The marketplace folder below the home folder.
    """
    return Path.home() / ".claude" / "local-marketplaces" / MARKETPLACE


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
    copy_file(ROOT / "docs" / "bash-standard.md",
              references / "standard.md")
    for path in sorted((ROOT / "testdata" / "comfort").iterdir()):
        if path.suffix == ".sh":
            copy_file(path, references / "examples" / path.name)


def build(out_dir: Path | str) -> str:
    """Write the marketplace, replacing what was there.

    Args:
        out_dir: The folder to write to, as text or a path.

    Returns:
        The SHA-256 of the checker.
    """
    out_dir = Path(out_dir)
    shutil.rmtree(out_dir, ignore_errors=True)
    plugin = out_dir / NAME
    copy_source(plugin)
    digest = build_zipapp.build(plugin / BIN)
    copy_references(plugin)
    pin_digest(plugin / BIN / "check.py", digest)
    write_json(plugin / "data" / "stages.json", stage_table())
    write_json(out_dir / ".claude-plugin" / "marketplace.json",
               marketplace())
    return digest


def main() -> int:
    """Build into the folder that the command line names.

    Returns:
        The exit code.
    """
    arguments = sys.argv[1:]
    if arguments[:1] == ["--install"]:
        target = (Path(arguments[1]) if len(arguments) > 1
                  else default_target())
    else:
        target = (Path(arguments[0]) if arguments
                  else ROOT / "dist" / "plugin")
    try:
        digest = build(target)
    except BuildError as error:
        print(f"build_plugin: {error}", file=sys.stderr)
        return EXIT_BROKEN
    print(f"{digest}  {target}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
