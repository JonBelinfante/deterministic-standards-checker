# python-kind: test
"""Running the rules on the files, with fake rules (C-6).

A rule that raises or answers wrongly ends the run with exit 3 and no
report, and nothing of the file is printed back (Markdown decision 004,
design section 6).
"""

from collections.abc import Callable, Sequence
import io
from pathlib import Path
import random
import tempfile
from typing import override
import unittest

from markdowncheck import catalogue, cli, deadline, verdict
from markdowncheck.exits import DidNotRunError
from markdowncheck.orchestrator import Orchestrator
from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.syntax import parse

MARKER = "planted-marker-7f3a"
TEXT = f"# {MARKER}\n\nSee {MARKER}.\n".encode()
NAME = "a.md"
FAULT = "a fault"


def _entry(number: int, stage: int) -> dict[str, object]:
    return {
        "id": f"MKD-FAKE-{number:03d}", "family": "FAKE", "stage": stage,
        "principles": ["P1", "P2"], "text": f"Text {number}.",
        "why": f"Why {number}.", "fix": f"Fix {number}.",
    }


DATA = catalogue.Catalogue({
    "standard": {"name": "Markdown standard", "version": 1},
    "constitutionVersion": 1,
    "principles": [{"id": "P1", "name": "One"}, {"id": "P2", "name": "Two"}],
    "rules": [_entry(1, 3), _entry(2, 1), _entry(3, 4), _entry(4, 4),
              _entry(5, 2)],
})


class _Fake(base.Rule):
    """A rule whose hook is a function that the test gives.

    Attributes:
        rule_id: The identifier of one of the rules of `DATA`.
        hook: What answers for the rule.
    """

    def __init__(self, number: int, hook: Callable[[Source], object]):
        self.rule_id = f"MKD-FAKE-{number:03d}"
        self.hook = hook

    @override
    def check_source(self, source: Source) -> base.Outcome:
        return self.hook(source)


def _answers(number: int, answer: object) -> _Fake:
    return _Fake(number, lambda _: answer)


def _finds(number: int, *places: tuple[int, int, str]) -> _Fake:
    found = tuple(base.Finding(*place) for place in places)
    return _answers(number, base.Outcome(True, found))


def _raises(number: int, error: BaseException) -> _Fake:
    def hook(_: Source) -> object:
        raise error

    return _Fake(number, hook)


def _source(path: str = NAME, data: bytes = TEXT) -> Source:
    return Source(path, data, parse.parse(data))


class _Clock:
    """A clock that moves only when a test moves it.

    Attributes:
        now: The time it gives, in nanoseconds.
    """

    def __init__(self):
        self.now = 0

    def __call__(self) -> int:
        return self.now


def _run(
    rules: Sequence[base.Rule],
    sources: Sequence[Source],
    clock: _Clock | None = None,
) -> tuple[verdict.FileResult, ...]:
    factory = deadline.factory(clock or _Clock())
    return Orchestrator(DATA, rules, factory).check(sources)


class TheJoin(unittest.TestCase):
    def test_a_finding_gets_the_text_of_the_catalogue(self):
        (result,) = _run([_finds(1, (3, 7, FAULT))], [_source()])
        self.assertEqual(
            result.reports,
            (verdict.Report("MKD-FAKE-001", ("P1", "P2"), 3, 7, FAULT,
                            "Why 1.", "Fix 1."),),
        )

    def test_a_rule_is_listed_as_applied_or_as_not_applicable(self):
        rules = [_finds(1), _answers(2, base.Outcome()), _finds(3)]
        (result,) = _run(rules, [_source()])
        self.assertEqual(result.applied, ("MKD-FAKE-001", "MKD-FAKE-003"))
        self.assertEqual(result.not_applicable, ("MKD-FAKE-002",))
        self.assertTrue(result.conforms)

    def test_a_file_with_a_finding_does_not_conform(self):
        (result,) = _run([_finds(1, (1, 1, FAULT))], [_source()])
        self.assertFalse(result.conforms)

    def test_no_files_give_no_results(self):
        self.assertEqual(_run([_finds(1)], []), ())

    def test_no_rules_give_a_file_that_conforms(self):
        (result,) = _run([], [_source()])
        self.assertEqual((result.applied, result.reports), ((), ()))


class AFileThatIsNotUtf8(unittest.TestCase):
    def test_only_a_rule_that_judges_such_a_file_is_applied(self):
        plain = _finds(1, (1, 1, FAULT))
        unparsed = _finds(2, (1, 1, FAULT))
        unparsed.judges_unparsed = True
        (result,) = _run([plain, unparsed], [_source(data=b"\xff\n")])
        self.assertEqual(result.applied, ("MKD-FAKE-002",))
        self.assertEqual(result.not_applicable, ("MKD-FAKE-001",))


class TheOrder(unittest.TestCase):
    def _rules(self) -> list[_Fake]:
        return [
            _finds(1, (1, 1, "stage 3")),
            _finds(2, (9, 9, "stage 1, late")),
            _finds(3, (2, 5, "b"), (2, 5, "a"), (2, 1, "first column")),
            _finds(4, (2, 5, "same place, later rule")),
            _finds(5, (5, 1, "stage 2")),
        ]

    def test_findings_are_ordered_by_stage_line_column_rule_and_detail(self):
        (result,) = _run(self._rules(), [_source()])
        self.assertEqual(
            [report.detail for report in result.reports],
            ["stage 1, late", "stage 2", "stage 3", "first column", "a", "b",
             "same place, later rule"],
        )

    def test_the_order_of_the_rules_does_not_change_the_result(self):
        expected = _run(self._rules(), [_source()])
        shuffled = self._rules()
        random.Random(6).shuffle(shuffled)
        self.assertEqual(_run(shuffled, [_source()]), expected)

    def test_the_rules_run_in_the_order_of_their_identifiers(self):
        seen: list[int] = []

        def rule(number: int) -> _Fake:
            def hook(_: Source) -> base.Outcome:
                seen.append(number)
                return base.Outcome()

            return _Fake(number, hook)

        _run([rule(3), rule(1), rule(2)], [_source()])
        self.assertEqual(seen, [1, 2, 3])

    def test_the_files_are_in_byte_order_of_their_paths(self):
        paths = ["z.md", "\xe9.md", NAME, "B.md"]
        results = _run([_finds(1)], [_source(path) for path in paths])
        self.assertEqual(
            [result.path for result in results],
            ["B.md", NAME, "z.md", "\xe9.md"],
        )


class TheRulesGiven(unittest.TestCase):
    def test_a_rule_listed_twice_is_refused(self):
        with self.assertRaisesRegex(DidNotRunError, "registered twice"):
            _run([_finds(1), _finds(1)], [])

    def test_a_rule_that_is_not_in_the_catalogue_is_refused(self):
        with self.assertRaisesRegex(DidNotRunError, "not in the catalogue"):
            _run([_finds(99)], [])


class ARuleThatRaises(unittest.TestCase):
    def _reason(self, error: BaseException) -> str:
        with self.assertRaises(DidNotRunError) as caught:
            _run([_raises(1, error)], [_source()])
        return caught.exception.reason

    def test_the_reason_names_the_rule_the_file_and_the_kind_only(self):
        self.assertEqual(
            self._reason(ValueError(MARKER)),
            "rule MKD-FAKE-001 failed on a.md (ValueError)",
        )

    def test_a_recursion_error_is_the_same(self):
        self.assertEqual(
            self._reason(RecursionError(MARKER)),
            "rule MKD-FAKE-001 failed on a.md (RecursionError)",
        )

    def test_the_words_of_its_own_did_not_run_error_are_not_kept(self):
        self.assertEqual(
            self._reason(DidNotRunError(MARKER)),
            "rule MKD-FAKE-001 failed on a.md (DidNotRunError)",
        )

    def test_the_words_of_its_own_time_limit_error_are_not_kept(self):
        self.assertEqual(
            self._reason(deadline.TimeLimitError(MARKER)),
            "rule MKD-FAKE-001 failed on a.md (TimeLimitError)",
        )

    def test_a_rule_that_asks_to_exit_is_not_a_pass(self):
        self.assertEqual(
            self._reason(SystemExit(0)),
            "rule MKD-FAKE-001 failed on a.md (SystemExit)",
        )

    def test_an_interrupt_from_the_keyboard_is_not_caught(self):
        with self.assertRaises(KeyboardInterrupt):
            _run([_raises(1, KeyboardInterrupt())], [_source()])


class ARuleThatAnswersWrongly(unittest.TestCase):
    def _reason(self, answer: object) -> str:
        with self.assertRaises(DidNotRunError) as caught:
            _run([_answers(1, answer)], [_source()])
        return caught.exception.reason

    def test_no_answer(self):
        self.assertEqual(
            self._reason(None),
            "rule MKD-FAKE-001 did not return an outcome for a.md",
        )

    def test_text(self):
        self.assertEqual(
            self._reason(MARKER),
            "rule MKD-FAKE-001 did not return an outcome for a.md",
        )

    def test_findings_that_are_not_a_tuple(self):
        self.assertEqual(
            self._reason(base.Outcome(True, 3)),
            "rule MKD-FAKE-001 did not return an outcome for a.md",
        )

    def test_a_finding_that_is_not_a_finding(self):
        self.assertEqual(
            self._reason(base.Outcome(True, (MARKER,))),
            "rule MKD-FAKE-001 did not return an outcome for a.md",
        )

    def test_findings_from_a_rule_that_says_it_is_not_applicable(self):
        answer = base.Outcome(False, (base.Finding(1, 1, FAULT),))
        self.assertEqual(
            self._reason(answer),
            "rule MKD-FAKE-001 reported findings on a.md "
            "but is not applicable",
        )


class TheTimeLimit(unittest.TestCase):
    @override
    def setUp(self):
        self.clock = _Clock()

    def _taking(self, number: int, nanoseconds: int) -> _Fake:
        def hook(_: Source) -> base.Outcome:
            self.clock.now += nanoseconds
            return base.Outcome(True)

        return _Fake(number, hook)

    def test_exactly_the_limit_is_in_time(self):
        rule = self._taking(1, deadline.LIMIT_NANOSECONDS)
        (result,) = _run([rule], [_source()], self.clock)
        self.assertTrue(result.conforms)

    def test_more_than_the_limit_stops_the_run(self):
        rule = self._taking(1, deadline.LIMIT_NANOSECONDS + 1)
        with self.assertRaisesRegex(DidNotRunError, "5 seconds was reached"):
            _run([rule], [_source()], self.clock)

    def test_the_rules_of_a_file_share_one_limit(self):
        half = deadline.LIMIT_NANOSECONDS // 2 + 1
        rules = [self._taking(1, half), self._taking(2, half)]
        with self.assertRaisesRegex(DidNotRunError, "5 seconds was reached"):
            _run(rules, [_source()], self.clock)

    def test_each_file_has_a_limit_of_its_own(self):
        rule = self._taking(1, deadline.LIMIT_NANOSECONDS)
        results = _run([rule], [_source(), _source("b.md")], self.clock)
        self.assertEqual(len(results), 2)


class TheCommandLine(unittest.TestCase):
    """The exit code and both streams of a whole run.

    Attributes:
        root: A folder that holds one file, whose text has a marker.
    """

    @override
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        (Path(self.root) / NAME).write_bytes(TEXT)

    def _check(
        self, rules: Sequence[base.Rule], form: str
    ) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        code = cli.main(
            ["check", "--root", self.root, "--format", form, NAME],
            data=DATA, rules=rules, clock=_Clock(), out=out, err=err,
        )
        return code, out.getvalue(), err.getvalue()

    def test_a_rule_that_raises_is_exit_3_with_no_report(self):
        rules = [_finds(1, (1, 1, FAULT)), _raises(2, KeyError(MARKER))]
        for form in ("text", "json"):
            with self.subTest(form=form):
                self.assertEqual(
                    self._check(rules, form),
                    (3, "", "markdowncheck: did not run: rule MKD-FAKE-002 "
                     "failed on a.md (KeyError)\n"),
                )

    def test_a_wrong_answer_is_exit_3_with_no_report(self):
        self.assertEqual(
            self._check([_answers(1, MARKER)], "text"),
            (3, "", "markdowncheck: did not run: rule MKD-FAKE-001 did not "
             "return an outcome for a.md\n"),
        )

    def test_findings_from_a_rule_that_does_not_apply_are_exit_3(self):
        answer = base.Outcome(False, (base.Finding(1, 1, FAULT),))
        code, out, err = self._check([_answers(1, answer)], "json")
        self.assertEqual((code, out), (3, ""))
        self.assertIn("MKD-FAKE-001", err)

    def test_a_finding_is_exit_1_and_the_file_is_not_printed_back(self):
        rules = [_finds(1, (3, 5, "a marked word"))]
        for form in ("text", "json"):
            with self.subTest(form=form):
                code, out, err = self._check(rules, form)
                self.assertEqual((code, err), (1, ""))
                self.assertIn("a marked word", out)
                self.assertNotIn(MARKER, out)

    def test_no_finding_is_exit_0_and_the_standard_is_named(self):
        code, out, err = self._check([_finds(1)], "text")
        self.assertEqual((code, err), (0, ""))
        self.assertIn(
            "a.md: conforms to the Markdown standard, version 1\n", out
        )
