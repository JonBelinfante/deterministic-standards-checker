# python-kind: test
"""The module declaration of `module-info.java` (JLS 7.3 and 7.7).

The oracle comparison of the syntax tests cannot be made here: the
standard library of the test runner has no reader of Java at all, and
the checker never runs a compiler (Java decision 007). The tests below
stand on the text of the grammar in the JLS instead.
"""

import random
import unittest
from unittest import mock

from javacheck.syntax import errors
from javacheck.syntax.cursor import NESTING_LIMIT
from javacheck.syntax.grammar_modules import ModuleGrammar
from javacheck.syntax.parse import MODULE, MODULE_INFO, Parsed, parse
from javacheck.syntax.tree_modules import (
    ExportsDirective,
    ModularUnit,
    OpensDirective,
    ProvidesDirective,
    RequiresDirective,
    UsesDirective,
)
from tests.test_syntax_random import mutate_up_to


def read(text, path=MODULE_INFO):
    """Parse a text under a path.

    Args:
        text: The Java text.
        path: The path of the file.

    Returns:
        The result of `parse`.
    """
    return parse(text.encode("utf-8"), None, path)


def directives(text):
    """Give the directives of a module that must read.

    Args:
        text: The text of a `module-info.java`.

    Returns:
        The directives, in order.
    """
    result = read(text)
    if result.state != MODULE:
        raise ValueError(f"not a module: {result.state}")
    return result.module.module.directives


def names(parts, result):
    """Spell a dotted name.

    Args:
        parts: The QualifiedName.
        result: The result that holds the tokens.

    Returns:
        The name as text.
    """
    return ".".join(result.tokens[index].text for index in parts.parts)


class Directives(unittest.TestCase):
    def test_every_directive_reads(self):
        rows = (
            ("requires a.b;", RequiresDirective, (False, False)),
            ("requires transitive a;", RequiresDirective, (True, False)),
            ("requires static a;", RequiresDirective, (False, True)),
            ("requires transitive static a;", RequiresDirective, (True, True)),
            ("requires static transitive a;", RequiresDirective, (True, True)),
            ("requires transitive;", RequiresDirective, (False, False)),
            ("requires transitive.a;", RequiresDirective, (False, False)),
            ("requires static transitive;", RequiresDirective, (False, True)),
            ("requires requires;", RequiresDirective, (False, False)),
            ("exports a.b;", ExportsDirective, ()),
            ("exports a.b to c;", ExportsDirective, ()),
            ("exports a.b to c.d, e, f.g;", ExportsDirective, ()),
            ("opens a.b;", OpensDirective, ()),
            ("opens a.b to c, d;", OpensDirective, ()),
            ("uses a.B;", UsesDirective, ()),
            ("uses B;", UsesDirective, ()),
            ("provides a.B with c.D;", ProvidesDirective, ()),
            ("provides a.B with c.D, e.F;", ProvidesDirective, ()),
            ("exports to to to;", ExportsDirective, ()),
            ("provides with with with;", ProvidesDirective, ()),
        )
        for text, kind, flags in rows:
            with self.subTest(text=text):
                found = directives(f"module m {{ {text} }}")
                self.assertEqual(len(found), 1)
                self.assertIs(type(found[0]), kind)
                if flags:
                    self.assertEqual(
                        (found[0].is_transitive, found[0].is_static), flags
                    )

    def test_the_names_and_targets_are_kept(self):
        text = (
            "module m { exports a.b to c.d, e; provides x.Y with p.Q, r.S; "
            "requires transitive java.base; }"
        )
        result = read(text)
        exports, provides, requires = result.module.module.directives
        self.assertEqual(names(exports.name, result), "a.b")
        self.assertEqual(
            [names(item, result) for item in exports.targets], ["c.d", "e"]
        )
        self.assertEqual(names(provides.name, result), "x.Y")
        self.assertEqual(
            [names(item, result) for item in provides.providers],
            ["p.Q", "r.S"],
        )
        self.assertEqual(names(requires.name, result), "java.base")
        self.assertEqual(exports.first, 3)
        self.assertEqual(result.tokens[exports.last].text, ";")

    def test_the_directives_keep_their_order(self):
        found = directives(
            "module m { uses a; requires b; opens c; exports d; "
            "provides e with f; }"
        )
        self.assertEqual(
            [type(item) for item in found],
            [
                UsesDirective,
                RequiresDirective,
                OpensDirective,
                ExportsDirective,
                ProvidesDirective,
            ],
        )

    def test_an_empty_body_reads(self):
        self.assertEqual(directives("module m { }"), ())


class Unit(unittest.TestCase):
    def test_the_parts_of_the_unit(self):
        text = (
            "// java-kind: library\nimport a.B;\nimport static a.C.d;\n"
            "import e.*;\n/* c */ @A @B(1) open module x.y { }\n"
        )
        result = read(text)
        unit = result.module
        self.assertIsInstance(unit, ModularUnit)
        self.assertEqual(result.state, MODULE)
        self.assertIsNone(result.error)
        self.assertIsNone(result.unit)
        self.assertEqual(result.profile, "library")
        self.assertEqual(len(unit.imports), 3)
        self.assertTrue(unit.module.is_open)
        self.assertEqual(len(unit.module.annotations), 2)
        self.assertEqual(names(unit.module.name, result), "x.y")
        self.assertEqual(len(unit.comments), 2)
        self.assertEqual((unit.first, unit.last), (0, len(result.tokens) - 1))
        self.assertEqual(len(result.comments), 2)

    def test_a_module_that_is_not_open(self):
        self.assertFalse(read("module m { }").module.module.is_open)

    def test_the_words_are_names_elsewhere(self):
        for text in (
            "module open { }",
            "module module { requires module; }",
            "open module open.module { exports opens; uses to; }",
            "module requires.exports { requires provides; }",
        ):
            with self.subTest(text=text):
                self.assertEqual(read(text).state, MODULE)

    def test_only_a_name_that_is_exactly_module_info_is_read_so(self):
        for path in (
            "module-info.java",
            "src/main/java/module-info.java",
            "a/b/module-info.java",
        ):
            with self.subTest(path=path):
                self.assertEqual(read("module m { }", path).state, MODULE)
        for path in (
            "",
            "Foo.java",
            "my-module-info.java",
            "x/my-module-info.java",
            "Module-Info.java",
            "a/Module-Info.java",
            "module-info.java.txt",
            "module-info.jav",
            "module-info.java/x.java",
            "module_info.java",
        ):
            with self.subTest(path=path):
                result = read("module m { }", path)
                self.assertEqual(result.state, "not-parsed")
                self.assertEqual(result.error.kind, "module")

    def test_a_file_that_is_not_a_module_is_not_parsed(self):
        for text in (
            "package p;\n\npublic class A {\n}\n",
            "",
            "import a.B;\n",
            "// only a comment\n",
            "interface A { }",
        ):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.state, "not-parsed")
                self.assertEqual(result.error.kind, "module")
                self.assertIsNone(result.module)
                self.assertIsNone(result.unit)
                self.assertEqual(read(text, "A.java").state, "parsed")

    def test_the_path_is_optional(self):
        self.assertEqual(parse(b"module m { }").state, "not-parsed")
        self.assertEqual(parse(b"module m { }", None).error.kind, "module")


BROKEN = (
        "module a.b { requires }",
        "module a.b { requires ; }",
        "module a { requires a }",
        "module a { requires a.; }",
        "module a { requires static; }",
        "module a { requires transitive static; }",
        "module a { exports ; }",
        "module a { exports a to ; }",
        "module a { exports a to b, ; }",
        "module a { exports a to b }",
        "module a { exports a from b; }",
        "module a { opens ; }",
        "module a { opens a to; }",
        "module a { uses ; }",
        "module a { uses a b; }",
        "module a { provides a; }",
        "module a { provides a with ; }",
        "module a { provides a with b, ; }",
        "module a { provides a to b; }",
        "module a { provide a with b; }",
        "module a { requires a; ; }",
        "module a { class B { } }",
        "module a { 1; }",
        "module a { import b.C; }",
        "module a { requires 1; }",
        "module a { requires if; }",
        "module a { requires a.if; }",
        "module a {",
        "module a { requires b;",
        "module a { } }",
        "module a { } ;",
        "module a { } class B { }",
        "module a { } module b { }",
        "module a { } import b.C;",
        "open module a { } open",
        "package p; module a { }",
        "@A package p; module a { }",
        "import a.B;; module a { }",
        "module a { @A requires b; }",
        "module a { requires b; } @A",
        "module a { requires b } }",
    )


class Refusals(unittest.TestCase):
    def test_a_module_that_does_not_read_is_the_kind_module(self):
        for text in BROKEN:
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.state, "not-parsed")
                self.assertEqual(result.error.kind, "module")
                self.assertEqual(result.tokens, ())
                self.assertIsNone(result.module)

    def test_what_is_not_a_module_has_its_own_kind(self):
        for text in (
            "module",
            "open",
            "@A",
            "import a.B; @A",
            "module a",
            "module a.b",
            "class",
            "}",
            "@A(",
            "open open module a { }",
            "import a.B; package p; module a { }",
            "@A import a.B; module a { }",
            "module a b { }",
            "module a.b.{ }",
            "module { }",
        ):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.state, "not-parsed")
                self.assertEqual(result.error.kind, "syntax")

    def test_a_bad_file_is_refused_in_the_same_way_as_anywhere(self):
        for data, state, kind in (
            (b"\xff", "not-utf8", "encoding"),
            (b"module a { requires \x01b; }", "not-parsed", "control"),
            (b'module a { requires "b; }', "not-parsed", "lexical"),
            (b"module a { requires b; } /*", "not-parsed", "lexical"),
        ):
            with self.subTest(data=data):
                result = parse(data, None, MODULE_INFO)
                self.assertEqual(
                    (result.state, result.error.kind), (state, kind)
                )

    def test_a_broken_annotation_before_the_module_is_not_a_module(self):
        result = read("@A( module m { }")
        self.assertEqual(result.error.kind, "syntax")


class Newer(unittest.TestCase):
    def test_import_module_is_a_newer_form_in_module_info(self):
        text = (
            "import module java.base;\n\n"
            "module m { requires java.logging; }\n"
        )
        result = read(text)
        self.assertEqual(result.state, "newer")
        self.assertEqual(result.error.kind, "newer")
        self.assertEqual(result.newer_at, 0)
        self.assertEqual(result.newer_reports, (0,))
        self.assertIsNone(result.module)
        self.assertEqual(result, read(text, "A.java"))

    def test_each_import_module_is_reported(self):
        text = (
            "import a.B;\nimport module x;\nimport module y.z;\n"
            "module m { }\n"
        )
        result = read(text)
        self.assertEqual(result.state, "newer")
        self.assertEqual(result.newer_at, text.index("import module x"))
        self.assertEqual(
            result.newer_reports,
            (text.index("import module x"), text.index("import module y")),
        )

    def test_import_module_with_a_broken_module_is_not_parsed(self):
        for text in (
            "import module a;\nmodule m { requires }\n",
            "import module a;\nmodule m { } class B { }\n",
            "import module a;\nmodule m { requires b; \n",
        ):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.state, "not-parsed")
                self.assertEqual(result.error.kind, "module")

    def test_a_broken_import_module_line_is_a_syntax_error(self):
        text = "import module a\nmodule m { }\n"
        self.assertEqual(read(text), read(text, "A.java"))

    def test_import_of_a_type_named_module_is_an_ordinary_import(self):
        result = read("import module;\nmodule m { }\n")
        self.assertEqual(result.state, MODULE)
        self.assertEqual(len(result.module.imports), 1)

    def test_a_compact_source_file_is_newer_in_module_info_too(self):
        text = "module a;\n"
        self.assertEqual(read(text), read(text, "A.java"))

    def test_import_module_in_another_file_name_is_unchanged(self):
        text = "import module a;\nmodule m { }\n"
        self.assertEqual(read(text, "A.java").state, "newer")


def nested(depth):
    """Make a module with an annotation whose value nests.

    Args:
        depth: How many arrays hold the value.

    Returns:
        The text.
    """
    return (
        "@A("
        + "{" * depth
        + "1"
        + "}" * depth
        + ") module m { requires a; }"
    )


class Limits(unittest.TestCase):
    def test_the_nesting_limit_holds_in_an_annotation(self):
        edge = 0
        while read(nested(edge + 1)).state == MODULE:
            edge += 1
        self.assertGreaterEqual(edge, NESTING_LIMIT - 4)
        self.assertLessEqual(edge, NESTING_LIMIT)
        self.assertEqual(read(nested(edge)).state, MODULE)
        beyond = read(nested(edge + 1))
        self.assertEqual(beyond.state, "not-parsed")
        self.assertEqual(beyond.error.kind, "nesting")
        deep = read(nested(NESTING_LIMIT * 100))
        self.assertEqual(deep.error.kind, "nesting")

    def test_a_long_body_reads_without_recursion(self):
        body = " ".join(f"requires m{number};" for number in range(5000))
        result = read(f"module m {{ {body} }}")
        self.assertEqual(len(result.module.module.directives), 5000)

    def test_a_long_dotted_name_reads(self):
        name = ".".join(["a"] * 5000)
        self.assertEqual(read(f"module {name} {{ }}").state, MODULE)

    def test_the_time_limit_poll_is_called(self):
        calls = []
        body = " ".join(f"requires m{number};" for number in range(200))
        parse(f"module m {{ {body} }}".encode(), calls.append, MODULE_INFO)
        self.assertTrue(calls)
        self.assertEqual(set(calls), {"parsing"})

    def test_a_recursion_error_is_the_nesting_error(self):
        with mock.patch.object(
            ModuleGrammar, "parse_modular_unit", side_effect=RecursionError
        ):
            result = read("module m { }")
        self.assertEqual(result.error.kind, "nesting")


class Random(unittest.TestCase):
    PIECES = (
        "module", "open", "requires", "transitive", "static", "exports",
        "opens", "uses", "provides", "to", "with", "a", "b.c", ".", ",",
        ";", "{", "}", "@", "@A", "import", "import module", "package",
        "class", "(", ")", "1", "\n", " ",
    )
    SEEDS = (
        "module a.b { requires transitive static c; exports d to e, f; }",
        "import a.B;\n@A open module a { opens b to c; uses D; "
        "provides E with F, G; }\n",
        "import module m;\nmodule a { }\n",
    )

    def _check(self, data):
        result = parse(data, None, MODULE_INFO)
        self.assertIsInstance(result, Parsed)
        self.assertIn(
            result.state, (MODULE, "parsed", "newer", "not-parsed", "not-utf8")
        )
        self.assertEqual(
            result.error is None, result.state in (MODULE, "parsed")
        )
        if result.error is not None:
            self.assertIn(result.error.kind, errors.KINDS)
        self.assertEqual(result.module is not None, result.state == MODULE)
        if result.state == MODULE:
            unit = result.module
            self.assertLessEqual(unit.last, len(result.tokens) - 1)
            self.assertIsNone(result.unit)
        return result

    def test_random_sequences_of_words(self):
        generator = random.Random(20261230)
        modules = 0
        for _ in range(5000):
            text = " ".join(
                generator.choice(self.PIECES)
                for _ in range(generator.randint(0, 30))
            )
            modules += self._check(text.encode()).state == MODULE
        self.assertGreaterEqual(modules, 0)

    def test_random_changes_to_a_module(self):
        generator = random.Random(1230)
        states = set()
        for _ in range(5000):
            text = mutate_up_to(generator.choice(self.SEEDS), generator, 3)
            states.add(self._check(text.encode()).state)
        self.assertIn(MODULE, states)
        self.assertIn("not-parsed", states)

    def test_random_bytes(self):
        generator = random.Random(99)
        for _ in range(3000):
            data = bytes(
                generator.randrange(256)
                for _ in range(generator.randint(0, 60))
            )
            self._check(data)

    def test_the_same_bytes_give_the_same_result(self):
        data = self.SEEDS[1].encode()
        self.assertEqual(
            parse(data, None, MODULE_INFO), parse(data, None, MODULE_INFO)
        )
