"""Copy covtrace (the coverage tool in its own repository) into vendor/python_code_coverage_check/ and record where it came from.

    python3 tools/vendor_covtrace.py PATH_TO_CHECKOUT

The checkout must be clean. The copy is the folder `covtrace/` and nothing else. The file `SOURCE` beside it names the
repository, the commit, the version and the SHA-256 of every file, and tools/test_vendored.py checks the copy against it with no
network. To change the tool, change it in its repository, commit there, and run this again. Standard library only.
"""
import hashlib
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "vendor", "python_code_coverage_check")
REPOSITORY = "https://github.com/JonBelinfante/python_code_coverage_check"


def digest(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def files_of(folder: str) -> list:
    """The .py files of the copied package, relative to the folder that holds it, in a fixed order."""
    found = []
    for here, dirs, names in os.walk(os.path.join(folder, "covtrace")):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        found += [os.path.relpath(os.path.join(here, n), folder).replace(os.sep, "/") for n in sorted(names) if n.endswith(".py")]
    return found


def git(checkout: str, *args: str) -> str:
    done = subprocess.run(["git", "-C", checkout, *args], capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed in {checkout}: {done.stderr.strip()}")
    return done.stdout.strip()


def version_of(checkout: str) -> str:
    with open(os.path.join(checkout, "covtrace", "__init__.py"), encoding="utf-8") as f:
        return next(line.split('"')[1] for line in f if line.startswith("__version__"))


def source_text(folder: str, commit: str, version: str) -> str:
    lines = [f"repository: {REPOSITORY}", f"commit: {commit}", f"version: {version}", ""]
    lines += [f"{digest(os.path.join(folder, name))}  {name}" for name in files_of(folder)]
    return "\n".join(lines) + "\n"


def vendor(checkout: str) -> int:
    if git(checkout, "status", "--porcelain"):
        print(f"{checkout} has changes that are not committed: commit them there first", file=sys.stderr)
        return 1
    commit, version = git(checkout, "rev-parse", "HEAD"), version_of(checkout)
    shutil.rmtree(TARGET, ignore_errors=True)
    shutil.copytree(os.path.join(checkout, "covtrace"), os.path.join(TARGET, "covtrace"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    with open(os.path.join(TARGET, "SOURCE"), "w", encoding="utf-8", newline="\n") as f:
        f.write(source_text(TARGET, commit, version))
    print(f"vendored covtrace {version} at commit {commit[:12]} ({len(files_of(TARGET))} files) into vendor/python_code_coverage_check")
    return 0


if __name__ == "__main__":
    sys.exit(vendor(sys.argv[1]) if len(sys.argv) == 2 else print(__doc__.strip().split("\n\n")[0], file=sys.stderr) or 2)
