"""Build the Claude plugin (decision 019): dist/plugin/ holds a marketplace with the plugin `bash-standard` in it.

The hand-written source is plugin/. The build adds what must never drift from the checker: bashcheck.pyz and its
checksum, the standard, the reference scripts, and the stage of every rule. Nothing built is kept in git.

    python3 -B -m tools.build_plugin [OUTPUT_DIR]               (default: dist/plugin)
    python3 -B -m tools.build_plugin --install [TARGET_DIR]     (default: $HOME/.claude/local-marketplaces/bashcheck)
"""
import json
import os
import shutil
import sys

from tools import build_zipapp

ROOT = build_zipapp.ROOT
SOURCE = os.path.join(ROOT, "plugin")
NAME = "bash-standard"
MARKETPLACE = "bashcheck"


def copy_file(source: str, target: str) -> None:
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(source, target)
    os.chmod(target, 0o644)


def write_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")


def pin_digest(wrapper: str, digest: str) -> None:
    """Write the checker's SHA-256 into the wrapper, so replacing the checker takes two changes (decision 019)."""
    with open(wrapper, encoding="utf-8") as f:
        text = f.read()
    placeholder = 'EXPECTED_SHA256 = "unbuilt"'
    if text.count(placeholder) != 1:
        raise SystemExit("check.py has no single EXPECTED_SHA256 placeholder")
    with open(wrapper, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(placeholder, f'EXPECTED_SHA256 = "{digest}"'))


def stage_table() -> dict:
    with open(os.path.join(ROOT, "bashcheck", "data", "rules.json"), encoding="utf-8") as f:
        rules = json.load(f)["rules"]
    return {rule["id"]: rule["stage"] for rule in rules}


def marketplace(version: str) -> dict:
    return {
        "name": MARKETPLACE,
        "owner": {"name": "Jon Belinfante"},
        "plugins": [{
            "name": NAME,
            "source": f"./{NAME}",
            "description": "Write Bash to the house standard and check it with a deterministic checker.",
            "version": version,
        }],
    }


def build(out_dir: str) -> str:
    """Write the marketplace into out_dir (replacing what was there) and return the checker's SHA-256."""
    shutil.rmtree(out_dir, ignore_errors=True)
    plugin = os.path.join(out_dir, NAME)
    for folder, dirs, names in os.walk(SOURCE):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for name in sorted(names):
            path = os.path.join(folder, name)
            copy_file(path, os.path.join(plugin, os.path.relpath(path, SOURCE)))
    os.chmod(os.path.join(plugin, "bin", "check.py"), 0o755)
    digest = build_zipapp.build(os.path.join(plugin, "bin"))
    references = os.path.join(plugin, "skills", "bash-standard", "references")
    copy_file(os.path.join(ROOT, "docs", "bash-standard.md"), os.path.join(references, "standard.md"))
    comfort = os.path.join(ROOT, "testdata", "comfort")
    for name in sorted(n for n in os.listdir(comfort) if n.endswith(".sh")):
        copy_file(os.path.join(comfort, name), os.path.join(references, "examples", name))
    pin_digest(os.path.join(plugin, "bin", "check.py"), digest)
    write_json(os.path.join(plugin, "data", "stages.json"), stage_table())
    with open(os.path.join(SOURCE, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        version = json.load(f)["version"]
    write_json(os.path.join(out_dir, ".claude-plugin", "marketplace.json"), marketplace(version))
    return digest


def default_target() -> str:
    return os.path.join(os.path.expanduser("~"), ".claude", "local-marketplaces", MARKETPLACE)


if __name__ == "__main__":
    arguments = sys.argv[1:]
    if arguments[:1] == ["--install"]:
        target = arguments[1] if len(arguments) > 1 else default_target()
    else:
        target = arguments[0] if arguments else os.path.join(ROOT, "dist", "plugin")
    print(f"{build(target)}  {target}")
