# python-kind: test
"""Random and very deep input to the syntax module (design 4.10).

10,000 seeded random cases, half of them random bytes and half small
documents with random changes, each give a `Parsed`: a document for
bytes that are UTF-8 and the error for bytes that are not. And nothing
recurses over the depth of the input, so 10,000 nested block quotes,
list items, brackets or images are parsed (Markdown decision 010).

No case nests list items with `-` or `*`: a long line of either is slow
to read, which is a matter of time and not of depth.
"""

import codecs
from collections import Counter
import random
import unittest

from markdowncheck.syntax import parse, tree

SEED = 20261217
CASES = 5_000
DEPTH = 10_000

# What Markdown gives a meaning to, so that random bytes often spell it.
MARKS = b" \t\n\r#>-+*_=`~<>[]()!\\:/.\"'1a"

PIECES = (
    b"\n", b"\n\n", b"\r", b"\r\n", b" ", b"    ", b"\t", b"\x00",
    b"\xff", b"\x80", b"\xe2\x82", codecs.BOM_UTF8, "é".encode(),
    "\U0001f600".encode(), b"# ", b"###### ", b"> ", b">", b"- ", b"+ ",
    b"1. ", b"10) ", b"---", b"===", b"```", b"~~~", b"`", b"``", b"<",
    b">", b"<!--", b"-->", b"<?", b"<![CDATA[", b"]]>", b"<div>",
    b"</div>", b"<pre>", b"<https://a.b>", b"[", b"]", b"![", b"](", b"(",
    b")", b"[a]", b"[a]:", b"][a]", b"[]", b" /u", b'"', b"'", b"\\",
    b"&amp;", b"|",
)

DOCUMENTS = (
    b"# Title\n\nSome text with `code` and [a link](u).\n",
    b"Setext\n===\n\nSecond\n---\n",
    b"> A quote\nthat goes on\n>\n> > and nests\n",
    b"- one\n- two\n  1. three\n  2. four\n\n  more of two\n",
    b"```sh\nls -l\n```\n\n~~~\nopen\n",
    b"    indented code\n\n\tand a tab\n",
    b"<div>\nraw\n</div>\n\n<!-- a comment -->\n",
    b"See [one][a] and ![two][a] and [a].\n\n[a]: /url 'title'\n",
    b"![a picture](p.png) and ![one ![inside](i)](o)\n",
    b"Text <b>bold</b> <https://example.com> <me@example.com>.\n",
    b"| a | b |\n| - | - |\n| c | d |\n\n***\n",
    b"* [ ] a task\r\n* \\[escaped\\]\r\n\r\nend\r\n",
    codecs.BOM_UTF8 + "Café `世\n界` done\n".encode(),
)


def _random_bytes(chooser: random.Random) -> bytes:
    length = chooser.randint(0, 120)
    if chooser.random() < 0.5:
        return chooser.randbytes(length)
    return bytes(chooser.choices(MARKS, k=length))


def _insert(chooser: random.Random, data: bytes, at: int) -> bytes:
    return data[:at] + chooser.choice(PIECES) + data[at:]


def _overwrite(chooser: random.Random, data: bytes, at: int) -> bytes:
    return data[:at] + chooser.randbytes(1) + data[at + 1 :]


def _delete(chooser: random.Random, data: bytes, at: int) -> bytes:
    return data[:at] + data[at + chooser.randint(1, 6) :]


def _repeat(chooser: random.Random, data: bytes, at: int) -> bytes:
    end = at + chooser.randint(1, 12)
    return data[:end] + data[at:]


def _cut(_chooser: random.Random, data: bytes, at: int) -> bytes:
    return data[:at]


# Inserting is listed three times, as it is what makes new constructs.
CHANGES = (_insert, _insert, _insert, _overwrite, _delete, _repeat, _cut)


def _mutated(chooser: random.Random) -> bytes:
    data = chooser.choice(DOCUMENTS)
    for _ in range(chooser.randint(1, 6)):
        change = chooser.choice(CHANGES)
        data = change(chooser, data, chooser.randint(0, len(data)))
    return data


def _is_utf8(data: bytes) -> bool:
    try:
        data.decode()
    except UnicodeDecodeError:
        return False
    return True


def _walk(document: tree.Node) -> list[tree.Node]:
    found = []
    waiting = [document]
    while waiting:
        node = waiting.pop()
        found.append(node)
        waiting += reversed(node.children)
    return found


def _stands(text: tree.Text, lines: list[str]) -> bool:
    start = text.column - 1
    return lines[text.line - 1][start : start + len(text.text)] == text.text


class RandomInput(unittest.TestCase):
    """Every case gives a `Parsed` in one of its two states."""

    def _assert_document(self, parsed: parse.Parsed) -> None:
        self.assertIsNone(parsed.error)
        self.assertIs(type(parsed.document), tree.Document)
        lines = parsed.decoded.text.split("\n")
        texts = [
            node
            for node in _walk(parsed.document)
            if isinstance(node, tree.Text)
        ]
        misplaced = [
            (node.line, node.column, node.text)
            for node in texts
            if not _stands(node, lines)
        ]
        self.assertEqual(misplaced, [])

    def _assert_parsed(self, data: bytes) -> bool:
        parsed = parse.parse(data)
        self.assertIs(type(parsed), parse.Parsed)
        utf8 = _is_utf8(data)
        self.assertEqual(parsed.decoded.not_utf8, not utf8)
        if utf8:
            self._assert_document(parsed)
        else:
            self.assertEqual(
                (parsed.error, parsed.document), (parse.ENCODING, None)
            )
        return utf8

    def _run_cases(self, make, seed: int) -> Counter[bool]:
        chooser = random.Random(seed)
        states: Counter[bool] = Counter()
        for case in range(CASES):
            data = make(chooser)
            with self.subTest(seed=seed, case=case, data=data):
                states[self._assert_parsed(data)] += 1
        return states

    def test_random_bytes(self):
        states = self._run_cases(_random_bytes, SEED)
        # Both states must be well represented, or the cases test less.
        self.assertGreater(states[True], CASES // 4)
        self.assertGreater(states[False], CASES // 4)

    def test_mutated_documents(self):
        states = self._run_cases(_mutated, SEED + 1)
        self.assertGreater(states[True], CASES // 4)
        self.assertGreater(states[False], CASES // 20)


class DeepInput(unittest.TestCase):
    """What the tests of deep input share: the tree of a text."""

    def _nodes(self, text: str) -> list[tree.Node]:
        parsed = parse.parse(text.encode())
        self.assertIsNone(parsed.error)
        assert parsed.document is not None
        return _walk(parsed.document)

    def _count(self, text: str) -> Counter[type[tree.Node]]:
        return Counter(map(type, self._nodes(text)))


class DeepBlockQuotes(DeepInput):
    """Block quotes inside block quotes."""

    def test_markers_together(self):
        found = self._count(">" * DEPTH + " a\n")
        self.assertEqual(found[tree.BlockQuote], DEPTH)
        self.assertEqual(found[tree.Text], 1)

    def test_markers_with_spaces(self):
        found = self._count("> " * DEPTH + "a\n")
        self.assertEqual(found[tree.BlockQuote], DEPTH)

    def test_a_lazy_line_reaches_the_paragraph(self):
        found = self._count(">" * DEPTH + " a\nb\n")
        self.assertEqual(found[tree.Paragraph], 1)
        self.assertEqual(found[tree.Text], 2)

    def test_one_line_closes_them_all(self):
        nodes = self._nodes(">" * DEPTH + " a\n\n# b\n")
        self.assertIs(type(nodes[-2]), tree.Heading)
        self.assertEqual((nodes[-2].line, nodes[-2].column), (3, 1))


class DeepListItems(DeepInput):
    """List items inside list items, and inside block quotes."""

    def test_ordered_items(self):
        found = self._count("1. " * DEPTH + "a\n")
        self.assertEqual(found[tree.ListItem], DEPTH)
        self.assertEqual(found[tree.List], DEPTH)

    def test_bullet_items(self):
        found = self._count("+ " * DEPTH + "a\n")
        self.assertEqual(found[tree.ListItem], DEPTH)

    def test_items_and_block_quotes_in_turn(self):
        found = self._count("> 1. " * (DEPTH // 2) + "a\n")
        self.assertEqual(found[tree.BlockQuote], DEPTH // 2)
        self.assertEqual(found[tree.ListItem], DEPTH // 2)

    def test_one_line_closes_them_all(self):
        nodes = self._nodes("1. " * DEPTH + "a\n\n# b\n")
        self.assertIs(type(nodes[-2]), tree.Heading)
        self.assertEqual((nodes[-2].line, nodes[-2].column), (3, 1))


class DeepBrackets(DeepInput):
    """Brackets inside brackets, of which links are made or not."""

    def test_openers_that_nothing_closes(self):
        found = self._count("[" * DEPTH + "a")
        self.assertEqual(found[tree.Link], 0)

    def test_closers_that_nothing_opened(self):
        found = self._count("a" + "]" * DEPTH)
        self.assertEqual(found[tree.Link], 0)

    def test_pairs_that_make_nothing(self):
        found = self._count("[" * DEPTH + "a" + "]" * DEPTH)
        self.assertEqual(found[tree.Link], 0)

    def test_links_inside_links_give_the_innermost(self):
        found = self._count("[" * DEPTH + "a" + "](u)" * DEPTH)
        self.assertEqual(found[tree.Link], 1)

    def test_a_reference_link_inside_brackets(self):
        text = "[" * DEPTH + "a" + "]" * DEPTH + "\n\n[a]: /u\n"
        self.assertEqual(self._count(text)[tree.Link], 1)

    def test_brackets_inside_nested_block_quotes(self):
        text = ">" * DEPTH + " " + "[" * DEPTH + "a" + "](u)" * DEPTH
        found = self._count(text)
        self.assertEqual(found[tree.BlockQuote], DEPTH)
        self.assertEqual(found[tree.Link], 1)


class DeepImages(DeepInput):
    """Images inside images, and what each has as its `alt`."""

    def _images(self, text: str) -> list[tree.Image]:
        nodes = self._nodes(text)
        return [node for node in nodes if isinstance(node, tree.Image)]

    def _assert_one_string(self, images: list[tree.Image]) -> None:
        # A string for each image would take memory with the square of
        # the depth: about 300 MB here.
        self.assertEqual(len(images), DEPTH)
        self.assertEqual(len({id(image.source) for image in images}), 1)

    def test_images_inside_images(self):
        text = "![" * DEPTH + "a" + "](u)" * DEPTH
        self._assert_one_string(self._images(text))

    def test_reference_images_inside_images(self):
        text = "![" * DEPTH + "a" + "][a]" * DEPTH + "\n\n[a]: /u\n"
        self._assert_one_string(self._images(text))

    def test_the_outermost_has_everything_as_its_alternative_text(self):
        images = self._images("![" * DEPTH + "a" + "](u)" * DEPTH)
        inside = DEPTH - 1
        self.assertEqual(images[0].alt, "![" * inside + "a" + "](u)" * inside)

    def test_the_innermost_has_its_own(self):
        images = self._images("![" * DEPTH + "a" + "](u)" * DEPTH)
        self.assertEqual(images[-1].alt, "a")
        self.assertEqual(images[-1].column, 2 * DEPTH - 1)

    def test_alternative_text_over_two_lines(self):
        images = self._images("> ![" + "![" * 2 + "a\n> b" + "](u)" * 3)
        self.assertEqual(images[0].alt, "![![a\nb](u)](u)")
        self.assertEqual(images[-1].alt, "a\nb")
