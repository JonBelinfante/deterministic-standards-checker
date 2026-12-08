# python-kind: test
import json

from tests.fixer.helpers import InFolder
from tools.fixer import namemap, overrides

NAMED = """\
def f(n: "Node", plain, w: Unknown):
    for i, x in enumerate(parts):
        pass
    for j in range(3):
        pass
    for k in calls(n):
        pass
    for m in tree.walk():
        pass
    for r in self.records:
        pass
    for z in nothing:
        pass
    with open(n) as h:
        pass
    with lock:
        pass
    p = n.parent
    t = config.parse(n)
    v = module.Verdict()
    q = 1
    d, g = 1, 2
    return [y for y in other.lines]
"""

CLASHES = """\
def f(parsed):
    for a in x.parts:
        pass
    for b in y.parts:
        pass
    for c in parsed_lines:
        pass
    for c in other.words_:
        pass
    parsed_ = 1
    d = tree(parsed)
"""


class TheMap(InFolder):
    """Tests of the map."""

    def _draft(self, source, *options):
        self.put("a.py", source)
        self.git()
        code, out, _ = self.call(namemap.main, *options, "map.json", "a.py")
        self.assertEqual(code, 0)
        return json.loads(self.got("map.json")), out

    def test_a_name_is_suggested_from_how_it_is_bound(self):
        table, out = self._draft(NAMED)
        self.assertEqual(table["a.py"]["f"], {
            "h": "handle", "i": "index", "k": "node", "p": "parent",
            "r": "record",
            "t": "thresholds", "v": "verdict", "x": "part", "y": "line",
        })
        # A suggestion already given to another name is left.
        for taken in ("f j L", "f m L", "f n L1"):
            self.assertIn(taken, out)
        self.assertIn("a.py f w L1", out)
        self.assertIn("a.py f q L", out)

    def test_a_name_that_is_taken_or_unsure_is_left(self):
        table, out = self._draft(CLASHES)
        self.assertEqual(table["a.py"]["f"], {"a": "part"})
        for left in ("f b", "f c", "f d"):
            self.assertIn(left, out)

    def test_a_parameter_passed_by_keyword_is_left(self):
        for call in ("f(n=1)", "f(1, n=2)", "f(\n    n=1)"):
            with self.subTest(call=call):
                source = f"def f(n: Node):\n    pass\n\n\n{call}\n"
                table, out = self._draft(source, "--scope", "a.py")
                self.assertEqual(table, {})
                self.assertIn("0 mapped; 1 left", out)

    def test_a_parameter_never_passed_by_keyword_is_mapped(self):
        table, _ = self._draft("def f(n: Node):\n    pass\n\n\nf(1)\n")
        self.assertEqual(table, {"a.py": {"f": {"n": "node"}}})


RULES = """\
class One:
    id = "R-1"

    def check(self, source, _config):
        return []

    def check_command(self, node, name, args):
        yield node

    def check_tree(self, tree):
        \"\"\"Judge the tree.

        More words.
        \"\"\"

    def check_source(self, strange):
        pass

    def other(self):
        pass


class Two:
    rule_id = "R-2"
    value = compute()
    name: str = "x"

    def check(self):
        \"\"\"Done.\"\"\"


class Plain:
    value = "x"

    def check(self):
        pass


class Three:
    id = "R-3"

    def check(self, source):
        '''Judge it.'''
"""


class TheOverrides(InFolder):
    """Tests of the overrides."""

    def _draft(self, *wording):
        self.put("a.py", RULES)
        code, out, _ = self.call(overrides.main, "out.json", *wording, "a.py")
        self.assertEqual(code, 0)
        return json.loads(self.got("out.json")), out

    def test_each_method_is_worded_from_the_rule(self):
        table, out = self._draft("--summary", "Judge {rule} in {cls}.")
        entries = table["a.py"]
        self.assertEqual(entries["One.check"], {
            "summary": "Judge R-1 in One.",
            "args": {"source": "The file being judged.",
                     "_config": "The thresholds."},
            "returns": "What the rule found.",
        })
        self.assertEqual(entries["One.check_command"]["yields"],
                         "The findings.")
        self.assertEqual(entries["One.check_tree"]["summary"],
                         "Judge the tree.")
        self.assertIn("More words.", entries["One.check_tree"]["body"])
        self.assertIn("a.py One.check_source", out)

    def test_the_summaries_can_come_from_a_file(self):
        self.put("lines.json", json.dumps({"One": "x" * 70}))
        table, out = self._draft("--lines", "lines.json")
        self.assertEqual(list(table["a.py"]),
                         ["One.check_tree", "Three.check"])
        self.assertNotIn("body", table["a.py"]["Three.check"])
        self.assertIn("2 drafted; 3 left", out)

    def test_a_class_with_no_line_is_left(self):
        self.put("lines.json", "{}")
        _, out = self._draft("--lines", "lines.json")
        self.assertIn("a.py One.check\n", out)
