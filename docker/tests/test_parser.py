# python-kind: test
"""The parser's constructs (P1-1 to P1-6; test strategy section 5).

Text in, a tree or a ParseError out.
"""
import unittest

from dockerfilecheck.parser.errors import ParseError
from dockerfilecheck.parser.jsonform import exec_form
from dockerfilecheck.parser.parser import parse


def one(text):
    """The only instruction of a one-instruction file after FROM."""
    return parse("FROM a\n" + text).stages[0].instructions[0]


class TheLines(unittest.TestCase):
    def test_a_continuation_joins_the_lines(self):
        i = one("RUN a \\\n  b \\\n  c\n")
        self.assertEqual(i.args, "a   b   c")
        self.assertEqual((i.line, i.end_line), (2, 4))

    def test_comment_lines_and_blank_lines_inside_a_continuation_are_dropped(
        self
    ):
        i = one("RUN a \\\n# note\n\n  b\n")
        self.assertEqual(i.args, "a   b")
        self.assertEqual(i.end_line, 5)

    def test_a_comment_outside_an_instruction_is_kept_as_a_comment(self):
        d = parse("# first\nFROM a\n  # second\n")
        self.assertEqual(
            [(c.text, c.line) for c in d.comments],
            [("# first", 1), ("# second", 3)],
        )

    def test_the_backtick_is_the_escape_character_when_the_directive_says_so(
        self
    ):
        d = parse("# escape=`\nFROM a\nRUN a `\n b\n")
        self.assertEqual(d.stages[0].instructions[0].args, "a  b")

    def test_a_backslash_is_not_an_escape_when_the_directive_says_backtick(
        self
    ):
        d = parse("# escape=`\nFROM a\nRUN a \\\nRUN b\n")
        self.assertEqual(
            [i.name for i in d.instructions], ["FROM", "RUN", "RUN"]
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
        i = one("RUN apt-get \\\n    install x\n")
        self.assertEqual((i.args_line, i.args_column), (2, 5))
        commands = i.shell.commands
        self.assertEqual((commands[0].line, commands[0].column), (2, 5))

    def test_indentation_before_a_keyword_is_kept_in_the_column(self):
        i = parse("FROM a\n   RUN x\n").stages[0].instructions[0]
        self.assertEqual((i.line, i.column), (2, 4))

    def test_trailing_whitespace_after_the_escape_still_continues(self):
        self.assertEqual(one("RUN a \\  \n b\n").args, "a  b")

    def test_crlf_and_a_byte_order_mark_are_read(self):
        d = parse("﻿FROM a\r\nRUN b\r\n")
        self.assertEqual(d.stages[0].instructions[0].args, "b")
        self.assertTrue(d.ended_with_newline)

    def test_a_missing_final_newline_is_recorded(self):
        self.assertFalse(parse("FROM a").ended_with_newline)
        self.assertTrue(parse("").ended_with_newline)
        self.assertEqual(parse("").instructions, ())


class TheDirectives(unittest.TestCase):
    def test_directives_are_read_from_the_top(self):
        d = parse(
            "# syntax=docker/dockerfile:1\n# escape=`\n# check=skip=all\n"
            "FROM a\n"
        )
        self.assertEqual(
            [(x.name, x.value, x.line) for x in d.directives],
            [
                ("syntax", "docker/dockerfile:1", 1),
                ("escape", "`", 2),
                ("check", "skip=all", 3),
            ],
        )

    def test_a_directive_after_a_comment_is_a_plain_comment(self):
        d = parse("# hello\n# syntax=docker/dockerfile:1\nFROM a\n")
        self.assertEqual(d.directives, ())
        self.assertEqual(len(d.comments), 2)

    def test_a_directive_after_a_blank_line_is_a_plain_comment(self):
        self.assertEqual(parse("\n# syntax=x\nFROM a\n").directives, ())

    def test_an_unknown_name_is_a_comment_and_a_repeated_name_stops_the_directives(self):
        self.assertEqual(parse("# foo=bar\nFROM a\n").directives, ())
        d = parse("# syntax=a\n# syntax=b\nFROM a\n")
        self.assertEqual(len(d.directives), 1)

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
            i = one(word + " x\n")
            self.assertEqual((i.keyword, i.name), (word, "RUN"))

    def test_an_instruction_without_an_argument_is_an_error(self):
        for text in ("RUN\n", "USER\n", "ONBUILD\n"):
            with self.subTest(text=text), self.assertRaises(ParseError):
                one(text)

    def test_flags_are_read_in_any_order(self):
        i = one("COPY --from=x --chown=a:b --link src dst\n")
        self.assertEqual(
            [(f.name, f.value) for f in i.flags],
            [("from", "x"), ("chown", "a:b"), ("link", None)],
        )
        self.assertEqual(i.args, "src dst")
        self.assertEqual((i.flags[1].line, i.flags[1].column), (2, 15))

    def test_a_run_may_have_several_mounts(self):
        i = one(
            "RUN --mount=type=cache,target=/c --mount=type=secret,id=k make\n"
        )
        self.assertEqual(
            [f.value for f in i.flags],
            ["type=cache,target=/c", "type=secret,id=k"],
        )
        self.assertEqual(i.args, "make")

    def test_a_double_dash_alone_is_not_a_flag(self):
        self.assertEqual(one("RUN -- x\n").flags, ())
        self.assertEqual(one("RUN --\n").args, "--")

    def test_flags_are_read_only_for_the_instructions_that_have_them(self):
        i = one("ENV --x=1\n")
        self.assertEqual(i.flags, ())
        self.assertEqual(i.args, "--x=1")

    def test_exec_form_and_shell_form_are_told_apart(self):
        i = one('RUN ["a", "b"]\n')
        self.assertEqual((i.form, i.json, i.shell), ("exec", ("a", "b"), None))
        j = one("RUN a b\n")
        self.assertEqual((j.form, j.json), ("shell", None))
        for text in (
            'RUN ["a", 1]\n', 'RUN ["a"\n', "RUN [a]\n", 'RUN {"a": 1}\n'
        ):
            with self.subTest(text=text):
                self.assertEqual(one(text).form, "shell")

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
        i = one(
            "HEALTHCHECK --interval=30s --retries=3 CMD curl -f http://x/\n"
        )
        self.assertEqual(
            (i.subcommand, i.form, i.args),
            ("CMD", "shell", "curl -f http://x/"),
        )
        self.assertEqual([f.name for f in i.flags], ["interval", "retries"])
        self.assertEqual(i.shell.commands[0].words[0], "curl")
        j = one('healthcheck cmd ["a"]\n')
        self.assertEqual(
            (j.subcommand, j.form, j.json), ("CMD", "exec", ("a",))
        )

    def test_healthcheck_none(self):
        i = one("HEALTHCHECK NONE\n")
        self.assertEqual((i.subcommand, i.args, i.form), ("NONE", "", ""))

    def test_bad_healthchecks_are_errors(self):
        for text in (
            "HEALTHCHECK curl x\n", "HEALTHCHECK NONE x\n", "HEALTHCHECK CMD\n"
        ):
            with self.subTest(text=text), self.assertRaises(ParseError):
                one(text)

    def test_onbuild_holds_its_trigger_one_level(self):
        i = one("ONBUILD COPY --chown=a b c\n")
        self.assertEqual(i.onbuild.name, "COPY")
        self.assertEqual(i.onbuild.flags[0].name, "chown")
        self.assertEqual((i.onbuild.line, i.onbuild.column), (2, 9))

    def test_an_onbuild_trigger_may_continue_over_lines(self):
        i = one("ONBUILD RUN a \\\n    b\n")
        self.assertEqual((i.onbuild.args, i.onbuild.end_line), ("a     b", 3))
        self.assertEqual(i.onbuild.shell.commands[0].words, ("a", "b"))
        self.assertEqual(
            (
                i.onbuild.shell.commands[0].line,
                i.onbuild.shell.commands[0].column,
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
        d = parse(
            "ARG V=1\nFROM --platform=x a:1 AS Build\nRUN x\n"
            "FROM build as final\nUSER u\n"
        )
        self.assertEqual([i.name for i in d.preamble], ["ARG"])
        self.assertEqual(
            [(s.index, s.name, s.base, s.is_final) for s in d.stages],
            [(0, "build", "a:1", False), (1, "final", "build", True)],
        )
        self.assertEqual([i.name for i in d.stages[0].instructions], ["RUN"])
        self.assertEqual(
            d.stages[0].from_instruction.flags[0].name, "platform"
        )

    def test_an_unnamed_stage(self):
        self.assertIsNone(parse("FROM a\n").stages[0].name)

    def test_a_file_without_from_has_no_stage(self):
        d = parse("ARG A\n")
        self.assertEqual((d.stages, len(d.preamble)), ((), 1))

    def test_a_bad_from_is_an_error(self):
        for text in ("FROM a b\n", "FROM a AS\n", "FROM a AS b c\n"):
            with self.subTest(text=text), self.assertRaises(ParseError):
                parse(text)


class TheHeredocs(unittest.TestCase):
    def test_a_run_here_document(self):
        d = parse("FROM a\nRUN <<EOF\necho hi\nEOF\nUSER u\n")
        run = d.stages[0].instructions[0]
        h = run.heredocs[0]
        self.assertEqual(
            (
                h.delimiter,
                h.body,
                h.quoted,
                h.strip_tabs,
                h.line,
                h.column,
                h.body_line,
            ),
            ("EOF", "echo hi", False, False, 2, 5, 3),
        )
        self.assertEqual(run.end_line, 4)
        self.assertEqual(d.stages[0].instructions[1].name, "USER")
        self.assertEqual([c.name for c in run.shell.constructs], ["heredoc"])

    def test_a_copy_body_is_data_not_shell(self):
        d = parse(
            "FROM a\nCOPY <<'EOF' /etc/x\nFROM inside\nRUN no\nEOF\nUSER u\n"
        )
        copy = d.stages[0].instructions[0]
        self.assertEqual(copy.heredocs[0].body, "FROM inside\nRUN no")
        self.assertTrue(copy.heredocs[0].quoted)
        self.assertEqual(len(d.stages), 1)
        self.assertEqual(copy.shell.commands, ())

    def test_the_forms_of_the_opener(self):
        for opener, strip, quoted in (
            ("<<-EOF", True, False),
            ('<<"EOF"', False, True),
            ("<< EOF", False, False),
        ):
            with self.subTest(opener=opener):
                end = "\tEOF\n" if strip else "EOF\n"
                h = parse(f"FROM a\nRUN cat {opener} > /x\n\tx\n{end}").stages[
                    0
                ].instructions[0].heredocs[0]
                self.assertEqual((h.strip_tabs, h.quoted), (strip, quoted))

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
            [(h.delimiter, h.body) for h in run.heredocs],
            [("A", "1"), ("B", "2")],
        )

    def test_an_unclosed_here_document_is_an_error(self):
        with self.assertRaises(ParseError) as caught:
            parse("FROM a\nRUN <<EOF\nx\n")
        self.assertEqual(
            (caught.exception.line, caught.exception.column), (2, 5)
        )

    def test_a_delimiter_inside_the_body_text_does_not_end_it(self):
        h = parse("FROM a\nRUN <<EOF\nEOF is a word\nEOF\n").stages[
            0
        ].instructions[0].heredocs[0]
        self.assertEqual(h.body, "EOF is a word")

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
        i = one("RUN x=$(cat <<EOF)\n")
        self.assertEqual(i.heredocs, ())
        self.assertIn("heredoc", [c.name for c in i.shell.constructs])


if __name__ == "__main__":
    unittest.main()
