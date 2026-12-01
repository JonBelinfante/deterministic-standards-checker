# python-kind: test
import unittest

from pythoncheck import names


class TheCaseStyles(unittest.TestCase):
    def _check(self, function, good, bad):
        for name in good:
            with self.subTest(name=name, good=True):
                self.assertTrue(function(name))
        for name in bad:
            with self.subTest(name=name, good=False):
                self.assertFalse(function(name))

    def test_snake_case(self):
        self._check(
            names.is_snake,
            ["x", "name", "file_name", "x1", "a_b_c", "_private", "class_",
             "_", "_x_", "path2", "a1_b2"],
            ["Name", "fileName", "FILE", "__x", "x__y", "1x", "", "x-y",
             "_1", "a__", "É", "x y"],
        )

    def test_upper_case(self):
        self._check(
            names.is_upper,
            ["X", "MAX_SIZE", "A1", "_HIDDEN", "SHA_256", "KEY_"],
            ["max_size", "Max", "MAX__SIZE", "1X", "", "_", "MAX-SIZE"],
        )

    def test_pascal_case(self):
        self._check(
            names.is_pascal,
            ["Name", "HttpServer", "HTTPServer", "T", "_Hidden", "A1",
             "URL"],
            ["name", "http_server", "Http_Server", "", "_", "1Name",
             "__Name", "Né"],
        )


class TheKindsOfName(unittest.TestCase):
    def test_dunder(self):
        for name in ("__init__", "__all__", "__x__"):
            self.assertTrue(names.is_dunder(name), name)
        for name in ("__", "____", "__x", "x__", "_x_", "init"):
            self.assertFalse(names.is_dunder(name), name)

    def test_private(self):
        self.assertTrue(names.is_private("_x"))
        self.assertTrue(names.is_private("_"))
        for name in ("x", "__x", "__x__", "x_"):
            self.assertFalse(names.is_private(name), name)

    def test_mangled(self):
        for name in ("__secret", "__a__b", "__x"):
            self.assertTrue(names.is_mangled(name), name)
        for name in ("__init__", "_secret", "secret", "__all__"):
            self.assertFalse(names.is_mangled(name), name)

    def test_a_builtin_name_is_found(self):
        for name in ("list", "id", "type", "input", "print",
                     "PythonFinalizationError"):
            self.assertTrue(names.shadows_builtin(name), name)
        for name in ("items", "ident", "kind", "List"):
            self.assertFalse(names.shadows_builtin(name), name)
