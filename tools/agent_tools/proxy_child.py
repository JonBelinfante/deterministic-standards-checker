#!/usr/bin/env python3
# python-kind: script
"""Run a proxy tester's detectors over files and print their hits.

Usage:
    python3 -I -B proxy_child.py DETECTORS.py ROOT PATH...

`proxy_run` starts this in a process of its own, in isolated mode, so
that nothing beside the files under test can shadow an import. The
detectors file defines DETECTORS, a dictionary from a rule to a
function that takes a file's text and returns line numbers. The files
are read as text and never run.

Exit codes:
    0  every detector ran on every file.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Iterable, Sequence
import importlib.util
import json
from pathlib import Path
import sys

ENCODING = "utf-8"
EXIT_OK = 0


def _load(
    path: Path,
) -> dict[str, Callable[[str], Iterable[int]]]:
    spec = importlib.util.spec_from_file_location("proxy_detectors", path)
    if spec is None or spec.loader is None:
        message = f"{path.name} is not a Python file"
        raise ImportError(message)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return dict(module.DETECTORS)


def main(argv: Sequence[str] | None = None) -> int:
    """Print the hits of every detector as JSON.

    Args:
        argv: The arguments after the program name. The default is the
            arguments of the process.

    Returns:
        The exit code.
    """
    parser = argparse.ArgumentParser(description="Run proxy detectors.")
    parser.add_argument("detectors", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("paths", nargs="*")
    arguments = parser.parse_args(sys.argv[1:] if argv is None else argv)
    detectors = _load(arguments.detectors)
    hits: dict[str, list[list[object]]] = {rule: [] for rule in detectors}
    unreadable = []
    for name in arguments.paths:
        try:
            text = (arguments.root / name).read_text(encoding=ENCODING)
        except UnicodeDecodeError:
            unreadable.append(name)
            continue
        for rule, detect in detectors.items():
            hits[rule] += [[name, int(line)] for line in detect(text)]
    print(json.dumps({"hits": hits, "unreadable": unreadable}))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
