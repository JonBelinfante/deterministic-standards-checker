#!/usr/bin/env python3
# python-kind: script
"""Build the single-file checker: dist/javacheck.pyz and its checksum.

Usage:
    python3.12 -B -m tools.build_zipapp [OUTPUT_DIR]

The same files always give the same bytes. The entries are sorted, every
time stamp is 1 January 1980, nothing is compressed so that no zlib
version can change the output, caches are left out, and the first line
is fixed.

Exit codes:
    0  the file and its checksum were written.
"""

__all__ = [
    "ARCHIVE",
    "CACHE",
    "CHECKSUM",
    "ENCODING",
    "EPOCH",
    "EXIT_OK",
    "FILE_MODE",
    "KEEP",
    "MAIN",
    "MODE_SHIFT",
    "PACKAGE",
    "PROGRAM_MODE",
    "ROOT",
    "SHEBANG",
    "UNIX",
    "build",
    "entries",
    "main",
    "package_files",
    "write_archive",
]

import hashlib
from pathlib import Path
import stat
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "javacheck"
ARCHIVE = "javacheck.pyz"
CHECKSUM = ".sha256"
ENCODING = "utf-8"
SHEBANG = b"#!/usr/bin/env python3\n"
# The entry refuses an older interpreter before it imports the package,
# which such an interpreter cannot load.
MAIN = (
    b"import sys\n\n"
    b"if sys.version_info < (3, 12):\n"
    b"    sys.stderr.write('javacheck: Python 3.12 or later is needed, '\n"
    b"                     'this is %d.%d: no verdict\\n'\n"
    b"                     % tuple(sys.version_info[:2]))\n"
    b"    sys.exit(3)\n\n"
    b"from javacheck.cli import main\n\n"
    b"sys.exit(main(sys.argv[1:]))\n"
)
KEEP = (".py", ".json")
CACHE = "__pycache__"
EPOCH = (1980, 1, 1, 0, 0, 0)
FILE_MODE = 0o644
PROGRAM_MODE = 0o755
UNIX = 3
MODE_SHIFT = 16
EXIT_OK = 0


def package_files() -> list[tuple[str, Path]]:
    """List the files of the package that the archive carries.

    Returns:
        The name inside the archive and the path on disk, by name.
    """
    found = [
        (path.relative_to(ROOT).as_posix(), path)
        for path in (ROOT / PACKAGE).rglob("*")
        if path.suffix in KEEP and CACHE not in path.parts
    ]
    return sorted(found)


def entries() -> list[tuple[str, bytes]]:
    """Read every entry of the archive.

    Returns:
        The name and the bytes of each entry, by name.
    """
    found = [("__main__.py", MAIN)]
    found.extend((name, path.read_bytes()) for name, path in package_files())
    return sorted(found)


def write_archive(target: Path) -> None:
    """Write the archive with fixed bytes.

    Args:
        target: The path of the file.
    """
    with target.open("wb") as handle:
        handle.write(SHEBANG)
        with zipfile.ZipFile(handle, "w", zipfile.ZIP_STORED) as archive:
            for name, data in entries():
                info = zipfile.ZipInfo(name, date_time=EPOCH)
                info.compress_type = zipfile.ZIP_STORED
                info.external_attr = FILE_MODE << MODE_SHIFT
                info.create_system = UNIX
                archive.writestr(info, data)
    target.chmod(PROGRAM_MODE | stat.S_IFREG)


def build(out_dir: Path) -> str:
    """Build the archive and write its checksum beside it.

    Args:
        out_dir: The folder to write to. It is made when it is missing.

    Returns:
        The SHA-256 of the archive, in hexadecimal.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / ARCHIVE
    write_archive(target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    line = f"{digest}  {ARCHIVE}\n"
    (out_dir / (ARCHIVE + CHECKSUM)).write_text(line, encoding=ENCODING)
    return digest


def main() -> int:
    """Build into the folder that the command line names.

    Returns:
        The exit code.
    """
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"
    print(build(out_dir))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
