# python-kind: test
"""The parser's constructs (P1-1 to P1-6; test strategy section 5).

Text in, a tree or a ParseError out.
"""
import unittest

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.jsonform import exec_form
from dockerfilecheck.parser.parser import parse


def one(text):
    """Parse one instruction that follows a FROM.

    Args:
        text: The instruction.

    Returns:
        The instruction.
    """
    return parse("FROM a\n" + text).stages[0].instructions[0]


class TheLines(unittest.TestCase):
    def test_a_continuation_joins_the_lines(self):
        instruction = one("RUN a \\\n  b \\\n  c\n")
        self.assertEqual(instruction.args, "a   b   c")
        self.assertEqual((instruction.line, instruction.end_line), (2, 4))

    def test_comment_lines_and_blank_lines_inside_a_continuation_are_dropped(
        self
    ):
        instruction = one("RUN a \\\n# note\n\n  b\n")
        self.assertEqual(instruction.args, "a   b")
        self.assertEqual(instruction.end_line, 5)

    def test_a_comment_outside_an_instruction_is_kept_as_a_comment(self):
        dockerfile = parse("# first\nFROM a\n  # second\n")
        self.assertEqual(
            [(found.text, found.line) for found in dockerfile.comments],
            [("# first", 1), ("# second", 3)],
        )

    def test_the_backtick_is_the_escape_character_when_the_directive_says_so(
        self
    ):
        dockerfile = parse("# escape=`\nFROM a\nRUN a `\n b\n")
        self.assertEqual(dockerfile.stages[0].instructions[0].args, "a  b")

    def test_a_backslash_is_not_an_escape_when_the_directive_says_backtick(
        self
    ):
        dockerfile = parse("# escape=`\nFROM a\nRUN a \\\nRUN b\n")
        self.assertEqual(
            [i.name for i in dockerfile.instructions], ["FROM", "RUN", "RUN"]
        )

    def test_a_continuation_at_the_end_of_the_file_is_an_error(self):
        with self.assertRaises(ParseError) as caught:
            parse("FROM a\nRUN a \\\n")
        self.assertEqual(caught.exception.line, 2)

    def test_a_continuation_followed_only_by_comments_is_an_error(self):
        with self.assertRaises(ParseError):
            parse("FROM a\nRUN a \\\n# note\n")

    def test_positions_of_a_continued_instruction_map_to_the_physical_lines(
        self
    ):
        instruction = one("RUN apt-get \\\n    install x\n")
        self.assertEqual(
            (instruction.args_line, instruction.args_column), (2, 5)
        )
        commands = instruction.shell.commands
        self.assertEqual((commands[0].line, commands[0].column), (2, 5))

    def test_indentation_before_a_keyword_is_kept_in_the_column(self):
        instruction = parse("FROM a\n   RUN x\n").stages[0].instructions[0]
        self.assertEqual((instruction.line, instruction.column), (2, 4))

    def test_trailing_whitespace_after_the_escape_still_continues(self):
        self.assertEqual(one("RUN a \\  \n b\n").args, "a  b")

    def test_crlf_and_a_byte_order_mark_are_read(self):
        dockerfile = parse("﻿FROM a\r\nRUN b\r\n")
        self.assertEqual(dockerfile.stages[0].instructions[0].args, "b")
        self.assertTrue(dockerfile.ended_with_newline)

    def test_a_missing_final_newline_is_recorded(self):
        self.assertFalse(parse("FROM a").ended_with_newline)
        self.assertTrue(parse("").ended_with_newline)
        self.assertEqual(parse("").instructions, ())


class TheDirectives(unittest.TestCase):
    def test_directives_are_read_from_the_top(self):
        dockerfile = parse(
            "# syntax=docker/dockerfile:1\n# escape=`\n# check=skip=all\n"
            "FROM a\n"
        )
        self.assertEqual(
            [
                (directive.name, directive.value, directive.line)
                for directive in dockerfile.directives
            ],
            [
                ("syntax", "docker/dockerfile:1", 1),
                ("escape", "`", 2),
                ("check", "skip=all", 3),
            ],
        )

    def test_a_directive_after_a_comment_is_a_plain_comment(self):
        dockerfile = parse("# hello\n# syntax=docker/dockerfile:1\nFROM a\n")
        self.assertEqual(dockerfile.directives, ())
        self.assertEqual(len(dockerfile.comments), 2)

    def test_a_directive_after_a_blank_line_is_a_plain_comment(self):
        self.assertEqual(parse("\n# syntax=x\nFROM a\n").directives, ())

    def test_unknown_name_is_a_comment_and_repeated_name_ends_directives(self):
        self.assertEqual(parse("# foo=bar\nFROM a\n").directives, ())
        dockerfile = parse("# syntax=a\n# syntax=b\nFROM a\n")
        self.assertEqual(len(dockerfile.directives), 1)

    def test_a_comment_without_an_equals_sign_is_not_a_directive(self):
        self.assertEqual(parse("# just text\nFROM a\n").directives, ())

    def test_a_bad_escape_value_is_an_error(self):
        with self.assertRaises(ParseError) as caught:
            parse("# escape=x\nFROM a\n")
        self.assertEqual(
            (caught.exception.line, caught.exception.column), (1, 1)
        )

    def test_names_are_case_insensitive(self):
        self.assertEqual(
            parse("# Syntax=x\nFROM a\n").directives[0].name, "syntax"
        )


class TheInstructions(unittest.TestCase):
    def test_all_eighteen_instructions_are_known(self):
        text = (
            "FROM a\nADD x y\nARG A\nCMD x\nCOPY x y\nENTRYPOINT x\nENV A=1\n"
            "EXPOSE 80\nHEALTHCHECK NONE\nLABEL a=b\n"
            "MAINTAINER me\nONBUILD RUN x\nRUN x\nSHELL [\"/bin/sh\"]\n"
            "STOPSIGNAL TERM\nUSER u\nVOLUME /v\nWORKDIR /w\n"
        )
        self.assertEqual(len(parse(text).instructions), 18)

    def test_an_unknown_instruction_is_an_error_at_the_keyword(self):
        with self.assertRaises(ParseError) as caught:
            parse("FROM a\n  RUM x\n")
        self.assertEqual(
            (caught.exception.line, caught.exception.column), (2, 3)
        )

    def test_the_keyword_is_case_insensitive_and_its_case_is_kept(self):
        for word in ("run", "Run", "RUN"):
            instruction = one(word + " x\n")
            self.assertEqual(
                (instruction.keyword, instruction.name), (word, "RUN")
            )

    def test_an_instruction_without_an_argument_is_an_error(self):
        for text in ("RUN\n", "USER\n", "ONBUILD\n"):
            with self.subTest(text=text), self.assertRaises(ParseError):
                one(text)

    def test_flags_are_read_in_any_order(self):
        instruction = one("COPY --from=x --chown=a:b --link src dst\n")
        self.assertEqual(
            [(flag.name, flag.value) for flag in instruction.flags],
            [("from", "x"), ("chown", "a:b"), ("link", None)],
        )
        self.assertEqual(instruction.args, "src dst")
        self.assertEqual(
            (instruction.flags[1].line, instruction.flags[1].column), (2, 15)
        )

    def test_a_run_may_have_several_mounts(self):
        instruction = one(
            "RUN --mount=type=cache,target=/c --mount=type=secret,id=k make\n"
        )
        self.assertEqual(
            [flag.value for flag in instruction.flags],
            ["type=cache,target=/c", "type=secret,id=k"],
        )
        self.assertEqual(instruction.args, "make")

    def test_a_double_dash_alone_is_not_a_flag(self):
        self.assertEqual(one("RUN -- x\n").flags, ())
        self.assertEqual(one("RUN --\n").args, "--")

    def test_flags_are_read_only_for_the_instructions_that_have_them(self):
        instruction = one("ENV --x=1\n")
        self.assertEqual(instruction.flags, ())
        self.assertEqual(instruction.args, "--x=1")

    def test_exec_form_and_shell_form_are_told_apart(self):
        instruction = one('RUN ["a", "b"]\n')
        self.assertEqual(
            (instruction.form, instruction.json, instruction.shell),
            ("exec", ("a", "b"), None),
        )
        second = one("RUN a b\n")
        self.assertEqual((second.form, second.json), ("shell", None))
        for text in (
            'RUN ["a", 1]\n', 'RUN ["a"\n', "RUN [a]\n", 'RUN {"a": 1}\n'
        ):
            with self.subTest(text=text):
                self.assertEqual(one(text).form, "shell")


class TheMoreInstructions(unittest.TestCase):
    def test_other_instructions_have_no_form(self):
        self.assertEqual(one("ENV A=1\n").form, "")
        self.assertEqual(one("USER u\n").form, "")

    def test_shell_needs_a_json_array(self):
        self.assertEqual(
            one('SHELL ["/bin/bash", "-c"]\n').json, ("/bin/bash", "-c")
        )
        with self.assertRaises(ParseError):
            one("SHELL /bin/bash\n")

    def test_healthcheck_with_a_command(self):
        instruction = one(
            "HEALTHCHECK --interval=30s --retries=3 CMD curl -f http://x/\n"
        )
        self.assertEqual(
            (instruction.subcommand, instruction.form, instruction.args),
            ("CMD", "shell", "curl -f http://x/"),
        )
        self.assertEqual(
            [flag.name for flag in instruction.flags], ["interval", "retries"]
        )
        self.assertEqual(instruction.shell.commands[0].words[0], "curl")
        second = one('healthcheck cmd ["a"]\n')
        self.assertEqual(
            (second.subcommand, second.form, second.json),
            ("CMD", "exec", ("a",)),
        )

    def test_healthcheck_none(self):
        instruction = one("HEALTHCHECK NONE\n")
        self.assertEqual(
            (instruction.subcommand, instruction.args, instruction.form),
            ("NONE", "", ""),
        )

    def test_bad_healthchecks_are_errors(self):
        for text in (
            "HEALTHCHECK curl x\n", "HEALTHCHECK NONE x\n", "HEALTHCHECK CMD\n"
        ):
            with self.subTest(text=text), self.assertRaises(ParseError):
                one(text)

    def test_onbuild_holds_its_trigger_one_level(self):
        instruction = one("ONBUILD COPY --chown=a b c\n")
        self.assertEqual(instruction.onbuild.name, "COPY")
        self.assertEqual(instruction.onbuild.flags[0].name, "chown")
        self.assertEqual(
            (instruction.onbuild.line, instruction.onbuild.column), (2, 9)
        )

    def test_an_onbuild_trigger_may_continue_over_lines(self):
        instruction = one("ONBUILD RUN a \\\n    b\n")
        self.assertEqual(
            (instruction.onbuild.args, instruction.onbuild.end_line),
            ("a     b", 3),
        )
        self.assertEqual(
            instruction.onbuild.shell.commands[0].words, ("a", "b")
        )
        self.assertEqual(
            (
                instruction.onbuild.shell.commands[0].line,
                instruction.onbuild.shell.commands[0].column,
            ),
            (2, 13),
        )

    def test_onbuild_cannot_trigger_onbuild_or_from(self):
        for text in ("ONBUILD ONBUILD RUN x\n", "ONBUILD FROM a\n"):
            with self.subTest(text=text), self.assertRaises(ParseError):
                one(text)

    def test_exec_form_helper(self):
        self.assertEqual(exec_form(' ["a"] '), ("a",))
        self.assertIsNone(exec_form("a"))
        self.assertIsNone(exec_form("[" * 100000))


class TheStages(unittest.TestCase):
    def test_stages_are_assembled(self):
        dockerfile = parse(
            "ARG V=1\nFROM --platform=x a:1 AS Build\nRUN x\n"
            "FROM build as final\nUSER u\n"
        )
        self.assertEqual([i.name for i in dockerfile.preamble], ["ARG"])
        self.assertEqual(
            [
                (stage.index, stage.name, stage.base, stage.is_final)
                for stage in dockerfile.stages
            ],
            [(0, "build", "a:1", False), (1, "final", "build", True)],
        )
        self.assertEqual(
            [i.name for i in dockerfile.stages[0].instructions], ["RUN"]
        )
        self.assertEqual(
            dockerfile.stages[0].from_instruction.flags[0].name, "platform"
        )

    def test_an_unnamed_stage(self):
        self.assertIsNone(parse("FROM a\n").stages[0].name)

    def test_a_file_without_from_has_no_stage(self):
        dockerfile = parse("ARG A\n")
        self.assertEqual(
            (dockerfile.stages, len(dockerfile.preamble)), ((), 1)
        )

    def test_a_bad_from_is_an_error(self):
        for text in ("FROM a b\n", "FROM a AS\n", "FROM a AS b c\n"):
            with self.subTest(text=text), self.assertRaises(ParseError):
                parse(text)


class TheHeredocs(unittest.TestCase):
    def test_a_run_here_document(self):
        dockerfile = parse("FROM a\nRUN <<EOF\necho hi\nEOF\nUSER u\n")
        run = dockerfile.stages[0].instructions[0]
        heredoc = run.heredocs[0]
        self.assertEqual(
            (
                heredoc.delimiter,
                heredoc.body,
                heredoc.quoted,
                heredoc.strip_tabs,
                heredoc.line,
                heredoc.column,
                heredoc.body_line,
            ),
            ("EOF", "echo hi", False, False, 2, 5, 3),
        )
        self.assertEqual(run.end_line, 4)
        self.assertEqual(dockerfile.stages[0].instructions[1].name, "USER")
        self.assertEqual(
            [found.name for found in run.shell.constructs], ["heredoc"]
        )

    def test_a_copy_body_is_data_not_shell(self):
        dockerfile = parse(
            "FROM a\nCOPY <<'EOF' /etc/x\nFROM inside\nRUN no\nEOF\nUSER u\n"
        )
        copy = dockerfile.stages[0].instructions[0]
        self.assertEqual(copy.heredocs[0].body, "FROM inside\nRUN no")
        self.assertTrue(copy.heredocs[0].quoted)
        self.assertEqual(len(dockerfile.stages), 1)
        self.assertEqual(copy.shell.commands, ())

    def test_the_forms_of_the_opener(self):
        for opener, strip, quoted in (
            ("<<-EOF", True, False),
            ('<<"EOF"', False, True),
            ("<< EOF", False, False),
        ):
            with self.subTest(opener=opener):
                end = "\tEOF\n" if strip else "EOF\n"
                heredoc = parse(
                    f"FROM a\nRUN cat {opener} > /x\n\tx\n{end}"
                ).stages[0].instructions[0].heredocs[0]
                self.assertEqual(
                    (heredoc.strip_tabs, heredoc.quoted), (strip, quoted)
                )

    def test_strip_tabs_accepts_an_indented_delimiter_and_a_plain_one_does_not(
        self
    ):
        stripped = parse("FROM a\nRUN <<-EOF\n\tx\n\tEOF\n").stages[
            0
        ].instructions[0].heredocs[0]
        self.assertEqual(stripped.body, "\tx")
        with self.assertRaises(ParseError):
            parse("FROM a\nRUN <<EOF\nx\n\tEOF\n")

    def test_two_here_documents_in_one_instruction(self):
        run = parse("FROM a\nRUN cat <<A <<B\n1\nA\n2\nB\n").stages[
            0
        ].instructions[0]
        self.assertEqual(
            [(heredoc.delimiter, heredoc.body) for heredoc in run.heredocs],
            [("A", "1"), ("B", "2")],
        )

    def test_an_unclosed_here_document_is_an_error(self):
        with self.assertRaises(ParseError) as caught:
            parse("FROM a\nRUN <<EOF\nx\n")
        self.assertEqual(
            (caught.exception.line, caught.exception.column), (2, 5)
        )

    def test_a_delimiter_inside_the_body_text_does_not_end_it(self):
        heredoc = parse("FROM a\nRUN <<EOF\nEOF is a word\nEOF\n").stages[
            0
        ].instructions[0].heredocs[0]
        self.assertEqual(heredoc.body, "EOF is a word")

    def test_not_here_documents(self):
        for text in (
            'RUN echo "<<EOF"\n',
            "RUN cat <<< word\n",
            "RUN echo $((1<<2))\n",
            "RUN echo '<<EOF'\n",
            'RUN ["a", "<<EOF"]\n',
        ):
            with self.subTest(text=text):
                self.assertEqual(one(text).heredocs, ())

    def test_a_here_document_in_a_substitution_is_a_construct_without_a_body(
        self
    ):
        instruction = one("RUN x=$(cat <<EOF)\n")
        self.assertEqual(instruction.heredocs, ())
        self.assertIn(
            "heredoc", [found.name for found in instruction.shell.constructs]
        )
