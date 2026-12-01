# python-kind: test
"""Any bytes give a result and never an exception (S-8, seeded)."""
import random
import unittest

from pythoncheck.syntax import parse

SEED = 20261130
CASES = 10000
SNIPPETS = [
    b"def f(x):\n    return x\n", b"class C:\n    pass\n", b"x = (1,\n",
    b"if x:\n  y\n z\n", b"'''abc", b'f"{x', b"lambda: (yield)", b"\\\n",
    b"t'a'", b"except A, B:", b"def f[T=int]():", b"\x00", b"\xff", b"\r",
    b"\xef\xbb\xbf", b"# python-kind: test\n", b"@", b"0x", b"1_", b"$?",
    "é = 'ü'\n".encode(), b"async def f(): await x\n", b"match x:\n case 1:\n",
]


def _random_bytes(rnd):
    pieces = [rnd.choice(SNIPPETS) for _ in range(rnd.randrange(1, 8))]
    if rnd.random() < 0.3:
        pieces.append(
            bytes(rnd.randrange(256) for _ in range(rnd.randrange(8)))
        )
    return b"".join(pieces)


class TheRandomInput(unittest.TestCase):
    def test_any_bytes_give_a_result_and_never_an_exception(self):
        rnd = random.Random(SEED)
        for _ in range(CASES):
            data = _random_bytes(rnd)
            result = parse.parse(data)
            self.assertIsInstance(result, parse.Parsed, data)
            self.assertTrue(consistent(result), data)

    def test_the_same_bytes_always_give_the_same_result(self):
        rnd = random.Random(SEED + 1)
        for _ in range(500):
            data = _random_bytes(rnd)
            self.assertEqual(
                _shape(parse.parse(data)), _shape(parse.parse(data))
            )


def consistent(result):
    """Say whether a result is exactly one of the kinds.

    Args:
        result: The result.

    Returns:
        True when the result has a tree, an error, a newer form or bad
        bytes.
    """
    if not result.decoded.valid:
        return result.tree is None and result.error is None
    if result.newer:
        return result.module is None and result.error is None
    return result.module is not None or result.error is not None


def _shape(result):
    return (result.profile, result.error, result.newer,
            result.module is not None)
