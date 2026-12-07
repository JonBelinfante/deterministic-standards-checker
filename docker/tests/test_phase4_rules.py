# python-kind: test
"""BASE, STAGE, USER and CMD (P4-1 to P4-4).

Positions, details, applicability and the overlaps between rules. The
golden samples prove each clause. These prove where a finding is, what
it says, and that one defect gives one finding.
"""
import unittest

from dockerfilecheck.rules.baseimage import Base001, Base002, Base003, Base004
from dockerfilecheck.rules.command import Cmd001, Cmd002, Cmd003
from dockerfilecheck.rules.stage import Stage001, Stage002
from dockerfilecheck.rules.user import User001, User002
from dockerfilecheck.sources import SourceFile, parsed


def _found(rule, text):
    raw = text.encode()
    tree, error = parsed(raw)
    outcome = rule().check(SourceFile("a.Dockerfile", raw, tree, error))
    return outcome.applicable, [
        (finding.line, finding.column, finding.detail)
        for finding in outcome.findings
    ]


class TheBaseRules(unittest.TestCase):
    def test_a_finding_is_at_the_image_after_the_flags_and_names_the_stage(
        self
    ):
        self.assertEqual(
            _found(
                Base001,
                "FROM a:1\nFROM --platform=linux/amd64 python AS two\n",
            ),
            (
                True,
                [(2, 29, "the base image of stage 2 has no tag or digest")],
            ),
        )

    def test_one_defect_gives_one_finding_across_the_three_rules(self):
        for text, expected in (
            ("FROM python\n", "BASE-001"),
            ("FROM python:latest\n", "BASE-002"),
            ("FROM python:3\n", "BASE-003"),
        ):
            fired = [
                rule.rule_id
                for rule in (Base001, Base002, Base003)
                if _found(rule, text)[1]
            ]
            self.assertEqual(fired, ["DKF-" + expected], text)

    def test_a_digest_with_latest_is_still_latest(self):
        self.assertEqual(
            len(
                _found(
                    Base002, "FROM python:latest@sha256:" + "a" * 64 + "\n"
                )[1]
            ),
            1,
        )

    def test_a_registry_with_a_port_is_not_a_tag(self):
        self.assertEqual(
            _found(Base001, "FROM localhost:5000/app\n")[1][0][2],
            "the base image of stage 1 has no tag or digest",
        )
        self.assertEqual(
            _found(Base001, "FROM localhost:5000/app:1.2.3\n"), (True, [])
        )

    def test_a_reference_with_no_default_is_left_to_base_004(self):
        text = "ARG IMG\nFROM ${IMG}\n"
        self.assertEqual(_found(Base001, text), (False, []))
        self.assertEqual(_found(Base002, text), (False, []))
        self.assertEqual(_found(Base003, text), (False, []))
        self.assertEqual(
            _found(Base004, text),
            (
                True,
                [
                    (
                        2,
                        6,
                        "the base image of stage 1 uses ${IMG}, which has no "
                        "default",
                    )
                ],
            ),
        )

    def test_base_004_names_the_variable_and_never_its_value(self):
        _, findings = _found(
            Base004, "ARG A=secret-looking\nARG V\nFROM ${A}:${V}\n"
        )
        self.assertEqual(
            [finding[2] for finding in findings],
            ["the base image of stage 1 uses ${V}, which has no default"],
        )

    def test_base_004_is_not_applicable_to_a_plain_reference(self):
        self.assertEqual(_found(Base004, "FROM python:3.12.4\n"), (False, []))

    def test_a_scratch_or_earlier_stage_is_not_judged_by_base_001(self):
        self.assertEqual(
            _found(Base001, "FROM a:1 AS x\nFROM x\n"), (True, [])
        )
        self.assertEqual(_found(Base001, "FROM scratch\n"), (False, []))

    def test_a_file_with_no_from_is_not_applicable(self):
        for rule in (Base001, Base002, Base003, Base004):
            self.assertEqual(_found(rule, "ARG A=1\n"), (False, []))


class TheStageRules(unittest.TestCase):
    def test_a_repeated_name_is_reported_at_the_later_from(self):
        self.assertEqual(
            _found(
                Stage001, "FROM a:1 AS Build\nFROM b:1\nFROM c:1 AS build\n"
            ),
            (True, [(3, 1, "stage 3 reuses the name `build` of stage 1")]),
        )

    def test_a_third_use_is_compared_with_the_first(self):
        _, findings = _found(
            Stage001, "FROM a:1 AS x\nFROM a:1 AS x\nFROM a:1 AS x\n"
        )
        self.assertEqual([finding[0] for finding in findings], [2, 3])

    def test_no_named_stage_is_not_applicable(self):
        self.assertEqual(_found(Stage001, "FROM a:1\n"), (False, []))

    def test_an_unknown_source_is_reported_at_the_flag(self):
        self.assertEqual(
            _found(Stage002, "FROM a:1\nCOPY --chown=a:b --from=nope x y\n"),
            (
                True,
                [
                    (
                        2,
                        18,
                        "COPY --from names no earlier stage and is not an "
                        "image reference",
                    )
                ],
            ),
        )

    def test_a_copy_without_from_is_not_applicable(self):
        self.assertEqual(_found(Stage002, "FROM a:1\nCOPY x y\n"), (False, []))

    def test_a_stage_can_not_copy_from_itself(self):
        self.assertEqual(
            len(_found(Stage002, "FROM a:1 AS me\nCOPY --from=me x y\n")[1]), 1
        )


class TheUserRules(unittest.TestCase):
    def test_no_user_is_reported_at_the_final_from(self):
        self.assertEqual(
            _found(User001, "FROM a:1 AS b\nUSER app\nFROM a:1\nRUN x\n"),
            (True, [(3, 1, "the final stage has no USER instruction")]),
        )

    def test_only_the_final_stage_is_judged(self):
        self.assertEqual(
            _found(User001, "FROM a:1 AS b\nRUN x\nFROM a:1\nUSER app\n"),
            (True, []),
        )

    def test_root_is_reported_at_the_last_user_and_not_by_value(self):
        self.assertEqual(
            _found(User002, "FROM a:1\nUSER app\nUSER ROOT:wheel\n"),
            (True, [(3, 1, "the last USER of the final stage is root")]),
        )

    def test_a_variable_or_a_name_that_only_looks_like_root_passes(self):
        self.assertEqual(
            _found(User002, "FROM a:1\nUSER ${APP_USER}\n"), (True, [])
        )
        self.assertEqual(
            _found(User002, "FROM a:1\nUSER rootless\n"), (True, [])
        )
        self.assertEqual(_found(User002, "FROM a:1\nUSER 01\n"), (True, []))

    def test_no_user_is_not_applicable_to_user_002(self):
        self.assertEqual(_found(User002, "FROM a:1\nRUN x\n"), (False, []))

    def test_a_file_with_no_stage_is_not_applicable(self):
        self.assertEqual(_found(User001, "ARG A\n"), (False, []))


class TheCmdRules(unittest.TestCase):
    def test_shell_form_is_reported_at_the_keyword_by_name_only(self):
        self.assertEqual(
            _found(Cmd001, "FROM a:1\nENTRYPOINT run --token=hunter2\n"),
            (True, [(2, 1, "ENTRYPOINT is in shell form")]),
        )

    def test_a_healthcheck_cmd_is_not_a_cmd(self):
        self.assertEqual(
            _found(Cmd001, "FROM a:1\nHEALTHCHECK CMD curl -f x\n"),
            (False, []),
        )

    def test_each_cmd_and_entrypoint_of_every_stage_is_judged(self):
        self.assertEqual(
            len(_found(Cmd001, "FROM a:1 AS b\nCMD x\nFROM a:1\nCMD y\n")[1]),
            2,
        )

    def test_a_shell_wrapper_in_exec_form(self):
        self.assertEqual(
            _found(Cmd002, 'FROM a:1\nCMD ["/bin/sh", "-c", "x"]\n'),
            (True, [(2, 1, "CMD starts with a shell and -c")]),
        )

    def test_a_shell_without_dash_c_or_alone_passes(self):
        self.assertEqual(
            _found(Cmd002, 'FROM a:1\nCMD ["sh", "start.sh"]\n'), (True, [])
        )
        self.assertEqual(_found(Cmd002, 'FROM a:1\nCMD ["sh"]\n'), (True, []))
        self.assertEqual(
            _found(Cmd002, 'FROM a:1\nCMD ["python", "-c", "x"]\n'), (True, [])
        )

    def test_shell_form_is_not_applicable_to_cmd_002(self):
        self.assertEqual(
            _found(Cmd002, "FROM a:1\nCMD sh -c x\n"), (False, [])
        )

    def test_extra_cmds_are_reported_at_each_extra_and_name_the_stage(self):
        text = (
            'FROM a:1\nCMD ["a"]\nCMD ["b"]\n'
            'ENTRYPOINT ["c"]\nCMD ["d"]\n'
        )
        detail = "stage 1 has more than one CMD; only the last counts"
        self.assertEqual(
            _found(Cmd003, text), (True, [(3, 1, detail), (5, 1, detail)])
        )

    def test_a_stage_with_neither_is_not_applicable(self):
        self.assertEqual(_found(Cmd003, "FROM a:1\nRUN x\n"), (False, []))
