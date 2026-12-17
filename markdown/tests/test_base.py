# python-kind: test
"""The three rule bases and their helpers (Markdown decision 003).

A fake rule of each base runs on parsed files, on a file that is not
UTF-8 and on 10,000 nested block quotes (Markdown decisions 005 and
010). A tree is compared by its content, so a node is identified with
`is`.
"""

import codecs
from typing import override
import unittest

from markdowncheck.rules import base
from markdowncheck.sources import Source
from markdowncheck.syntax import parse, tree

DEPTH = 10_000
NOT_UTF8 = b"# Title\n\n> \xff\n"
DETAIL = "a fault"


def _source(data: bytes) -> Source:
    return Source("a.md", data, parse.parse(data))


class _SourceRule(base.Rule):
    """A rule that fails every file it is given.

    Attributes:
        seen: The files that reached the hook.
    """

    rule_id = "MKD-FAKE-001"

    def __init__(self):
        self.seen: list[Source] = []

    @override
    def check_source(self, source: Source) -> base.Outcome:
        self.seen.append(source)
        return base.Outcome(True, (base.Finding(1, 1, DETAIL),))


class _UnparsedRule(_SourceRule):
    judges_unparsed = True


class _DocumentRule(base.TreeRule):
    """A rule that fails every document it is given.

    Attributes:
        seen: The documents that reached the hook.
    """

    rule_id = "MKD-FAKE-002"

    def __init__(self):
        self.seen: list[tree.Document] = []

    @override
    def check_tree(
        self, document: tree.Document, source: Source
    ) -> base.Outcome:
        self.seen.append(document)
        return base.report([document], DETAIL)


class _UnparsedDocumentRule(_DocumentRule):
    judges_unparsed = True


class _EveryNodeRule(base.NodeRule):
    """A rule that fails every node it is given.

    Attributes:
        seen: Each node that reached the hook, with its parents.
    """

    rule_id = "MKD-FAKE-003"
    node_types = (tree.Node,)

    def __init__(self):
        self.seen: list[tuple[tree.Node, tuple[tree.Node, ...]]] = []

    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        self.seen.append((node, parents))
        return base.report([node], DETAIL)


class _UnparsedNodeRule(_EveryNodeRule):
    judges_unparsed = True


class _ImageRule(_EveryNodeRule):
    node_types = (tree.Image,)


class _BlockAndInlineRule(_EveryNodeRule):
    node_types = (tree.HtmlBlock, tree.HtmlInline)


class _SilentRule(_EveryNodeRule):
    @override
    def check_node(
        self, node: tree.Node, parents: tuple[tree.Node, ...], source: Source
    ) -> base.Outcome:
        self.seen.append((node, parents))
        return base.Outcome()


def _places(outcome: base.Outcome) -> list[tuple[int, int]]:
    return [(found.line, found.column) for found in outcome.findings]


class ARuleOnTheSource(unittest.TestCase):
    def test_the_hook_gets_the_source_and_its_outcome_is_the_answer(self):
        rule, source = _SourceRule(), _source(b"text\n")
        outcome = rule.check(source)
        self.assertEqual(
            outcome, base.Outcome(True, (base.Finding(1, 1, DETAIL),))
        )
        self.assertEqual(len(rule.seen), 1)
        self.assertIs(rule.seen[0], source)

    def test_an_empty_file_is_judged(self):
        rule = _SourceRule()
        self.assertTrue(rule.check(_source(b"")).applicable)

    def test_the_short_identifier_has_no_prefix(self):
        self.assertEqual(_SourceRule().short_id, "FAKE-001")


class ATreeRule(unittest.TestCase):
    def test_the_hook_gets_the_document_of_the_file(self):
        rule, source = _DocumentRule(), _source(b"# Title\n")
        self.assertEqual(_places(rule.check(source)), [(1, 1)])
        self.assertEqual(len(rule.seen), 1)
        self.assertIs(rule.seen[0], source.parsed.document)

    def test_an_empty_file_has_a_document_to_judge(self):
        rule = _DocumentRule()
        self.assertTrue(rule.check(_source(b"")).applicable)
        self.assertEqual(rule.seen, [tree.Document(1, 1)])

    def test_a_file_with_a_byte_order_mark_has_a_document_to_judge(self):
        rule = _DocumentRule()
        source = _source(codecs.BOM_UTF8 + b"text\n")
        self.assertTrue(rule.check(source).applicable)
        self.assertEqual(len(rule.seen), 1)


class ANodeRule(unittest.TestCase):
    def test_every_node_is_visited_in_document_order(self):
        data = b"# A `b`\n\n> - [c ![d](e)](f)\n\ng <i>\n\n---\n"
        rule = _EveryNodeRule()
        rule.check(_source(data))
        self.assertEqual(
            [type(node).__name__ for node, _ in rule.seen],
            [
                "Document",
                "Heading", "Text", "CodeSpan",
                "BlockQuote", "List", "ListItem", "Paragraph",
                "Link", "Text", "Image", "Text",
                "Paragraph", "Text", "HtmlInline",
                "ThematicBreak",
            ],
        )

    def test_the_parents_run_from_the_document_to_the_parent(self):
        source = _source(b"> - a\n")
        rule = _EveryNodeRule()
        rule.check(source)
        nodes = [node for node, _ in rule.seen]
        for index, (_, parents) in enumerate(rule.seen):
            with self.subTest(index=index):
                self.assertEqual(len(parents), index)
                self.assertTrue(
                    all(
                        parent is node
                        for parent, node in zip(parents, nodes, strict=False)
                    )
                )
        self.assertIs(nodes[0], source.parsed.document)
        self.assertIs(type(nodes[-1]), tree.Text)

    def test_a_node_after_a_deeper_one_has_only_its_own_parents(self):
        source = _source(b"> > a\n\nb\n")
        rule = _EveryNodeRule()
        rule.check(source)
        document = source.parsed.document
        last_block = document.children[-1]
        node, parents = rule.seen[-2]
        self.assertIs(node, last_block)
        self.assertEqual(len(parents), 1)
        self.assertIs(parents[0], document)
        node, parents = rule.seen[-1]
        self.assertIs(node, last_block.children[0])
        self.assertEqual(len(parents), 2)
        self.assertIs(parents[0], document)
        self.assertIs(parents[1], last_block)

    def test_siblings_have_the_same_parents(self):
        rule = _EveryNodeRule()
        rule.check(_source(b"a `b` c\n"))
        inlines = [parents for _, parents in rule.seen[2:]]
        self.assertEqual(len(inlines), 3)
        for parents in inlines:
            self.assertIs(parents[-1], rule.seen[1][0])

    def test_only_the_kinds_in_node_types_reach_the_hook(self):
        rule = _ImageRule()
        outcome = rule.check(_source(b"a ![b](c)\n\n[d](e) ![f](g)\n"))
        self.assertEqual(_places(outcome), [(1, 3), (3, 8)])
        self.assertEqual({type(node) for node, _ in rule.seen}, {tree.Image})

    def test_blocks_and_inlines_reach_one_hook(self):
        rule = _BlockAndInlineRule()
        outcome = rule.check(_source(b"a <i>\n\n<div>\nb\n</div>\n"))
        self.assertEqual(_places(outcome), [(1, 3), (3, 1)])

    def test_a_node_inside_a_node_of_the_same_kind_is_visited(self):
        rule = _ImageRule()
        outcome = rule.check(_source(b"![a ![b](c)](d)\n"))
        self.assertEqual(_places(outcome), [(1, 1), (1, 5)])


class ANodeRuleWithNothingToCheck(unittest.TestCase):
    def test_a_file_with_no_node_of_its_kinds_is_not_applicable(self):
        rule = _ImageRule()
        self.assertEqual(rule.check(_source(b"[a](b)\n")), base.Outcome())
        self.assertEqual(rule.seen, [])

    def test_an_empty_file_is_not_applicable(self):
        self.assertEqual(_ImageRule().check(_source(b"")), base.Outcome())

    def test_look_alikes_in_code_are_not_nodes_of_the_kind(self):
        rule = _ImageRule()
        data = b"`![a](b)`\n\n```text\n![a](b)\n```\n"
        self.assertEqual(rule.check(_source(data)), base.Outcome())

    def test_nodes_that_are_all_not_applicable_give_not_applicable(self):
        rule = _SilentRule()
        self.assertEqual(rule.check(_source(b"text\n")), base.Outcome())
        self.assertEqual(len(rule.seen), 3)


class AFileThatIsNotUtf8(unittest.TestCase):
    def test_no_base_calls_its_hook(self):
        for cls in (_SourceRule, _DocumentRule, _EveryNodeRule):
            with self.subTest(base=cls.__name__):
                rule = cls()
                self.assertEqual(rule.check(_source(NOT_UTF8)), base.Outcome())
                self.assertEqual(rule.seen, [])

    def test_a_rule_that_judges_unparsed_files_gets_the_source(self):
        rule, source = _UnparsedRule(), _source(NOT_UTF8)
        self.assertTrue(rule.check(source).applicable)
        self.assertEqual(len(rule.seen), 1)
        self.assertIs(rule.seen[0], source)

    def test_a_base_that_needs_the_document_stays_not_applicable(self):
        for cls in (_UnparsedDocumentRule, _UnparsedNodeRule):
            with self.subTest(base=cls.__name__):
                rule = cls()
                self.assertEqual(rule.check(_source(NOT_UTF8)), base.Outcome())
                self.assertEqual(rule.seen, [])


class TenThousandNestedBlockQuotes(unittest.TestCase):
    @classmethod
    @override
    def setUpClass(cls):
        cls.source = _source(b"> " * DEPTH + b"a\n")

    def test_a_rule_on_the_source_judges_the_file(self):
        rule = _SourceRule()
        self.assertTrue(rule.check(self.source).applicable)

    def test_a_tree_rule_judges_the_file(self):
        rule = _DocumentRule()
        self.assertTrue(rule.check(self.source).applicable)
        self.assertIs(rule.seen[0], self.source.parsed.document)

    def test_a_node_rule_reaches_every_block_quote(self):
        class QuoteRule(_SilentRule):
            node_types = (tree.BlockQuote,)

            @override
            def check_node(self, node, parents, source):
                self.seen.append((node.column, len(parents)))
                return base.Outcome(True)

        rule = QuoteRule()
        self.assertEqual(rule.check(self.source), base.Outcome(True))
        expected = [(2 * depth + 1, depth + 1) for depth in range(DEPTH)]
        self.assertEqual(rule.seen, expected)

    def test_a_node_rule_reaches_the_innermost_text(self):
        class TextRule(_EveryNodeRule):
            node_types = (tree.Text,)

        rule = TextRule()
        outcome = rule.check(self.source)
        self.assertEqual(_places(outcome), [(1, 2 * DEPTH + 1)])
        ((node, parents),) = rule.seen
        self.assertIs(type(node), tree.Text)
        self.assertEqual(len(parents), DEPTH + 2)
        self.assertIs(parents[0], self.source.parsed.document)
        self.assertIs(type(parents[-1]), tree.Paragraph)


class TheWalk(unittest.TestCase):
    def test_the_root_is_visited_when_it_is_of_a_wanted_kind(self):
        document = tree.Document(1, 1)
        ((node, parents),) = base.walk(document, (tree.Document,))
        self.assertIs(node, document)
        self.assertEqual(parents, ())

    def test_no_kinds_give_no_nodes(self):
        self.assertEqual(list(base.walk(tree.Document(1, 1), ())), [])


class TheBases(unittest.TestCase):
    def test_every_base_has_the_one_check(self):
        self.assertIs(base.TreeRule.check, base.Rule.check)
        self.assertIs(base.NodeRule.check, base.Rule.check)

    def test_a_node_rule_is_a_tree_rule_and_a_tree_rule_is_a_rule(self):
        self.assertTrue(issubclass(base.NodeRule, base.TreeRule))
        self.assertTrue(issubclass(base.TreeRule, base.Rule))

    def test_a_base_without_its_hook_cannot_be_made(self):
        for cls in (base.Rule, base.TreeRule, base.NodeRule):
            with (
                self.subTest(base=cls.__name__),
                self.assertRaises(TypeError),
            ):
                cls()

    def test_a_rule_judges_only_files_that_parse_unless_it_says_so(self):
        for cls in (base.Rule, base.TreeRule, base.NodeRule):
            with self.subTest(base=cls.__name__):
                self.assertFalse(cls.judges_unparsed)


class AtNode(unittest.TestCase):
    def test_the_finding_is_at_the_first_character_of_the_node(self):
        node = tree.Text(7, 4, "abc")
        self.assertEqual(
            base.at_node(node, DETAIL), base.Finding(7, 4, DETAIL)
        )

    def test_the_column_counts_code_points_and_a_tab_as_one(self):
        source = _source("é\U0001f600\t`x`\n".encode())
        span = source.parsed.document.children[0].children[-1]
        self.assertEqual(
            base.at_node(span, DETAIL), base.Finding(1, 4, DETAIL)
        )


class Report(unittest.TestCase):
    def test_no_nodes_is_judged_and_clean(self):
        self.assertEqual(base.report([], DETAIL), base.Outcome(True))

    def test_each_node_is_a_finding(self):
        nodes = [tree.Text(2, 1, "a"), tree.Text(3, 1, "b")]
        self.assertEqual(
            base.report(nodes, DETAIL),
            base.Outcome(
                True, (base.Finding(2, 1, DETAIL), base.Finding(3, 1, DETAIL))
            ),
        )

    def test_the_findings_are_in_order_of_line_and_then_column(self):
        nodes = [
            tree.Text(10, 1, "a"),
            tree.Text(2, 9, "b"),
            tree.Text(2, 3, "c"),
        ]
        self.assertEqual(
            _places(base.report(nodes, DETAIL)), [(2, 3), (2, 9), (10, 1)]
        )

    def test_two_nodes_at_one_place_are_two_findings(self):
        nodes = [tree.List(1, 1, "-"), tree.ListItem(1, 1)]
        self.assertEqual(
            _places(base.report(nodes, DETAIL)), [(1, 1), (1, 1)]
        )


class Combine(unittest.TestCase):
    def test_no_parts_are_not_applicable(self):
        self.assertEqual(base.combine([]), base.Outcome())

    def test_parts_that_are_not_applicable_are_not_applicable(self):
        parts = [base.Outcome(), base.Outcome()]
        self.assertEqual(base.combine(parts), base.Outcome())

    def test_one_applicable_part_makes_the_whole_applicable(self):
        for parts in (
            [base.Outcome(True), base.Outcome()],
            [base.Outcome(), base.Outcome(True)],
        ):
            with self.subTest(parts=parts):
                self.assertEqual(base.combine(parts), base.Outcome(True))

    def test_the_findings_keep_the_order_of_the_parts(self):
        first = base.Finding(5, 1, "first")
        second = base.Finding(2, 1, "second")
        third = base.Finding(3, 1, "third")
        parts = [
            base.Outcome(True, (first, second)),
            base.Outcome(),
            base.Outcome(True, (third,)),
        ]
        self.assertEqual(
            base.combine(parts), base.Outcome(True, (first, second, third))
        )
