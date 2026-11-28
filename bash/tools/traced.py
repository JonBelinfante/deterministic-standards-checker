"""Run the test suite under a line trace, for the coverage tools (tools/coverage.py and tools/branch.py), with the standard
library only.

A trace slows the code, so the time limit is raised to TRACED_LIMIT_SECONDS while tracing. Tests of the time and nesting limits (tests/test_limits.py) pass without a trace and fail
under one, because the trace makes them exceed their own limits. So a test that fails under the trace is run again on
its own, without the trace. Only a test that also fails then is a problem. The pass or fail of the suite is judged by
`make py-test`, which runs without a trace; the trace is for the record of which lines and arcs ran.

Observability: every test class is logged to standard error with the tests it ran and the time it took, and a parallel run
prints a line every HEARTBEAT_SECONDS. The logs never reach standard output and never change a result.

Parallel: the test classes are shared among `--jobs N` worker processes (default: the cores, at most DEFAULT_JOBS_LIMIT). Each
worker traces its share and writes the lines run and the arcs taken to a file; the parent takes the union. A union does not
depend on order, so the result is the same as one process gives (`--jobs 1`). The shares are balanced by the seconds each
class took in an earlier traced run, kept in tools/class_seconds.json (refresh it with `--record`; a class not in the
table counts as the median). The same table gives the same shares, so the same classes always go to the same worker.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

TRACED_LIMIT_SECONDS = 120  # a trace makes the checker many times slower; the five-second limit is tested without a trace
DEFAULT_JOBS_LIMIT = 4
HEARTBEAT_SECONDS = 30

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECONDS_FILE = os.path.join(ROOT, "tools", "class_seconds.json")
TIMES: dict = {}  # the seconds each class took in this process, for --record


def clock(moment: float = None) -> str:
    """The time of day in UTC, to the millisecond: 12:01:03.482Z."""
    moment = time.time() if moment is None else moment
    return time.strftime("%H:%M:%S", time.gmtime(moment)) + f".{int(moment * 1000) % 1000:03d}Z"


def load_now() -> str:
    """The one-minute load average of the machine, so a slow run can be read against what else was running."""
    return f"load {os.getloadavg()[0]:.1f}"


def say(text: str) -> None:
    """One line of progress to standard error, with the time of day it was written."""
    print(f"{clock()} {text}", file=sys.stderr, flush=True)


def unit_names() -> list:
    """The units a worker runs: every test class of the suite as `module.Class`, sorted, as the loader finds them."""
    found = set()

    def visit(item) -> None:
        for test in item:
            if isinstance(test, unittest.TestSuite):
                visit(test)
            else:
                found.add(f"{type(test).__module__}.{type(test).__qualname__}")

    visit(unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), top_level_dir=ROOT))
    return sorted(found)


def recorded_seconds(path: str = SECONDS_FILE) -> dict:
    """The seconds each class took in an earlier traced run (empty when there is no table)."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def shares(names: list, jobs: int, seconds: dict = None) -> list:
    """The classes shared among `jobs` workers: longest first, each to the worker with the least so far. A class with no
    recorded time counts as the median. Fixed by the table and the names alone."""
    seconds = recorded_seconds() if seconds is None else seconds
    known = sorted(seconds.values())
    typical = known[len(known) // 2] if known else 1.0
    weight = {name: seconds.get(name, typical) for name in names}
    loads = [0.0] * jobs
    given = [[] for _ in range(jobs)]
    for name in sorted(names, key=lambda n: (-weight[n], n)):
        lightest = loads.index(min(loads))
        given[lightest].append(name)
        loads[lightest] += weight[name]
    return [sorted(each) for each in given]


def run_units(names: list, label: str = "") -> list:
    """Run each named test class in this process and log it. Returns the ids of the tests that failed or erred."""
    runner = unittest.TextTestRunner(stream=open(os.devnull, "w"))
    failed = []
    started = time.monotonic()
    for number, name in enumerate(names, 1):
        before, began = time.monotonic(), time.time()
        result = runner.run(unittest.defaultTestLoader.loadTestsFromName(name))
        TIMES[name] = round(time.monotonic() - before, 1)
        failed += [getattr(test, "test_case", test).id() for test, _ in result.failures + result.errors]
        say(f"{label}[{number}/{len(names)}] {name}: {result.testsRun} tests, {TIMES[name]:.1f}s, started {clock(began)}, "
            f"{time.monotonic() - started:.0f}s into the share, {load_now()}")
    return failed


def chosen_units(shard: tuple = None) -> list:
    """All the test classes, or the share (number from 1, count) of them that one worker runs."""
    names = unit_names()
    return names if shard is None else shares(names, shard[1])[shard[0] - 1]


def run_traced(tracer, shard: tuple = None, label: str = "") -> list:
    """Run the test classes (all, or one worker's share) in this process under `tracer` and return the problems: the failing tests
    that also fail without a trace. The classes are found under the trace, so the lines they import are counted."""
    os.chdir(ROOT)
    sys.path.insert(0, ROOT)
    sys.settrace(tracer)
    try:
        from bashcheck.deadline import Deadline  # imported under the trace, so its own lines are counted
        saved = Deadline.__init__.__defaults__
        Deadline.__init__.__defaults__ = (TRACED_LIMIT_SECONDS, None)
        failed = run_units(chosen_units(shard), label)
    finally:
        sys.settrace(None)
        Deadline.__init__.__defaults__ = saved
    return untraced_problems(sorted(set(failed)))


def untraced_problems(failed: list) -> list:
    """Run each failed test again without the trace; only one that fails there too is a problem."""
    problems = []
    for name in failed:
        done = subprocess.run([sys.executable, "-B", "-m", "unittest", name], cwd=ROOT,
                              capture_output=True, text=True, check=False)
        if done.returncode != 0:
            problems.append(f"{name} fails with and without the trace")
        else:
            say(f"note: {name} fails under the trace and passes without it (time and depth limits)")
    return problems


class LineTracer:
    """A line trace of `package` that records the lines that ran, for the line report. It records no arcs."""

    def __init__(self, package: str) -> None:
        self.package = package
        self.taken: set = set()
        self.run: dict = {}

    def __call__(self, frame, event, arg):
        path = frame.f_code.co_filename
        if not path.startswith(self.package):
            return None
        if event == "line":
            self.run.setdefault(path, set()).add(frame.f_lineno)
        return self


def options(argv: list = None):
    """The command line: --jobs N for the parent; --shard I/N and --out FILE are what a worker is started with."""
    parser = argparse.ArgumentParser(description="Trace the test suite and report coverage (standard library only).")
    parser.add_argument("--jobs", type=int, default=min(DEFAULT_JOBS_LIMIT, os.cpu_count() or 1),
                        help="worker processes (1 runs everything in this process)")
    parser.add_argument("--record", action="store_true", help="write the seconds each class took to tools/class_seconds.json")
    parser.add_argument("--shard", help=argparse.SUPPRESS)
    parser.add_argument("--out", help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def save(path: str, tracer, problems: list, timing: dict = None) -> None:
    """Write what a worker found: the arcs taken, the lines run, the problems and how the time went."""
    data = {"taken": sorted([list(arc) for arc in tracer.taken]),
            "run": {name: sorted(lines) for name, lines in sorted(tracer.run.items())},
            "problems": problems, "seconds": TIMES, "timing": timing or {}}
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f)


def load(paths: list) -> tuple:
    """The union of what the workers found: (arcs taken, lines run by file, problems)."""
    taken, run, problems = set(), {}, []
    for path in paths:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        taken |= {tuple(arc) for arc in data["taken"]}
        for name, lines in data["run"].items():
            run.setdefault(name, set()).update(lines)
        problems += data["problems"]
    return taken, run, sorted(problems)


def work(make_tracer, shard: str, out: str) -> int:
    """A worker: trace the classes of share I of N (I from 1) and write the result to `out`."""
    number, count = (int(part) for part in shard.split("/"))
    label, began = f"[worker {number}/{count}] ", time.time()
    say(f"{label}started, {load_now()}")
    tracer = make_tracer()
    problems = run_traced(tracer, (number, count), label=label)
    timing = {"worker": number, "began": began, "finished": time.time(), "classes": len(TIMES), "busy": round(sum(TIMES.values()), 1),
              "expected": round(sum(recorded_seconds().get(name, 0.0) for name in TIMES), 1)}
    say(f"{label}finished: {timing['classes']} classes, {timing['busy']}s of tests in {timing['finished'] - began:.0f}s, {load_now()}")
    save(out, tracer, problems, timing)
    return 0


def start_workers(tool: str, jobs: int, folder: str) -> list:
    """Start the worker processes of `tool` (a module such as tools.branch); return (process, output file) pairs."""
    started = []
    for number in range(1, jobs + 1):
        out = os.path.join(folder, f"worker-{number}.json")
        command = [sys.executable, "-B", "-m", tool, "--shard", f"{number}/{jobs}", "--out", out]
        started.append((subprocess.Popen(command, cwd=ROOT), out))
    return started


def wait_for(started: list) -> list:
    """Wait for the workers with a heartbeat; return the exit codes."""
    begun = time.monotonic()
    codes = []
    for process, _ in started:
        while True:
            try:
                codes.append(process.wait(timeout=HEARTBEAT_SECONDS))
                break
            except subprocess.TimeoutExpired:
                say(f"still tracing: {len(codes)} of {len(started)} workers done after {time.monotonic() - begun:.0f}s, {load_now()}")
    return codes


def merged_seconds(paths: list) -> dict:
    """The seconds per class from the workers' files."""
    seconds = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            seconds.update(json.load(f)["seconds"])
    return seconds


def write_seconds(seconds: dict, path: str = SECONDS_FILE) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(sorted(seconds.items())), f, indent=1)
        f.write("\n")
    say(f"wrote the seconds of {len(seconds)} classes to {os.path.relpath(path, ROOT)}")


def worker_report(paths: list, begun: float) -> list:
    """The table of how the workers spent the run: classes, the seconds the table expected and the seconds it took, when each
    started and finished (seconds after the run began), and how long each sat idle at the end waiting for the last."""
    rows = []
    for path in paths:
        with open(path, encoding="utf-8") as f:
            rows.append(json.load(f)["timing"])
    last = max(row["finished"] for row in rows)
    lines = ["worker  classes  expected  took  started  finished  idle at the end"]
    for row in rows:
        lines.append(f"{row['worker']:>6}  {row['classes']:>7}  {row['expected']:>7.0f}s  {row['busy']:>3.0f}s  "
                     f"{row['began'] - begun:>6.0f}s  {row['finished'] - begun:>7.0f}s  {last - row['finished']:>14.0f}s")
    idle = sum(last - row["finished"] for row in rows)
    span = (last - begun) * len(rows)
    lines.append(f"the run took {last - begun:.0f}s; the workers sat idle for {idle:.0f}s of {span:.0f}s ({100.0 * idle / span:.0f}%)")
    return lines


def collect_from_workers(tool: str, jobs: int, record: bool) -> tuple:
    """Start `jobs` workers, wait for them with a heartbeat, print how they spent the run and take the union of what they found."""
    begun = time.time()
    say(f"tracing the suite with {jobs} workers on {os.cpu_count()} cores, {load_now()}; each class is logged as it finishes")
    with tempfile.TemporaryDirectory() as folder:
        started = start_workers(tool, jobs, folder)
        codes = wait_for(started)
        if any(codes):
            return set(), {}, [f"worker {n} exited with status {code}" for n, code in enumerate(codes, 1) if code]
        outs = [out for _, out in started]
        for line in worker_report(outs, begun):
            say(line)
        if record:
            write_seconds(merged_seconds(outs))
        return load(outs)


def collect(tool: str, make_tracer, jobs: int, record: bool = False) -> tuple:
    """(arcs taken, lines run, problems) for the whole suite: in this process for one job, else from `jobs` workers. With
    `record`, the seconds each class took are written to the table that balances the shares."""
    if jobs > 1:
        return collect_from_workers(tool, jobs, record)
    tracer = make_tracer()
    say(f"tracing the suite in this process, {load_now()}")
    problems = run_traced(tracer)
    if record:
        write_seconds(TIMES)
    return tracer.taken, tracer.run, problems
