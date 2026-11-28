"""The traced run of the coverage tools (tools/traced.py): the share of test modules among workers, the saved result of a
worker and the union of several. The coverage run itself is the release gate's (make py-branch)."""
import json
import os
import tempfile
import unittest

from tools import traced


class TheShares(unittest.TestCase):
    NAMES = ["tests.test_build", "tests.test_traced.TheShares", "tests.test_plugin", "tests.test_bump_version", "tests.helpers"]

    def test_every_class_goes_to_exactly_one_worker(self):
        for jobs in (1, 2, 3, 4):
            given = traced.shares(self.NAMES, jobs)
            self.assertEqual(len(given), jobs)
            self.assertEqual(sorted(name for each in given for name in each), sorted(self.NAMES))

    def test_the_same_classes_always_go_to_the_same_worker(self):
        self.assertEqual(traced.shares(self.NAMES, 3), traced.shares(list(reversed(self.NAMES)), 3))

    def test_each_share_is_sorted(self):
        for each in traced.shares(self.NAMES, 2):
            self.assertEqual(each, sorted(each))

    def test_the_whole_suite_is_found_once_per_class(self):
        names = traced.unit_names()
        self.assertEqual(names, sorted(set(names)))
        self.assertIn("tests.test_traced.TheShares", names)

    def test_the_classes_hold_every_test_of_the_suite_once(self):
        loader = unittest.defaultTestLoader
        whole = loader.discover(os.path.join(traced.ROOT, "tests"), top_level_dir=traced.ROOT).countTestCases()
        parts = sum(loader.loadTestsFromName(name).countTestCases() for name in traced.unit_names())
        self.assertEqual(parts, whole)


class TheBalance(unittest.TestCase):
    SECONDS = {"a": 90.0, "b": 50.0, "c": 40.0, "d": 30.0, "e": 20.0, "f": 10.0}

    def _loads(self, jobs):
        return [sum(self.SECONDS[n] for n in each) for each in traced.shares(list(self.SECONDS), jobs, self.SECONDS)]

    def test_the_shares_are_balanced_by_the_recorded_seconds(self):
        self.assertEqual(self._loads(2), [120.0, 120.0])
        self.assertLessEqual(max(self._loads(3)) - min(self._loads(3)), 20.0)

    def test_a_module_with_no_recorded_time_counts_as_the_median(self):
        given = traced.shares(["a", "b", "new"], 2, {"a": 10.0, "b": 10.0, "c": 10.0})
        self.assertEqual(sorted(name for each in given for name in each), ["a", "b", "new"])
        self.assertEqual(sorted(len(each) for each in given), [1, 2])

    def test_the_recorded_table_names_classes_that_exist(self):
        self.assertTrue(set(traced.recorded_seconds()) <= set(traced.unit_names()))

    def test_the_seconds_are_written_sorted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "t.json")
            traced.write_seconds({"b": 2.0, "a": 1.0}, path)
            self.assertEqual(list(traced.recorded_seconds(path)), ["a", "b"])

    def test_no_table_gives_no_seconds(self):
        self.assertEqual(traced.recorded_seconds("/nonexistent/table.json"), {})


class TheLog(unittest.TestCase):
    def test_the_clock_is_utc_to_the_millisecond(self):
        self.assertEqual(traced.clock(0.0), "00:00:00.000Z")
        self.assertEqual(traced.clock(3661.482), "01:01:01.482Z")

    def test_the_worker_table_shows_the_idle_time_at_the_end(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for number, (began, finished) in enumerate([(100.0, 130.0), (100.0, 160.0)], 1):
                path = os.path.join(folder, f"{number}.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump({"timing": {"worker": number, "began": began, "finished": finished, "classes": 5,
                                          "busy": 28.0, "expected": 30.0}}, f)
                paths.append(path)
            lines = traced.worker_report(paths, 99.0)
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[1].rstrip().endswith("30s"))
        self.assertTrue(lines[2].rstrip().endswith("0s"))
        self.assertEqual(lines[3], "the run took 61s; the workers sat idle for 30s of 122s (25%)")


class _Found:
    def __init__(self, taken, run):
        self.taken, self.run = taken, run


class TheSavedResult(unittest.TestCase):
    def test_the_union_of_two_workers_holds_everything_of_both(self):
        with tempfile.TemporaryDirectory() as folder:
            one, two = os.path.join(folder, "1.json"), os.path.join(folder, "2.json")
            traced.save(one, _Found({("a.py", 1, 2)}, {"a.py": {1, 2}}), ["t1"])
            traced.save(two, _Found({("a.py", 2, 3), ("a.py", 1, 2)}, {"a.py": {2, 3}, "b.py": {7}}), ["t0"])
            taken, run, problems = traced.load([one, two])
        self.assertEqual(taken, {("a.py", 1, 2), ("a.py", 2, 3)})
        self.assertEqual(run, {"a.py": {1, 2, 3}, "b.py": {7}})
        self.assertEqual(problems, ["t0", "t1"])

    def test_the_union_does_not_depend_on_the_order(self):
        with tempfile.TemporaryDirectory() as folder:
            one, two = os.path.join(folder, "1.json"), os.path.join(folder, "2.json")
            traced.save(one, _Found({("a.py", 1, 2)}, {"a.py": {1}}), [])
            traced.save(two, _Found({("b.py", 4, 5)}, {"b.py": {4}}), [])
            self.assertEqual(traced.load([one, two]), traced.load([two, one]))


class TheOptions(unittest.TestCase):
    def test_one_job_runs_in_this_process_and_the_default_is_between_one_and_four(self):
        self.assertEqual(traced.options(["--jobs", "1"]).jobs, 1)
        self.assertTrue(1 <= traced.options([]).jobs <= traced.DEFAULT_JOBS_LIMIT)


if __name__ == "__main__":
    unittest.main()
