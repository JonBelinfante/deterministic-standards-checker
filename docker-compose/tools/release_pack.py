"""Build the release pack that goes on the GitHub Release beside the checker (Compose decision 015).

    python3 -B -m tools.release_pack --version X.Y.Z [--out DIR]      (default DIR: dist)

Needs docs/releases/X.Y.Z.md (written by tools.bump_version) and the build in DIR (make py-build, make plugin-build and the
plugin archive). Writes, in DIR:
    release-pack-X.Y.Z.md       the release record with the checksums, the commit, the tag and the machine that built it
    comfort-trail-X.Y.Z.json    the verdict (JSON) on the reference Compose files

The binaries are not kept in git; this pack is how a release is told apart from the next. Run from the docker-compose/ folder.
"""
import argparse
import hashlib
import os
import platform
import subprocess
import sys

DOCKER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Problem(Exception):
    """Something is missing, and no pack was written."""


def sha256_of(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run(command: list, cwd: str) -> str:
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    return done.stdout.strip() if done.returncode == 0 else ""


def write_trail(root: str, target: str) -> None:
    """The JSON verdict on the reference files, by the command line itself, so the pack holds what a person would get."""
    comfort = os.path.join(root, "testdata", "comfort")
    names = sorted(n for n in os.listdir(comfort) if n.endswith(".yaml"))
    done = subprocess.run([sys.executable, "-B", "-m", "composecheck", "check", "--root", comfort, "--env-file", ".env.example",
                           "--format", "json"] + names, cwd=root, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise Problem("the reference files do not conform, so there is no trail to keep:\n" + done.stdout[-1500:])
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(done.stdout)


def pack_text(record: str, version: str, facts: dict) -> str:
    """The record, then what only the build knows."""
    rows = "\n".join(f"| `{name}` | `{digest}` |" for name, digest in facts["files"])
    return (record.rstrip("\n") + "\n\n## The build\n\n"
            f"- Tag: `compose-v{version}`\n- Commit: `{facts['commit'] or 'unknown'}`\n"
            f"- Built with Python {facts['python']} on {facts['platform']}\n\n"
            "| File | SHA-256 |\n|---|---|\n" + rows + "\n\n"
            "Only `composecheck.pyz` is reproducible: another machine must get the same checksum, and "
            "`docker-compose-release.yml` checks that on a clean runner. The plugin archive is not byte-reproducible; its checksum "
            "says which file this record describes. Check a download with `check.py --verify SHA256`.\n")


def _built_files(out: str, version: str) -> list:
    """The checker, its checksum and the plugin archive, which must be built before the pack is."""
    needed = [os.path.join(out, name) for name in ("composecheck.pyz", "composecheck.pyz.sha256",
                                                    f"compose-standard-plugin-{version}.tar.gz")]
    missing = [p for p in needed if not os.path.isfile(p)]
    if missing:
        raise Problem("not built yet: " + ", ".join(missing))
    return needed


def build(root: str, version: str, out: str, records: str = "") -> list:
    record_path = os.path.join(records or os.path.join(root, "docs", "releases"), f"{version}.md")
    if not os.path.isfile(record_path):
        raise Problem(f"{record_path} is missing: run tools.bump_version first")
    needed = _built_files(out, version)
    with open(record_path, encoding="utf-8") as f:
        record = f.read()
    files = [(os.path.basename(p), sha256_of(p)) for p in needed if not p.endswith(".sha256")]
    facts = {"files": files, "commit": run(["git", "rev-parse", "HEAD"], root), "python": platform.python_version(),
             "platform": platform.platform()}
    trail = os.path.join(out, f"comfort-trail-{version}.json")
    write_trail(root, trail)
    pack = os.path.join(out, f"release-pack-{version}.md")
    with open(pack, "w", encoding="utf-8", newline="\n") as f:
        f.write(pack_text(record, version, facts))
    return [pack, trail]


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="release_pack")
    parser.add_argument("--version", required=True)
    parser.add_argument("--out", default=os.path.join(DOCKER_DIR, "dist"))
    args = parser.parse_args(argv)
    try:
        for path in build(DOCKER_DIR, args.version, args.out):
            print(path)
    except Problem as problem:
        print(f"release_pack: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
