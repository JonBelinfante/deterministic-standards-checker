# python-kind: test
"""The one entry point of the syntax module (design 4.10).

A file is UTF-8, with or without a byte order mark, and has a document,
or it is not UTF-8 and has none (Markdown decisions 005, 008 and 010).
In the tables a node is its kind and the line and column it starts at,
and its children follow it in round brackets.
"""

import codecs
import dataclasses
import random
import unittest

from markdowncheck.syntax import containers, decode, inlines, parse, tree

BOM = codecs.BOM_UTF8

_INLINES = (
    tree.Text,
    tree.CodeSpan,
    tree.Autolink,
    tree.HtmlInline,
    tree.Link,
    tree.Image,
)

_NAMES = {
    tree.Document: "doc",
    tree.Heading: "heading",
    tree.ThematicBreak: "break",
    tree.CodeBlock: "pre",
    tree.HtmlBlock: "htmlblock",
    tree.LinkDefinition: "def",
    tree.Paragraph: "p",
    tree.BlockQuote: "quote",
    tree.List: "list",
    tree.ListItem: "item",
    tree.Text: "t",
    tree.CodeSpan: "code",
    tree.Autolink: "auto",
    tree.HtmlInline: "html",
    tree.Link: "link",
    tree.Image: "img",
}


def _walk(node):
    waiting = [node]
    while waiting:
        found = waiting.pop()
        yield found
        waiting += reversed(found.children)


def _shape(document):
    # Written without recursion, as a tree can be as deep as its file.
    parts = []
    waiting = [document]
    while waiting:
        node = waiting.pop()
        if isinstance(node, str):
            parts.append(node)
            continue
        parts.append(f" {_NAMES[type(node)]} {node.line}:{node.column}")
        if node.children:
            parts.append(" (")
            waiting.append(" )")
            waiting += reversed(node.children)
    return "".join(parts).removeprefix(" ")


def _read(data):
    parsed = parse.parse(data)
    assert parsed.error is None, parsed.error
    assert parsed.document is not None
    return parsed.document


class AFileThatIsUtf8(unittest.TestCase):
    def test_it_has_its_text_a_document_and_no_error(self):
        parsed = parse.parse(b"# Title\n\nSome text.\n")
        self.assertIsNone(parsed.error)
        self.assertEqual(parsed.decoded.text, "# Title\n\nSome text.\n")
        self.assertFalse(parsed.decoded.not_utf8)
        self.assertEqual(
            _shape(parsed.document),
            "doc 1:1 ( heading 1:1 ( t 1:3 ) p 3:1 ( t 3:1 ) )",
        )

    def test_decoded_is_what_the_decoder_gives(self):
        for data in (b"", b"a\r\nb", BOM + b"a\rb", b"\xff\r"):
            with self.subTest(data=data):
                parsed = parse.parse(data)
                self.assertEqual(parsed.decoded, decode.decode(data))

    def test_an_empty_file_has_an_empty_document(self):
        self.assertEqual(_read(b""), tree.Document(1, 1))

    def test_a_file_of_blank_lines_has_an_empty_document(self):
        for data in (b"\n", b"\n\n\n", b"  \n\t\n", b"\r\n\r\n", b"   "):
            with self.subTest(data=data):
                self.assertEqual(_read(data), tree.Document(1, 1))

    def test_a_file_without_a_final_newline_is_read_whole(self):
        self.assertEqual(_read(b"a\n\n# b"), _read(b"a\n\n# b\n"))

    def test_a_null_byte_is_an_ordinary_character(self):
        document = _read(b"a\x00b\n")
        ((text,),) = [block.children for block in document.children]
        self.assertEqual(text, tree.Text(1, 1, "a\x00b"))

    def test_characters_beyond_ascii_count_one_column_each(self):
        document = _read("\u00e9\U0001f600 `x`\n".encode())
        self.assertEqual(
            _shape(document), "doc 1:1 ( p 1:1 ( t 1:1 code 1:4 ) )"
        )


class AFileWithAByteOrderMark(unittest.TestCase):
    def test_the_mark_is_noted_and_is_no_part_of_the_text(self):
        parsed = parse.parse(BOM + b"# Title\n")
        self.assertIsNone(parsed.error)
        self.assertTrue(parsed.decoded.bom)
        self.assertEqual(parsed.decoded.text, "# Title\n")

    def test_the_document_is_that_of_the_file_without_the_mark(self):
        for text in (b"# Title\n\n[a](b)\n", b"> - `x`\n", b"```sh\na\n```\n"):
            with self.subTest(text=text):
                self.assertEqual(_read(BOM + text), _read(text))

    def test_a_file_that_is_only_the_mark_has_an_empty_document(self):
        parsed = parse.parse(BOM)
        self.assertEqual(parsed.document, tree.Document(1, 1))
        self.assertTrue(parsed.decoded.bom)

    def test_only_the_first_mark_is_removed(self):
        document = _read(BOM + BOM + b"a\n")
        ((text,),) = [block.children for block in document.children]
        self.assertEqual(text, tree.Text(1, 1, "\ufeffa"))


class AFileWithCarriageReturns(unittest.TestCase):
    def test_cr_lf_gives_the_document_of_the_lf_copy(self):
        text = "# One\n\nTwo `three\nfour` [five](six)\n\n> - seven\n"
        crlf = text.replace("\n", "\r\n").encode()
        self.assertEqual(_read(crlf), _read(text.encode()))
        self.assertEqual(parse.parse(crlf).decoded.first_cr, (1, 6))

    def test_a_lone_cr_ends_no_line(self):
        parsed = parse.parse(b"one\r# two\n")
        self.assertIsNone(parsed.error)
        self.assertEqual(parsed.decoded.first_cr, (1, 4))
        document = _read(b"one\r# two\n")
        ((text,),) = [block.children for block in document.children]
        self.assertEqual(text, tree.Text(1, 1, "one\r# two"))


class AFileThatIsNotUtf8(unittest.TestCase):
    def _check(self, data, *, bom=False, first_cr=None):
        parsed = parse.parse(data)
        self.assertEqual(parsed.error, "encoding")
        self.assertIsNone(parsed.document)
        self.assertEqual(
            parsed.decoded, decode.Decoded("", bom, True, first_cr)
        )

    def test_a_byte_that_starts_no_character(self):
        self._check(b"# Title\n\xff\n")

    def test_a_character_cut_short(self):
        self._check(b"# Title\n\xe2\x82")

    def test_an_encoded_surrogate(self):
        self._check(b"\xed\xa0\x80")

    def test_an_overlong_form(self):
        self._check(b"\xc0\xaf")

    def test_utf16(self):
        self._check("# Title\n".encode("utf-16"))

    def test_after_a_byte_order_mark(self):
        self._check(BOM + b"\xff", bom=True)

    def test_with_a_carriage_return(self):
        self._check(b"a\nb\r\n\xff", first_cr=(2, 2))

    def test_one_bad_byte_at_the_end_of_a_long_file(self):
        self._check(b"word\n" * 5000 + b"\x80")

    def test_the_error_has_one_name(self):
        self.assertEqual(parse.parse(b"\xff").error, parse.ENCODING)


class TheInlinesAreRead(unittest.TestCase):
    ROWS = (
        ("`a`", "doc 1:1 ( p 1:1 ( code 1:1 ) )"),
        ("## a <https://x.y>", "doc 1:1 ( heading 1:1 ( t 1:4 auto 1:6 ) )"),
        ("a <b>\n---", "doc 1:1 ( heading 1:1 ( t 1:1 html 1:3 ) )"),
        ("#", "doc 1:1 ( heading 1:1 )"),
        ("## ##", "doc 1:1 ( heading 1:1 )"),
        ("> `a`", "doc 1:1 ( quote 1:1 ( p 1:3 ( code 1:3 ) ) )"),
        ("- `a`", "doc 1:1 ( list 1:1 ( item 1:1 ( p 1:3 ( code 1:3 ) ) ) )"),
        (
            "1. > # ![a](b)",
            "doc 1:1 ( list 1:1 ( item 1:1 ( quote 1:4 ( heading 1:6 "
            "( img 1:8 ( t 1:10 ) ) ) ) ) )",
        ),
        (
            "> a\n\n- b\n- `c`\n\nd",
            "doc 1:1 ( quote 1:1 ( p 1:3 ( t 1:3 ) ) list 3:1 ( item 3:1 "
            "( p 3:3 ( t 3:3 ) ) item 4:1 ( p 4:3 ( code 4:3 ) ) ) "
            "p 6:1 ( t 6:1 ) )",
        ),
        (
            "> one `two\nthree` four",
            "doc 1:1 ( quote 1:1 ( p 1:3 ( t 1:3 code 1:7 t 2:7 ) ) )",
        ),
    )

    def test_in_every_paragraph_and_heading_wherever_it_stands(self):
        for text, expected in self.ROWS:
            with self.subTest(text=text):
                self.assertEqual(_shape(_read(text.encode())), expected)


class TheBlocksWithoutInlines(unittest.TestCase):
    ROWS = (
        ("```\n`a` [b](c)\n```", "doc 1:1 ( pre 1:1 )"),
        ("    `a` [b](c)", "doc 1:1 ( pre 1:5 )"),
        ("<div>\n`a` [b](c)\n</div>", "doc 1:1 ( htmlblock 1:1 )"),
        ("***", "doc 1:1 ( break 1:1 )"),
        ("[a]: /u", "doc 1:1 ( def 1:1 )"),
        ("-", "doc 1:1 ( list 1:1 ( item 1:1 ) )"),
        (">", "doc 1:1 ( quote 1:1 )"),
    )

    def test_they_are_given_no_children(self):
        for text, expected in self.ROWS:
            with self.subTest(text=text):
                self.assertEqual(_shape(_read(text.encode())), expected)


class ReferenceLinks(unittest.TestCase):
    def _links(self, text):
        return [
            (node.line, node.column, node.form)
            for node in _walk(_read(text.encode()))
            if isinstance(node, tree.Link | tree.Image)
        ]

    def test_the_definition_can_come_after_the_link(self):
        self.assertEqual(self._links("[a]\n\n[a]: /u"), [(1, 1, "reference")])

    def test_the_definition_can_stand_in_another_container(self):
        text = "- x ![b][A]\n\n> 1. [a]: /u"
        self.assertEqual(self._links(text), [(1, 5, "reference")])

    def test_a_heading_uses_the_definitions_too(self):
        self.assertEqual(self._links("# [a]\n[a]: /u"), [(1, 3, "reference")])

    def test_without_a_definition_there_is_no_link(self):
        self.assertEqual(self._links("[a]\n\n[b]: /u"), [])

    def test_a_definition_in_code_is_none(self):
        self.assertEqual(self._links("[a]\n\n```\n[a]: /u\n```"), [])

    def test_the_definitions_of_one_file_do_not_reach_the_next(self):
        self.assertEqual(self._links("[a]\n\n[a]: /u"), [(1, 1, "reference")])
        self.assertEqual(self._links("[a]"), [])


class TheTreeIsTheBlocksWithTheirInlines(unittest.TestCase):
    TEXTS = (
        "# A *title*\n\nSome `code` and [a link](u).\n",
        "> # [x]\n>\n> - one\n> - two ![i](j)\n>   1. three <b>\n\n[x]: /u\n",
        "Setext\n===\n\n```sh\nls\n```\n\n    code\n\n<div>\n</div>\n\n---\n",
        "+ a\n\n  b `c\n  d` e\n+ f\nlazy <https://g.h>\n",
    )

    def test_each_block_is_unchanged_but_for_its_inlines(self):
        for text in self.TEXTS:
            with self.subTest(text=text):
                before = containers.parse(text)
                after = _blocks(_read(text.encode()))
                self.assertEqual(
                    [_own(node) for node in after],
                    [_own(node) for node in _walk(before)],
                )
                self.assertEqual(
                    _given(after), _expected(after, inlines.labels_of(before))
                )


def _blocks(document):
    return [
        node for node in _walk(document) if not isinstance(node, _INLINES)
    ]


def _own(node):
    return type(node), node.__dict__ | {"children": ()}


def _with_text(blocks):
    return [
        node
        for node in blocks
        if isinstance(node, tree.Paragraph | tree.Heading)
    ]


def _given(blocks):
    return [node.children for node in _with_text(blocks)]


def _expected(blocks, defined):
    return [
        inlines.parse(node.lines, defined) for node in _with_text(blocks)
    ]


class TheResultIsFixed(unittest.TestCase):
    def test_it_cannot_be_changed(self):
        parsed = parse.parse(b"a")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            parsed.decoded = None
        with self.assertRaises(dataclasses.FrozenInstanceError):
            parsed.document = None
        with self.assertRaises(dataclasses.FrozenInstanceError):
            parsed.error = None

    def test_the_same_bytes_give_the_same_result(self):
        data = b"# a\n\n> - [b]\n\n[b]: /c\n"
        self.assertEqual(parse.parse(data), parse.parse(data))


class NothingRecursesOverTheDepth(unittest.TestCase):
    DEPTH = 10_000

    def _depth(self, text):
        depth = 0
        waiting = [(_read(text.encode()), 1)]
        while waiting:
            node, level = waiting.pop()
            depth = max(depth, level)
            waiting += [(child, level + 1) for child in node.children]
        return depth

    def test_nested_block_quotes(self):
        text = ">" * self.DEPTH + " [a](b)\n"
        # The document, quotes, paragraph, link and the link's text.
        self.assertEqual(self._depth(text), self.DEPTH + 4)

    def test_nested_list_items(self):
        text = "1. " * self.DEPTH + "[a](b)\n"
        # Each item stands in a list of its own.
        self.assertEqual(self._depth(text), 2 * self.DEPTH + 4)

    def test_a_heading_inside_nested_block_quotes(self):
        text = ">" * self.DEPTH + " # `a`\n"
        self.assertEqual(self._depth(text), self.DEPTH + 3)

    def test_nested_brackets_that_make_nothing(self):
        text = "[" * self.DEPTH + "a" + "]" * self.DEPTH
        self.assertEqual(self._depth(text), 3)

    def test_nested_images(self):
        # Fewer than the others, because of an open defect: each image
        # holds a copy of everything inside it as its alternative text,
        # so 10,000 levels take about 300 MB.
        depth = 2_000
        text = "![" * depth + "a" + "](u)" * depth
        self.assertEqual(self._depth(text), depth + 3)


class NoBytesMakeItRaise(unittest.TestCase):
    PIECES = (
        b"\n", b"\n\n", b"\r", b"\r\n", b" ", b"    ", b"\t", b"\x00",
        b"\xff",
        b"\xe2\x82", BOM, "\u00e9".encode(), b"a", b"#", b"## ", b"> ", b"- ",
        b"1. ", b"* ", b"---", b"===", b"```", b"~~~", b"`", b"<", b">",
        b"<!--", b"-->", b"<div>", b"</div>", b"<https://a.b>", b"[", b"]",
        b"![", b"(",
        b")", b"[a]", b"[a]:", b" /u", b'"', b"\\",
    )

    def test_seeded_random_input_gives_a_document_or_the_error(self):
        chooser = random.Random(20261217)
        for _ in range(2_000):
            data = b"".join(
                chooser.choices(self.PIECES, k=chooser.randint(0, 25))
            )
            parsed = parse.parse(data)
            found = (parsed.error, type(parsed.document))
            if parsed.decoded.not_utf8:
                expected = ("encoding", type(None))
            else:
                expected = (None, tree.Document)
            self.assertEqual(found, expected, data)
