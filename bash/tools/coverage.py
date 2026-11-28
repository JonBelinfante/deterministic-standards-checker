"""Line coverage of the package, with the standard library only (no third-party coverage tool): python3 -B -m tools.coverage

Executable lines come from the compiled code objects (dis.findlinestarts), less two kinds of line that run no code:
a docstring, and the body of an abstract hook (a function whose body is only `raise NotImplementedError`, which each
subclass overrides). Lines run come from a sys.settrace line trace of the whole test suite run in this process. The tool fails (exit 1) below 100 per cent, the requirement (PRD AC6; test
strategy section 9). Branch coverage is not measured. Subprocess runs (the built file, in test_build) are not traced.
"""
import ast
import dis
import glob
import os
import sys
import types

from tools import traced

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGE = os.path.join(ROOT, "bashcheck")


def not_code(source: str) -> set:
    """The lines that hold a docstring or the body of an abstract hook: they are not executed, so they are not counted."""
    out = set()
    for node in ast.walk(ast.parse(source)):
        if _is_docstring(node):
            out.update(range(node.lineno, node.end_lineno + 1))
        if isinstance(node, ast.FunctionDef):
            out |= _abstract_body(node)
    return out


def _is_docstring(node: ast.AST) -> bool:
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)


def _abstract_body(node: ast.FunctionDef) -> set:
    """The lines of a body that is only `raise NotImplementedError`: every subclass overrides it."""
    body = node.body[1:] if ast.get_docstring(node) is not None else node.body
    if len(body) == 1 and isinstance(body[0], ast.Raise) and _raises_not_implemented(body[0]):
        return set(range(body[0].lineno, body[0].end_lineno + 1))
    return set()


def _raises_not_implemented(statement: ast.Raise) -> bool:
    exc = statement.exc
    if exc is None:
        return False
    exc = exc.func if isinstance(exc, ast.Call) else exc
    return isinstance(exc, ast.Name) and exc.id == "NotImplementedError"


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

    problems = traced.run_traced(tracer)
    if problems:
        print("\n".join(problems))
        print(f"the tests failed: {len(problems)} tests fail with and without the trace")
        return 1
    return report(run)


def report(run: dict) -> int:
    """Print each executable line that did not run and the percentage; 0 if every line ran, else 1."""
    total = missed = 0
    for path in sorted(glob.glob(os.path.join(PACKAGE, "**", "*.py"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            source = f.read()
            lines = executable_lines(compile(source, path, "exec"), set()) - not_code(source)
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
