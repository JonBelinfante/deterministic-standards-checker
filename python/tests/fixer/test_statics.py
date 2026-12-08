# python-kind: test
from unittest import mock

from tests.fixer.helpers import InFolder
from tools.fixer import common, moves, statics

MOVABLE = """\
import os


@decorated
class A:
    # Why it is here.
    @staticmethod
    def _one(x):
        return x

    def use(self):
        return self._one(1) + A._one(2) + other._two

    @staticmethod
    def _three():
        \"\"\"Three   words.\"\"\"


class B:
    @staticmethod
    def _only():
        pass


def f():
    return B._only()
"""


class TheMove(InFolder):
    """Tests of the move."""

    def _move(self, source, *options):
        self.put("pkg/a.py", source)
        return self.call(statics.main, "--scope", "pkg", *options, "pkg/a.py")

    def _printed(self, source, *options):
        return self._move(source, *options)[1]

    def test_private_static_methods_become_functions(self):
        code, out = self._move(MOVABLE)[:2]
        self.assertEqual(code, 0)
        self.assertIn("3 moved; 0 left", out)
        new = self.got("pkg/a.py")
        self.assertIn("# Why it is here.\ndef _one(x):", new)
        self.assertIn("return _one(1) + _one(2)", new)
        self.assertIn("class B:\n    pass\n", new)
        self.assertIn("return _only()", new)

    def test_a_method_that_cannot_move_is_left_with_the_reason(self):
        head = "class A:\n    @staticmethod\n    def {0}():\n        pass\n"
        for name, extra, reason in (
            ("public", "", "not a private name"),
            ("__dunder", "", "not a private name"),
            ("_two", "\nclass B:\n    def _two(self):\n        pass\n",
             "two classes define it"),
            ("_has", "\n_has = 1\n", "module already has the name"),
            ("_def", "\ndef _def():\n    pass\n", "module already has"),
            ("_ref", "\nx._ref()\n", "referenced as x._ref"),
            ("_self", "\nclass B:\n    def m(self):\n        self._self()\n",
             "referenced as self._self"),
            ("_body", "\n    table = [_body]\n", "used in the class body"),
        ):
            with self.subTest(reason=reason):
                source = head.format(name) + extra
                out = self._printed(source)
                self.assertIn(reason, out)
                self.assertEqual(self.got("pkg/a.py"), source)

    def test_a_use_elsewhere_or_a_base_class_keeps_it(self):
        source = "class A:\n    @staticmethod\n    def _x():\n        pass\n"
        self.put("pkg/dist/skipped.py", "A._x()\n")
        self.put("pkg/unrelated.py", "_x = 1\n")
        self.put("base.py", "class Base:\n    def _x(self):\n        pass\n")
        out = self._printed(source, "--base", "base.py")
        self.assertIn("the base file has the name", out)
        self.put("pkg/user.py", "from a import A\nA._x()\n")
        out = self._printed(source)
        self.assertIn("used in pkg/user.py", out)

    def test_a_base_file_without_the_name_does_not_keep_it(self):
        self.put("base.py", "def other():\n    pass\n")
        out = self._printed(
            "class A:\n    @staticmethod\n    def _x():\n        pass\n",
            "--base", "base.py")
        self.assertIn("1 moved", out)

    def test_other_decorators_are_not_static(self):
        source = ("class A:\n    @staticmethod\n    @cached\n"
                  "    def _x():\n        pass\n    y = 1\n")
        out = self._printed(source)
        self.assertIn("0 moved; 0 left", out)

    def test_the_same_name_on_another_object_is_not_touched(self):
        source = MOVABLE.replace("other._two", "other._one")
        new = moves.moved_text(source, [("A", "_one")])
        self.assertIn("+ other._one", new)

    def test_a_reference_over_two_lines_is_refused(self):
        source = MOVABLE.replace("self._one(1)", "(self.\n_one)(1)")
        code, out = self._move(source)[:2]
        self.assertEqual(code, 1)
        self.assertIn("REFUSED pkg/a.py: reference over two lines", out)
        self.assertEqual(self.got("pkg/a.py"), source)

    def test_a_result_that_is_not_the_expected_tree_is_refused(self):
        with (
            mock.patch.object(moves, "_expected", return_value=""),
            self.assertRaisesRegex(common.FixerError, "tree differs"),
        ):
            moves.moved_text(MOVABLE, [("A", "_one")])
