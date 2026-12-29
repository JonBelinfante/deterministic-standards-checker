# python-kind: test
"""No waivers (A-3; PRD F5, AC8): nothing in a file silences a rule.

A comment that asks a tool to be quiet, an annotation that does the
same and a comment that names a rule change no finding. Each marker of
the standard (CMT-003) and each suppression annotation (CMT-004) is a
finding of its own, at the place the standard says. The configuration
cannot switch a rule off either.
"""

from collections.abc import Sequence
import json
from typing import Any

from tests.test_system_support import WithFolder

MARKERS = (
    "NOPMD",
    "NOSONAR",
    "CHECKSTYLE:OFF",
    "CHECKSTYLE:ON",
    "noinspection",
    "@formatter:off",
    "@formatter:on",
    "fmt:off",
    "fmt:on",
)
# Written with a space inside, so that no marker is spelled.
NOT_MARKERS = (
    "NO PMD",
    "NO SONAR",
    "CHECKSTYLE: OFF",
    "CHECKSTYLE :ON",
    "no inspection",
    "@formatter: off",
    "@ formatter:on",
    "fmt: off",
    "fmt :on",
    "NOP",
    "OFF",
    "@Suppress",
    "SuppressWarnings",
)
type Finding = dict[str, Any]
KIND = "// java-kind: library\n"
NAME = "Marked.java"
ANNOTATIONS = (
    "@SuppressWarnings",
    '@SuppressWarnings("unchecked")',
    '@SuppressWarnings({"unchecked", "rawtypes"})',
    '@SuppressWarnings(value = "all")',
    "@SuppressFBWarnings",
    '@SuppressFBWarnings("EI_EXPOSE_REP")',
    '@SuppressFBWarnings(value = "EI", justification = "x")',
    '@java.lang.SuppressWarnings("all")',
    '@edu.umd.cs.findbugs.annotations.SuppressFBWarnings("X")',
)
NOT_ANNOTATIONS = (
    "@SuppressWarningsOther",
    "@Suppress",
    "@MySuppressWarnings",
    "@SuppressFB",
    "@Deprecated",
    "@FunctionalInterface",
)


def _variants(marker: str) -> dict[str, str]:
    # Spell a marker in the letter cases that the standard covers.
    #
    # Args:
    #     marker: The marker as the standard writes it.
    #
    # Returns:
    #     The spellings, by what is different about each.
    return {
        "as written": marker,
        "upper": marker.upper(),
        "lower": marker.lower(),
        "swapped": marker.swapcase(),
        "inside a word": f"x{marker}y",
    }


class Builder:
    """A file built line by line, that remembers where comments start.

    Attributes:
        lines: The lines so far.
        starts: The line and column of each place that was marked.
    """

    def __init__(self) -> None:
        self.lines = [KIND.rstrip("\n"), "package a;", ""]
        self.starts: list[tuple[int, int]] = []

    def add(self, text: str, mark: str | None = None) -> None:
        """Add a line, and note where `mark` starts in it, if given.

        Args:
            text: The line, or lines separated by a line feed.
            mark: The text whose first place in the first line is noted.
        """
        if mark is not None:
            self.starts.append((len(self.lines) + 1, text.index(mark) + 1))
        self.lines.extend(text.split("\n"))

    def text(self) -> str:
        """Give the file.

        Returns:
            The text of the file, with a line feed at its end.
        """
        return "\n".join(self.lines) + "\n"


def _keys(
    findings: list[Finding], rule: str | None = None
) -> list[tuple[str, int, int]]:
    # Give the rule, line and column of each finding.
    #
    # Args:
    #     findings: The findings of a file, from the JSON verdict.
    #     rule: When given, only the findings of this rule.
    #
    # Returns:
    #     A tuple for each finding, in the order of the verdict.
    return [
        (item["rule"], item["location"]["line"], item["location"]["column"])
        for item in findings
        if rule is None or item["rule"] == rule
    ]


class Findings(WithFolder):
    """A folder where one file is written and judged at a time."""

    populate = False

    def judge(self, text: str, extra: Sequence[str] = ()) -> list[Finding]:
        """Write the file and judge it, whole, in a JSON run.

        Args:
            text: The text of the file.
            extra: More options for the run.

        Returns:
            The findings of the file.
        """
        self.write(NAME, text)
        out = self.run_check([NAME], extra=extra)[1]
        return json.loads(out)["files"][0]["findings"]


class EveryMarkerIsAFinding(Findings):
    """CMT-003: a comment with a marker is one finding, at its start."""

    def comments(self, text: str) -> Builder:
        """Write a file with the text in seven comments.

        Args:
            text: The text that each comment holds.

        Returns:
            The builder, with the start of each comment noted.
        """
        build = Builder()
        build.add(f"// {text}", "//")
        build.add(f"/* {text} */", "/*")
        build.add(f"/** {text} */", "/**")
        build.add(f"/*\n * more\n * {text}\n */", "/*")
        build.add("class Marked {")
        build.add(f"  int field; // {text}", "//")
        build.add(f"  /* {text} */ int other;", "/*")
        build.add(f"  void f() {{ int a = 0; /* {text} */ }}", "/*")
        build.add("}")
        return build

    def test_each_marker_in_each_form_is_one_finding_at_the_comment(self):
        for marker in MARKERS:
            for how, text in _variants(marker).items():
                with self.subTest(marker=marker, written=how):
                    build = self.comments(text)
                    found = _keys(self.judge(build.text()), "JAV-CMT-003")
                    expected = [
                        ("JAV-CMT-003", line, column)
                        for line, column in build.starts
                    ]
                    self.assertEqual(sorted(found), sorted(expected))
                    self.assertEqual(len(found), 7)

    def test_a_comment_with_several_markers_is_one_finding(self):
        build = Builder()
        build.add("// NOPMD NOSONAR CHECKSTYLE:OFF noinspection", "//")
        build.add("/* fmt:off", "/*")
        build.add("   @formatter:off", None)
        build.add("   nopmd */", None)
        build.add("class Marked {}")
        found = _keys(self.judge(build.text()), "JAV-CMT-003")
        self.assertEqual(
            sorted(found), [("JAV-CMT-003", 4, 1), ("JAV-CMT-003", 5, 1)]
        )

    def test_a_marker_on_a_later_line_is_found_at_the_comment_start(self):
        build = Builder()
        build.add("/**", "/**")
        build.add(" * A line.", None)
        build.add(" * More. NOSONAR", None)
        build.add(" */", None)
        build.add("class Marked {}")
        found = _keys(self.judge(build.text()), "JAV-CMT-003")
        self.assertEqual(found, [("JAV-CMT-003", 4, 1)])

    def test_a_marker_in_a_licence_comment_is_found(self):
        text = KIND + "// Licence NOPMD\npackage a;\n\nclass Marked {}\n"
        found = _keys(self.judge(text), "JAV-CMT-003")
        self.assertEqual(found, [("JAV-CMT-003", 2, 1)])

    def test_a_spelling_with_a_space_in_it_is_not_a_marker(self):
        for text in NOT_MARKERS:
            with self.subTest(text=text):
                build = self.comments(text)
                found = _keys(self.judge(build.text()), "JAV-CMT-003")
                self.assertEqual(found, [])

    def test_a_marker_that_is_not_in_a_comment_is_not_a_comment_finding(self):
        text = (
            KIND + "package a;\n\nclass Marked {\n"
            '  String text = "NOPMD NOSONAR CHECKSTYLE:OFF";\n'
            "  char mark = '@';\n"
            "  int noinspection;\n"
            "  int fmt;\n"
            '  String block = """\n    fmt:off\n    @formatter:off\n    """;\n'
            "}\n"
        )
        self.assertEqual(_keys(self.judge(text), "JAV-CMT-003"), [])

    def test_the_marker_changes_no_other_finding(self):
        plain = KIND + "package a;\n\nclass Marked { void f() {} }\n"
        base = self.judge(plain)
        self.assertGreater(len(base), 2)
        for marker in MARKERS:
            with self.subTest(marker=marker):
                marked = plain.rstrip("\n") + f" // {marker}\n"
                after = self.judge(marked)
                comment = (4, marked.splitlines()[3].index("//") + 1)
                self.assertEqual(
                    sorted(_keys(after)),
                    sorted([*_keys(base), ("JAV-CMT-003", *comment)]),
                )

    def test_a_marker_in_every_kind_of_file_is_a_finding(self):
        for kind in ("application", "library", "test"):
            with self.subTest(kind=kind):
                text = (
                    f"// java-kind: {kind}\npackage a;\n\n"
                    "// NOPMD\nclass M {}\n"
                )
                self.assertIn(("JAV-CMT-003", 4, 1), _keys(self.judge(text)))

    def test_a_marker_in_a_file_with_no_kind_is_a_finding(self):
        text = "package a;\n\n// NOPMD\nclass M {}\n"
        self.assertIn(("JAV-CMT-003", 3, 1), _keys(self.judge(text)))


class EveryAnnotationIsAFinding(Findings):
    """CMT-004: each annotation is one finding, at its `@`."""

    def build(self, annotation: str) -> tuple[str, list[tuple[int, int]]]:
        """Write a file with the annotation in six places.

        Args:
            annotation: The annotation, written as in the file.

        Returns:
            The text of the file, and the line and column of each `@`.
        """
        build = Builder()
        build.add(annotation, "@")
        build.add("class Marked {")
        build.add(f"  {annotation}", "@")
        build.add("  int field;")
        build.add(f"  {annotation}", "@")
        build.add("  Marked() {}")
        build.add(f"  {annotation}", "@")
        build.add("  void f(int a) {")
        build.add(f"    {annotation}", "@")
        build.add("    int local = a;")
        build.add("  }")
        build.add(f"  void g({annotation} int a) {{}}", "@")
        build.add("}")
        return build.text(), build.starts

    def test_each_annotation_in_each_place_is_one_finding_at_the_at_sign(self):
        for annotation in ANNOTATIONS:
            with self.subTest(annotation=annotation):
                text, starts = self.build(annotation)
                found = _keys(self.judge(text), "JAV-CMT-004")
                expected = [
                    ("JAV-CMT-004", line, column) for line, column in starts
                ]
                self.assertEqual(sorted(found), sorted(expected))
                self.assertEqual(len(found), 6)

    def test_an_annotation_on_every_kind_of_declaration_is_found(self):
        for head in (
            "interface Marked {}",
            "enum Marked { ONE }",
            "record Marked(int a) {}",
            "@interface Marked {}",
            "final class Marked {}",
        ):
            with self.subTest(head=head):
                text = (
                    KIND
                    + 'package a;\n\n@SuppressWarnings("all")\n'
                    + head
                    + "\n"
                )
                self.assertIn(("JAV-CMT-004", 4, 1), _keys(self.judge(text)))

    def test_a_name_that_only_looks_like_one_is_not_found(self):
        for annotation in NOT_ANNOTATIONS:
            with self.subTest(annotation=annotation):
                text, _ = self.build(annotation)
                self.assertEqual(_keys(self.judge(text), "JAV-CMT-004"), [])

    def test_an_annotation_in_a_comment_or_a_string_is_not_an_annotation(self):
        text = (
            KIND + "package a;\n\nclass Marked {\n"
            '  String text = "@SuppressWarnings";\n'
            "  // @SuppressWarnings\n"
            "}\n"
        )
        found = self.judge(text)
        self.assertEqual(_keys(found, "JAV-CMT-004"), [])
        self.assertEqual(_keys(found, "JAV-CMT-003"), [])

    def test_the_annotation_changes_no_other_finding(self):
        plain = KIND + "package a;\n\nclass Marked { void f() {} }\n"
        base = {item["rule"] for item in self.judge(plain)}
        for annotation in ANNOTATIONS:
            with self.subTest(annotation=annotation):
                text = (
                    KIND + f"package a;\n\n{annotation}\n"
                    "class Marked { void f() {} }\n"
                )
                after = {item["rule"] for item in self.judge(text)}
                extra = after - base
                self.assertIn("JAV-CMT-004", extra)
                self.assertTrue(
                    all(
                        rule == "JAV-CMT-004" or rule.startswith("JAV-ANN-")
                        for rule in extra
                    )
                )
                self.assertLessEqual(base, after)


class NothingElseSilencesARule(Findings):
    """A comment that names a rule or a tool, or the configuration."""

    PLAIN = KIND + "package a;\n\nclass Marked { void f() {} }\n"
    ASKS = (
        "JAV-NAME-009",
        "JAV-NAME-009 ignore",
        "java-standard: disable all",
        "noqa",
        "nolint",
        "lint:ignore NAME-009",
        "type: ignore",
        "pylint: disable=all",
        "eslint-disable",
        "rubocop:disable all",
        "lgtm",
        "SuppressWarnings",
        "java-kind: application",
        "pragma: no cover",
        '@SuppressWarnings("all")',
    )

    def test_a_comment_that_asks_for_silence_changes_nothing(self):
        base = _keys(self.judge(self.PLAIN))
        for asks in self.ASKS:
            for place in ("trailing", "above", "block", "javadoc"):
                with self.subTest(asks=asks, place=place):
                    text = self._with(asks, place)
                    after = _keys(self.judge(text))
                    self.assertLessEqual(len(base), len(after))
                    kept = {rule for rule, *_ in base}
                    self.assertEqual(
                        sorted(rule for rule, *_ in base),
                        sorted(rule for rule, *_ in after if rule in kept),
                    )

    def _with(self, asks: str, place: str) -> str:
        # Put a comment that asks for silence in the plain file.
        #
        # Args:
        #     asks: What the comment says.
        #     place: `trailing`, `above`, `block` or `javadoc`.
        #
        # Returns:
        #     The text of the file.
        head, tail = self.PLAIN.split("class Marked", 1)
        tail = "class Marked" + tail
        if place == "trailing":
            return self.PLAIN.rstrip("\n") + f" // {asks}\n"
        if place == "above":
            return f"{head}// {asks}\n{tail}"
        if place == "block":
            return f"{head}/* {asks} */\n{tail}"
        return f"{head}/**\n * {asks}\n */\n{tail}"

    def test_the_kind_line_cannot_carry_a_waiver(self):
        text = self.PLAIN.replace("library\n", "library // NOPMD\n", 1)
        rules = {item["rule"] for item in self.judge(text)}
        self.assertLessEqual({"JAV-STRUCT-003", "JAV-CMT-003"}, rules)

    def test_the_configuration_cannot_name_a_rule(self):
        self.write(NAME, self.PLAIN)
        for line in (
            "JAV-CMT-003 = 0",
            "CMT-003 = off",
            "JAV-CMT-003 = true",
            "disable = JAV-CMT-003",
            "max_file_lines = 100\n" "JAV-NAME-009 = 0",
            "ignore JAV-NAME-009",
        ):
            with self.subTest(line=line):
                settings = self.write("settings.cfg", line + "\n")
                code, out, err = self.run_check(
                    [NAME], extra=["--config", str(settings)]
                )
                self.assertEqual((code, out), (2, ""))
                self.assertIn("--config", err)

    def test_the_thresholds_cannot_hide_a_marker_or_an_annotation(self):
        text = (
            KIND + 'package a;\n\n// NOPMD\n@SuppressWarnings("all")\n'
            "class Marked {}\n"
        )
        for value in ("1", "500", "1000000"):
            with self.subTest(value=value):
                settings = self.write(
                    "settings.cfg",
                    f"max_file_lines = {value}\nmax_class_methods = {value}\n"
                    f"max_class_fields = {value}\n",
                )
                found = self.judge(text, ["--config", str(settings)])
                rules = {item["rule"] for item in found}
                self.assertLessEqual({"JAV-CMT-003", "JAV-CMT-004"}, rules)
