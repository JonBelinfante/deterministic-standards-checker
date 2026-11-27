"""Run the test suite under a line trace, for the coverage tools (tools/coverage.py and tools/branch.py), with the standard
library only.

A trace slows the code, so the time limit is raised to TRACED_LIMIT_SECONDS while tracing. Tests of the time and nesting limits (tests/test_limits.py) pass without a trace and fail
under one, because the trace makes them exceed their own limits. So a test that fails under the trace is run again on
its own, without the trace. Only a test that also fails then is a problem. The pass or fail of the suite is judged by
`make py-test`, which runs without a trace; the trace is for the record of which lines and arcs ran.
"""
import os
import subprocess
import sys
import unittest

TRACED_LIMIT_SECONDS = 120  # a trace makes the checker many times slower; the five-second limit is tested without a trace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_traced(tracer) -> list:
    """Run every test in this process under `tracer` and return the problems: the failing tests that also fail without a trace."""
    os.chdir(ROOT)
    sys.path.insert(0, ROOT)
    sys.settrace(tracer)
    try:
        from bashcheck.deadline import Deadline  # imported under the trace, so its own lines are counted
        saved = Deadline.__init__.__defaults__
        Deadline.__init__.__defaults__ = (TRACED_LIMIT_SECONDS, None)
        suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
        result = unittest.TextTestRunner(stream=open(os.devnull, "w")).run(suite)
    finally:
        sys.settrace(None)
        Deadline.__init__.__defaults__ = saved
    failed = {getattr(test, "test_case", test).id() for test, _ in result.failures + result.errors}
    problems = []
    for name in sorted(failed):
        done = subprocess.run([sys.executable, "-B", "-m", "unittest", name], cwd=ROOT,
                              capture_output=True, text=True, check=False)
        if done.returncode != 0:
            problems.append(f"{name} fails with and without the trace")
        else:
            print(f"note: {name} fails under the trace and passes without it (time and depth limits)")
    return problems
