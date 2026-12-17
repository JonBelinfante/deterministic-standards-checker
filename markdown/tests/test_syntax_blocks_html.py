# python-kind: test
"""HTML blocks and link reference definitions, as leaf blocks.

The rows are read as in `test_syntax_blocks`.
"""

from tests.test_syntax_blocks import Table


def _alone(text: str) -> tuple[str, str]:
    return text, f"html 1:1 [1:1 {text}]"


def _prose(text: str) -> tuple[str, str]:
    return text, f"p 1:1 [1:1 {text}]"


def _defined(text: str, label: str = "a") -> tuple[str, str]:
    return text, f"def 1:1 {{{label}}}"


class HtmlBlocks(Table):
    """The seven start and end conditions."""

    def test_condition_1_the_literal_tags(self):
        self._assert_table(
            _alone("<pre>"),
            _alone("<script"),
            _alone("<style type='x'"),
            _alone("<TextArea\tx"),
            _prose("<prefix x"),
        )

    def test_condition_1_ends_at_any_of_the_closing_tags(self):
        self._assert_table(
            ("<pre>a</pre>\nb", "html 1:1 [1:1 <pre>a</pre>] | p 2:1 [2:1 b]"),
            (
                "<script>\n\n# x\na </STYLE> b\nc",
                "html 1:1 [1:1 <script>] [2:1 ] [3:1 # x] [4:1 a </STYLE> b]"
                " | p 5:1 [5:1 c]",
            ),
            (
                "<textarea>\n</textarea >",
                "html 1:1 [1:1 <textarea>] [2:1 </textarea >]",
            ),
        )

    def test_condition_2_comments(self):
        self._assert_table(
            ("<!-- a -->\nb", "html 1:1 [1:1 <!-- a -->] | p 2:1 [2:1 b]"),
            ("<!-->\nb", "html 1:1 [1:1 <!-->] | p 2:1 [2:1 b]"),
            (
                "<!-- a\n\nb --> c\nd",
                "html 1:1 [1:1 <!-- a] [2:1 ] [3:1 b --> c] | p 4:1 [4:1 d]",
            ),
            _prose("<!- a"),
        )

    def test_condition_3_processing_instructions(self):
        self._assert_table(
            ("<?php x ?>\nb", "html 1:1 [1:1 <?php x ?>] | p 2:1 [2:1 b]"),
            (
                "<?php\n\n  a;\n?>\nb",
                "html 1:1 [1:1 <?php] [2:1 ] [3:1   a;] [4:1 ?>] "
                "| p 5:1 [5:1 b]",
            ),
        )

    def test_condition_4_declarations(self):
        self._assert_table(
            ("<!DOCTYPE x>\nb", "html 1:1 [1:1 <!DOCTYPE x>] | p 2:1 [2:1 b]"),
            ("<!x\n\ny>", "html 1:1 [1:1 <!x] [2:1 ] [3:1 y>]"),
            _prose("<!1>"),
        )

    def test_condition_5_cdata(self):
        self._assert_table(
            (
                "<![CDATA[\na > b\n\n]]>\nc",
                "html 1:1 [1:1 <![CDATA[] [2:1 a > b] [3:1 ] [4:1 ]]>]"
                " | p 5:1 [5:1 c]",
            ),
            _prose("<![cdata[ x"),
        )

    def test_condition_6_block_tags(self):
        self._assert_table(
            _alone("<div"),
            _alone("</div"),
            _alone("<div/>x"),
            _alone("<DIV class="),
            _alone("<table>*x*"),
            _alone("</blockquote>x"),
            _alone("<h6 x"),
            _alone("<header>x"),
            _alone("<search>x"),
            _prose("<divx y"),
            _prose("<div-x y"),
            _prose("<h7>x"),
            _prose("<source>x"),
        )

    def test_every_tag_name_of_condition_6(self):
        names = (
            "address article aside base basefont blockquote body caption "
            "center col colgroup dd details dialog dir div dl dt fieldset "
            "figcaption figure footer form frame frameset h1 h2 h3 h4 h5 h6 "
            "head header hr html iframe legend li link main menu menuitem "
            "nav noframes ol optgroup option p param search section summary "
            "table tbody td tfoot th thead title tr track ul"
        )
        self._assert_table(
            *(_alone(f"</{name}> and text") for name in names.split(" "))
        )

    def test_conditions_6_and_7_end_before_a_blank_line(self):
        self._assert_table(
            (
                "<div>\n*x*\n \ny",
                "html 1:1 [1:1 <div>] [2:1 *x*] | p 4:1 [4:1 y]",
            ),
            ("<b>\n# x\n\ny", "html 1:1 [1:1 <b>] [2:1 # x] | p 4:1 [4:1 y]"),
            ("<div>\n</div>", "html 1:1 [1:1 <div>] [2:1 </div>]"),
        )

    def test_condition_7_a_complete_tag_alone_on_its_line(self):
        self._assert_table(
            _alone("<span>"),
            _alone("</span >  \t"),
            _alone("<a href=\"x\" id='y' z=w q>"),
            _alone("<img/>"),
            _alone("<x-1 :a_b.c-d = 'e' />"),
            _alone("</pre>"),
        )

    def test_what_is_no_complete_tag_alone_on_its_line(self):
        self._assert_table(
            _prose("<span> x"),
            _prose("<span"),
            _prose("<a b=>"),
            _prose('<a b="c"d>'),
            _prose("<1a>"),
            _prose("</span x>"),
            _prose("<https://example.com>"),
        )

    def test_condition_7_is_not_started_by_an_open_literal_tag(self):
        self._assert_table(
            _prose("<pre/>"),
            _prose("<SCRIPT/>"),
            _prose("<style/>"),
            _prose("<textarea/>"),
        )

    def test_indentation_up_to_three_and_one_beyond(self):
        self._assert_table(
            ("   <div>", "html 1:4 [1:1    <div>]"),
            ("    <div>", "code 1:5 [1:5 <div>]"),
        )

    def test_a_block_that_never_meets_its_end_runs_to_the_end(self):
        self._assert_table(
            ("<!-- a\n\n# b\n", "html 1:1 [1:1 <!-- a] [2:1 ] [3:1 # b]"),
            _alone("<pre>"),
        )


class LinkDefinitions(Table):
    """Labels, destinations and titles."""

    def test_destinations(self):
        self._assert_table(
            _defined("[a]: /url"),
            _defined("[a]:/url"),
            _defined("[a]: <>"),
            _defined("[a]: <b c>"),
            _defined("[a]: <b\\>c>"),
            _defined("[a]: b(c(d)e)"),
            _defined("[a]: b\\(c"),
            _defined("[a]: b\\c"),
            _defined("[a]:\n  /url"),
        )

    def test_what_is_no_destination(self):
        self._assert_table(
            _prose("[a]:"),
            _prose("[a]: <b"),
            _prose("[a]: <b<c>"),
            _prose("[a]: <b>c"),
            _prose("[a]: b(c"),
            _prose("[a]: b)c"),
            _prose("[a]: )"),
            _prose("[a]: b\x01c"),
            _prose("[a]: b\rc"),
        )

    def test_titles(self):
        self._assert_table(
            _defined('[a]: /url "one"'),
            _defined("[a]: /url 'one'  "),
            _defined("[a]: /url (one)"),
            _defined('[a]: /url\n  "one"'),
            _defined('[a]: /url "\none\ntwo\n"'),
            _defined('[a]: /url "one \\" two"'),
            _defined("[a]: /url (one \\) two)"),
        )

    def test_what_is_no_title(self):
        self._assert_table(
            _prose('[a]: <b>"one"'),
            _prose('[a]: /url "one" two'),
            _prose('[a]: /url "one'),
            _prose("[a]: /url (one (two))"),
            _prose("[a]: /url one"),
        )

    def test_a_definition_stands_without_a_title_that_fails_below_it(self):
        self._assert_table(
            ('[a]: /u\n"b" c', 'def 1:1 {a} | p 2:1 [2:1 "b" c]'),
            ("[a]: /u\n'b", "def 1:1 {a} | p 2:1 [2:1 'b]"),
            (
                '[a]: /u\n"b\n\nc"',
                'def 1:1 {a} | p 2:1 [2:1 "b] | p 4:1 [4:1 c"]',
            ),
        )

    def test_labels(self):
        self._assert_table(
            _defined("[One Two]: /u", "One Two"),
            _defined("[ a\t]: /u", " a\t"),
            _defined("[one\n   two]: /u", "one\ntwo"),
            _defined("[a\\]b]: /u", "a\\]b"),
            _defined("[a\\[b]: /u", "a\\[b"),
            _defined("[\xc9t\xe9]: /u", "\xc9t\xe9"),
            _defined("[^1]: /u", "^1"),
        )

    def test_what_is_no_label(self):
        self._assert_table(
            _prose("[]: /u"),
            _prose("[  ]: /u"),
            _prose("[a[b]: /u"),
            _prose("[a] : /u"),
            _prose("[a] /u"),
            _prose("[a\\]: /u"),
            _prose("[a"),
        )

    def test_a_label_at_the_limit_and_one_beyond(self):
        at_limit, beyond = "a" * 999, "a" * 1000
        self._assert_table(
            _defined(f"[{at_limit}]: /u", at_limit), _prose(f"[{beyond}]: /u")
        )

    def test_definitions_one_after_another(self):
        self._assert_table(
            (
                '[a]: /u\n  [b]:\n/v\n"t"\n   [c]: /w\nd\n[e]: /x',
                "def 1:1 {a} | def 2:3 {b} | def 5:4 {c}"
                " | p 6:1 [6:1 d] [7:1 [e]: /x]",
            ),
            ("[a]: /u\n\n[b]: /v\n", "def 1:1 {a} | def 3:1 {b}"),
        )

    def test_indentation_up_to_three_and_one_beyond(self):
        self._assert_table(
            ("   [a]: /u", "def 1:4 {a}"),
            ("    [a]: /u", "code 1:5 [1:5 [a]: /u]"),
        )
