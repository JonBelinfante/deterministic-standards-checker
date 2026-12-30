# python-kind: test
"""The same facts on every interpreter (AC1, AC24).

For each authored fixture the tokens, the comments and the tree are
written out as canonical text, field by field, and the SHA-256 of that
text is pinned. Nothing in the text depends on the interpreter: no
`hash`, no set order and no `repr` of an object.
"""

import dataclasses
import hashlib
from operator import attrgetter
import sys
import unittest

from javacheck.syntax.parse import parse
from javacheck.syntax.tree_base import Node
from tests.test_syntax_fixtures import FIXTURES

DIGESTS = {
    "empty": (
        "1844ba1748f8636fcccf944991862ff593ceaf471d6d818c5c68065c5142b0cc"
    ),
    "package-and-imports": (
        "e34d9ccc84703254d1a4d55b8846cc04bf4c95dff02a85d6278931378d5fd701"
    ),
    "generics": (
        "5cc2a8faa9a95f530248de492d5c9a5f229d8c49322f2b49889743e2e9a69069"
    ),
    "statements": (
        "24aa68ff173a1fd8763d53baa29edbf3d721ab7db60df8bd50c09027817545b3"
    ),
    "switches": (
        "0c4084126261293bbca25324f6515e7a7e393cd7c0eacdf81c7a771bb3082ff6"
    ),
    "types": (
        "bc352126d918843776c081ba4f83164f321f4560b5bcfa18a6b7cb20a086d501"
    ),
    "expressions": (
        "1dec8c027ac4f4353766c56efea64829205c0685b7faa3347e09f725b4125112"
    ),
    "comments-and-escapes": (
        "7d7563caa1c4e2593c4b04a6e14e6de6ccf0b98c59d37384993d77da57c68a74"
    ),
    "line-ends-crlf": (
        "a269450732966e8d181168abe53dcc22774ceddf29ab39bccb4bef825466f24f"
    ),
    "line-ends-cr": (
        "b5adc4dd1a5f4dc19a87c302a850c55ad7ff6abdde5859267cc1ef7d9d10e03f"
    ),
    "annotations": (
        "4ba3de877213e4d5087d18b441aa882dc8117d61750a349c080a906e7079408d"
    ),
}


def scalar(value):
    """A plain field as text that is the same on every interpreter.

    Args:
        value: None, a bool, a number or a string.

    Returns:
        The value as text; a string also tells its length.
    """
    if value is None or isinstance(value, (bool, int)):
        return str(value)
    return "s" + str(len(value)) + ":" + value


def tree_lines(root):
    """The tree as lines, by a loop: a node, its fields, each tuple.

    Args:
        root: The root node of the tree.

    Returns:
        The lines of text, one for each node, tuple and field.
    """
    lines, pending = [], [("", root, 0)]
    while pending:
        label, value, depth = pending.pop()
        pad = " " * depth + label
        if isinstance(value, Node):
            lines.append(f"{pad}{type(value).__name__}")
            names = [field.name for field in dataclasses.fields(value)]
            pending.extend(
                (f"{name}=", attrgetter(name)(value), depth + 1)
                for name in reversed(names)
            )
        elif isinstance(value, tuple):
            lines.append(f"{pad}[{len(value)}]")
            pending.extend(("", item, depth + 1) for item in reversed(value))
        else:
            lines.append(f"{pad}{scalar(value)}")
    return lines


def canonical(data):
    """Tokens, comments and tree of a file as text.

    Args:
        data: The bytes of the file.

    Returns:
        The state, tokens, comments and tree, one fact on each line.
    """
    result = parse(data)
    lines = [
        f"state={result.state} profile={scalar(result.profile)} "
        f"error={scalar(result.error and result.error.kind)}"
    ]
    lines += [
        f"T {token.kind} {scalar(token.text)} {token.start} "
        f"{token.end} {token.adjacent}"
        for token in result.tokens
    ]
    lines += [
        f"C {comment.kind} {scalar(comment.text)} {comment.start} "
        f"{comment.end}"
        for comment in result.comments
    ]
    if result.unit is not None:
        lines += tree_lines(result.unit)
    return "\n".join(lines) + "\n"


def digest(data):
    """Hash the canonical text of a file.

    Args:
        data: The bytes of the file.

    Returns:
        The SHA-256 of the canonical text, in hexadecimal.
    """
    return hashlib.sha256(canonical(data).encode("utf-8")).hexdigest()


class Digest(unittest.TestCase):
    def test_each_fixture_has_its_pinned_digest(self):
        self.assertEqual(set(DIGESTS), set(FIXTURES))
        for name, text in FIXTURES.items():
            with self.subTest(name=name, python=sys.version_info[:2]):
                self.assertEqual(digest(text.encode("utf-8")), DIGESTS[name])

    def test_the_text_is_the_same_twice(self):
        for name, text in FIXTURES.items():
            with self.subTest(name=name):
                self.assertEqual(
                    canonical(text.encode("utf-8")),
                    canonical(text.encode("utf-8")),
                )

    def test_the_fixtures_differ_from_each_other(self):
        self.assertEqual(len(set(DIGESTS.values())), len(DIGESTS))

    def test_a_change_of_a_token_or_a_position_changes_the_digest(self):
        text = FIXTURES["statements"]
        base = digest(text.encode())
        self.assertNotEqual(
            base, digest(text.replace("n > 0", "n < 0").encode())
        )
        self.assertNotEqual(
            base, digest(text.replace("int a", "int  a").encode())
        )
        self.assertNotEqual(
            base, digest(text.replace("catch", "catch /* c */").encode())
        )

    def test_the_text_holds_a_node_for_every_kind_of_a_fixture(self):
        lines = canonical(FIXTURES["types"].encode()).split("\n")
        for kind in (
            "InterfaceDecl",
            "RecordDecl",
            "ClassDecl",
            "EnumDecl",
            "AnnotationTypeDecl",
            "CompactConstructorDecl",
        ):
            with self.subTest(kind=kind):
                self.assertTrue(any(line.strip() == kind for line in lines))

    def test_a_deep_tree_is_written_without_recursion(self):
        depth = 2000
        data = ("class A { int x = " + "-" * depth + "1; }").encode()
        self.assertEqual(parse(data).state, "parsed")
        self.assertGreater(canonical(data).count("PrefixExpression"), 0)
