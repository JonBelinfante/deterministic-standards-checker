"""Line coverage of the package, with the standard library only (no third-party coverage tool): python3 -B -m tools.coverage

Executable lines come from the compiled code objects (dis.findlinestarts), lines run from a sys.settrace line trace of
the whole test suite run in this process. The tool fails (exit 1) below 100 per cent, the requirement (PRD AC6; test
strategy section 9). Branch coverage is not measured. Subprocess runs (the built file, in test_build) are not traced.
"""
import dis
import glob
import os
import sys
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGE = os.path.join(ROOT, "dockerfilecheck")


def executable_lines(code: types.CodeType, out: set) -> set:
    for _, line in dis.findlinestarts(code):
        out.add(line)
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            executable_lines(const, out)
    return out


def main() -> int:
    run = {}

    def tracer(frame, event, arg):
        path = frame.f_code.co_filename
        if not path.startswith(PACKAGE):
            return None
        if event == "line":
            run.setdefault(path, set()).add(frame.f_lineno)
        return tracer

    os.chdir(ROOT)
    sys.path.insert(0, ROOT)
    sys.settrace(tracer)
    try:
        suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
        result = unittest.TextTestRunner(stream=open(os.devnull, "w")).run(suite)
    finally:
        sys.settrace(None)
    if not result.wasSuccessful():
        print(f"the tests failed: {len(result.failures)} failures, {len(result.errors)} errors")
        return 1
    total = missed = 0
    for path in sorted(glob.glob(os.path.join(PACKAGE, "**", "*.py"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            lines = executable_lines(compile(f.read(), path, "exec"), set())
        gone = sorted(lines - run.get(path, set()))
        total += len(lines)
        missed += len(gone)
        for number in gone:
            print(f"{os.path.relpath(path, ROOT)}:{number}: not run")
    percent = 100.0 * (total - missed) / total
    print(f"{total} executable lines, {missed} not run: {percent:.1f}% line coverage")
    return 0 if missed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
