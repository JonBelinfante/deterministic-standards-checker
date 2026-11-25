"""Build the single-file deliverable: dist/dockerfilecheck.pyz and dist/dockerfilecheck.pyz.sha256 (PRD AC15, AC17; Dockerfile decision 003 and the Bash decision 008 pattern).

The same files always give the same bytes: entries are sorted, every timestamp is 1 January 1980, nothing is
compressed (so no zlib version can change the output), `__pycache__` is left out, and the first line is fixed.

    python3 -B -m tools.build_zipapp [OUTPUT_DIR]       (default: dist)
"""
import hashlib
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHEBANG = b"#!/usr/bin/env python3\n"
MAIN = b"import sys\n\nfrom dockerfilecheck.cli import main\n\nsys.exit(main(sys.argv[1:]))\n"
KEEP = (".py", ".json", ".txt")


def package_files():
    """(name inside the archive, path on disk) for every file of the package, sorted by name."""
    found = []
    for folder, dirs, names in os.walk(os.path.join(ROOT, "dockerfilecheck")):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for name in sorted(names):
            if name.endswith(KEEP):
                path = os.path.join(folder, name)
                found.append((os.path.relpath(path, ROOT).replace(os.sep, "/"), path))
    return sorted(found)


def build(out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "dockerfilecheck.pyz")
    entries = [("__main__.py", MAIN)]
    for name, path in package_files():
        with open(path, "rb") as source:
            entries.append((name, source.read()))
    with open(target, "wb") as f:
        f.write(SHEBANG)
        with zipfile.ZipFile(f, "w", zipfile.ZIP_STORED) as archive:
            for name, data in sorted(entries):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_STORED
                info.external_attr = 0o644 << 16
                info.create_system = 3
                archive.writestr(info, data)
    os.chmod(target, 0o755)
    with open(target, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    with open(target + ".sha256", "w", encoding="utf-8") as f:
        f.write(f"{digest}  dockerfilecheck.pyz\n")
    return digest


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dist")))
