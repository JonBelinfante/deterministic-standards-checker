# python-kind: test
"""Whether an import is used, redundant or out of order."""

import unittest

from javacheck import imports
from javacheck.syntax.parse import parse


def _read(*lines):
    """Read the value.

    Args:
        *lines: The lines.

    Returns:
        The result.
    """
    parsed = parse("\n".join(lines).encode("utf-8"))
    assert parsed.state == "parsed", lines
    return imports.read(
        parsed.unit, parsed.tokens, parsed.comments, parsed.decoded
    )


def facts(*lines):
    """Give the facts.

    Args:
        *lines: The lines.

    Returns:
        The result.
    """
    return _read("package a.b;", "", *lines)


class TheForms(unittest.TestCase):
    def test_the_name_and_simple_name_of_each_form(self):
        found = facts(
            "import static java.lang.Math.abs;",
            "import java.util.List;",
            "import java.util.*;",
            "import static java.util.Map.*;",
            "class A {}",
        )
        self.assertEqual(
            [
                (item.name, item.simple, item.is_static, item.on_demand)
                for item in found
            ],
            [
                ("java.lang.Math.abs", "abs", True, False),
                ("java.util.List", "List", False, False),
                ("java.util.*", None, False, True),
                ("java.util.Map.*", None, True, True),
            ],
        )

    def test_no_import_gives_no_fact(self):
        self.assertEqual(facts("class A {}"), ())


class TheUse(unittest.TestCase):
    # source lines after the imports, imports, expected used flags
    TABLE = [
        (["class A { List x; }"], ["import java.util.List;"], [True]),
        (["class A { }"], ["import java.util.List;"], [False]),
        (
            ["class A { int y = abs(1); }"],
            ["import static java.lang.Math.abs;"],
            [True],
        ),
        (
            ["class A { int y = 1; }"],
            ["import static java.lang.Math.abs;"],
            [False],
        ),
        (["class A { }"], ["import java.util.*;"], [None]),
        (["class A { }"], ["import static java.util.Map.*;"], [None]),
        (
            ["class A { java.util.List x; }"],
            ["import java.util.List;"],
            [True],
        ),
        (["class A { Lists x; }"], ["import java.util.List;"], [False]),
        (["class A { String list; }"], ["import java.util.List;"], [False]),
        # a name in a string or a comment is not an identifier
        (
            ['class A { String s = "List"; } // List'],
            ["import java.util.List;"],
            [False],
        ),
        (
            ["/** See {@link List}. */", "class A { }"],
            ["import java.util.List;"],
            [True],
        ),
        (
            ["/** See {@linkplain List#of(Set)}. */", "class A { }"],
            ["import java.util.List;", "import java.util.Set;"],
            [True, True],
        ),
        (
            ["/** @see List */", "class A { }"],
            ["import java.util.List;"],
            [True],
        ),
        (
            ["/** @throws IOException when */", "class A { }"],
            ["import java.io.IOException;"],
            [True],
        ),
        (
            ["/** @exception IOException when */", "class A { }"],
            ["import java.io.IOException;"],
            [True],
        ),
        (
            ["class A {", "  /** @see Foo#bar(Baz) */", "  void m() {}", "}"],
            ["import a.Baz;"],
            [True],
        ),
        # {@code}, plain text and a @param are not references
        (
            [
                "/** Uses {@code List}. List here. @param List x */",
                "class A { }",
            ],
            ["import java.util.List;"],
            [False],
        ),
        # a dangling comment still counts
        (
            ["class A { }", "/** {@link List} */"],
            ["import java.util.List;"],
            [True],
        ),
        # an ordinary comment does not
        (
            ["/* {@link List} */", "class A { }"],
            ["import java.util.List;"],
            [False],
        ),
        (
            ["/// {@link List}", "class A { }"],
            ["import java.util.List;"],
            [False],
        ),
    ]

    def test_each_case(self):
        for body, lines, expected in self.TABLE:
            with self.subTest(body=body, lines=lines):
                found = facts(*lines, *body)
                self.assertEqual([item.used for item in found], expected)

    def test_an_import_line_does_not_use_itself_or_another(self):
        found = facts(
            "import java.util.List;", "import java.awt.List;", "class A { }"
        )
        self.assertEqual([item.used for item in found], [False, False])


class TheRedundancy(unittest.TestCase):
    # imports, expected redundant reasons
    TABLE = [
        (
            ["import java.util.List;", "import java.util.List;"],
            [None, "repeated"],
        ),
        (
            [
                "import java.util.List;",
                "import java.util.List;",
                "import java.util.List;",
            ],
            [None, "repeated", "repeated"],
        ),
        (["import static a.B.c;", "import static a.B.c;"], [None, "repeated"]),
        (["import a.B.c;", "import static a.B.c;"], [None, None]),
        (["import java.util.*;", "import java.util.*;"], [None, "repeated"]),
        (["import java.lang.String;"], ["java.lang"]),
        (["import java.lang.Thread.State;"], [None]),
        (["import java.lang.reflect.Method;"], [None]),
        (["import java.lang.*;"], [None]),
        (["import static java.lang.Math.abs;"], [None]),
        (["import a.b.Helper;"], ["own-package"]),
        (["import a.b.Helper.Inner;"], [None]),
        (["import a.b.c.Helper;"], [None]),
        (["import a.Helper;"], [None]),
        (["import a.b.*;"], [None]),
        (["import static a.b.Helper.m;"], [None]),
        (
            ["import a.b.Helper;", "import a.b.Helper;"],
            ["own-package", "repeated"],
        ),
    ]

    def test_each_case(self):
        for lines, expected in self.TABLE:
            with self.subTest(lines=lines):
                found = facts(*lines, "class A { }")
                self.assertEqual([item.redundant for item in found], expected)

    def test_a_file_with_no_package_has_no_own_package(self):
        found = _read("import Helper;", "class A { }")
        self.assertEqual([item.redundant for item in found], [None])


class TheOrder(unittest.TestCase):
    # imports as written (a "" is a blank line), expected order faults
    TABLE = [
        # in place: other imports first, then static imports
        (
            [
                "import a.B;",
                "import a.C;",
                "",
                "import static a.B.c;",
                "import static a.B.d;",
            ],
            [None, None, None, None],
        ),
        (["import static a.B.c;"], [None]),
        (["import a.B;"], [None]),
        (["import a.B;", "import a.C;"], [None, None]),
        (["import a.B;", "import a.B;"], [None, None]),
        # one block out of order, at the later import
        (["import a.C;", "import a.B;"], [None, "unsorted"]),
        (
            [
                "import a.B;",
                "",
                "import static a.C.x;",
                "import static a.B.x;",
            ],
            [None, None, "unsorted"],
        ),
        # ASCII order: a capital before a small letter, a digit before
        # both
        (["import a.B;", "import a.a;"], [None, None]),
        (["import a.a;", "import a.B;"], [None, "unsorted"]),
        (["import a.B1;", "import a.Ba;"], [None, None]),
        (["import a.b.C;", "import a.B;"], [None, "unsorted"]),
        (["import a.B;", "import a.B.C;"], [None, None]),
        # the full name decides, not the simple name
        (["import a.Z;", "import b.A;"], [None, None]),
        # a blank line inside a block
        (["import a.B;", "", "import a.C;"], [None, "blank-inside-block"]),
        (
            [
                "import a.B;",
                "",
                "import static a.B.c;",
                "",
                "import static a.B.d;",
            ],
            [None, None, "blank-inside-block"],
        ),
        # blocks: one blank line between
        (
            ["import a.B;", "import static a.B.c;"],
            [None, "no-blank-between-blocks"],
        ),
        (
            ["import a.B;", "", "", "import static a.B.c;"],
            [None, "several-blanks-between-blocks"],
        ),
        # an ordinary import after a static one
        (
            ["import static a.B.c;", "", "import a.B;"],
            [None, "other-after-static"],
        ),
        (
            ["import static a.B.c;", "import a.B;"],
            [None, "other-after-static"],
        ),
        (
            [
                "import static a.B.c;",
                "",
                "import a.B;",
                "import static a.C.d;",
            ],
            [None, "other-after-static", "no-blank-between-blocks"],
        ),
        # a comment is not a blank line
        (["import a.B;", "// note", "import a.C;"], [None, None]),
        (
            ["import a.B;", "// note", "import static a.B.c;"],
            [None, "no-blank-between-blocks"],
        ),
        (
            ["import a.B;", "", "// note", "import a.C;"],
            [None, "blank-inside-block"],
        ),
        # a line of blanks is blank
        (["import a.B;", "  \t", "import a.C;"], [None, "blank-inside-block"]),
        # two imports on one line
        (["import a.B; import a.C;"], [None, None]),
    ]

    def test_each_case(self):
        for lines, expected in self.TABLE:
            with self.subTest(lines=lines):
                found = facts(*lines, "", "class A { }")
                self.assertEqual([item.order for item in found], expected)

    def test_the_first_import_out_of_place(self):
        found = facts(
            "import a.C;", "import a.B;", "import a.A;", "class A { }"
        )
        self.assertEqual(imports.first_out_of_place(found).name, "a.B")
        self.assertIs(
            imports.first_out_of_place(facts("import a.A;", "class A { }")),
            None,
        )
        self.assertIs(imports.first_out_of_place(()), None)

    def test_the_blank_lines_are_found_with_carriage_returns_and_at_the_end(
        self,
    ):
        data = b"package a;\r\n\r\nimport a.C;\r\rimport a.D;\r\nclass A {}"
        parsed = parse(data)
        found = imports.read(
            parsed.unit, parsed.tokens, parsed.comments, parsed.decoded
        )
        self.assertEqual(
            [item.order for item in found], [None, "blank-inside-block"]
        )
        end = parse(b"import a.C;\n\n  ")
        self.assertEqual(end.state, "parsed")
        self.assertEqual(
            imports.read(end.unit, end.tokens, end.comments, end.decoded)[
                0
            ].order,
            None,
        )
