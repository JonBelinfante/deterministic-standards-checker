# python-kind: test
"""Whether a simple name is a JDK name, by each route."""

import unittest

from javacheck import jdk
from javacheck.syntax import tree


def build(
    imports=(), declared=(), parameters=(), static_imports=(), wildcards=()
):
    """A unit and token texts: every identifier is its own token.

    Args:
        imports: The imports.
        declared: The declared.
        parameters: The parameters.
        static_imports: The static imports.
        wildcards: The wildcards.

    Returns:
        The result.
    """
    texts = []

    def token(text):
        texts.append(text)
        return len(texts) - 1

    def name(dotted):
        return tree.QualifiedName(
            0, 0, tuple(token(part) for part in dotted.split("."))
        )

    decls = []
    for dotted in imports:
        decls.append(tree.ImportDecl(0, 0, False, name(dotted), False))
    for dotted in static_imports:
        decls.append(tree.ImportDecl(0, 0, True, name(dotted), False))
    for dotted in wildcards:
        decls.append(tree.ImportDecl(0, 0, False, name(dotted), True))
    types = []
    for simple in declared:
        types.append(
            tree.ClassDecl(
                0,
                0,
                None,
                token(simple),
                tuple(
                    tree.TypeParameter(0, 0, (), token(part), ())
                    for part in parameters
                ),
                (),
                None,
                (),
                (),
            )
        )
    unit = tree.CompilationUnit(0, 0, None, tuple(decls), tuple(types), ())
    return jdk.JdkNames(unit, texts)


# imports, declared, name, package, expected
ROUTES = [
    (["java.util.List"], [], "List", "java.util", True),
    (["java.util.List"], [], "List", "java.io", False),
    ([], [], "List", "java.util", False),
    ([], [], "Thread", "java.lang", True),
    ([], [], "Exception", "java.lang", True),
    (["java.lang.Thread"], [], "Thread", "java.lang", True),
    (["com.example.Thread"], [], "Thread", "java.lang", False),
    (["java.util.Date", "java.sql.Date"], [], "Date", "java.util", True),
    (["java.util.Date", "java.sql.Date"], [], "Date", "java.sql", False),
    (["java.util.List"], ["List"], "List", "java.util", False),
    ([], ["Thread"], "Thread", "java.lang", False),
    ([], ["Thread"], "Runnable", "java.lang", True),
    (["java.io.Reader"], [], "Writer", "java.io", False),
]


class TheRoutes(unittest.TestCase):
    def test_each_route_and_each_shadow(self):
        for imports, declared, name, package, expected in ROUTES:
            with self.subTest(
                imports=imports, declared=declared, name=name, package=package
            ):
                names = build(imports, declared)
                self.assertIs(names.is_jdk_name(name, package), expected)

    def test_a_static_import_and_a_wildcard_import_are_not_an_import_by_name(
        self,
    ):
        names = build(
            static_imports=["java.util.Collections.List"],
            wildcards=["java.util"],
        )
        self.assertFalse(names.is_jdk_name("List", "java.util"))
        self.assertTrue(names.is_jdk_name("Thread", "java.lang"))

    def test_a_static_import_does_not_shadow_a_java_lang_name(self):
        names = build(static_imports=["com.example.Util.Thread"])
        self.assertTrue(names.is_jdk_name("Thread", "java.lang"))

    def test_a_type_parameter_of_the_same_name_shadows(self):
        names = build(declared=["Box"], parameters=["Exception"])
        self.assertFalse(names.is_jdk_name("Exception", "java.lang"))
        self.assertTrue(names.is_declared("Exception"))
        self.assertTrue(names.is_declared("Box"))
        self.assertFalse(names.is_declared("Thread"))

    def test_an_empty_file_declares_nothing(self):
        names = jdk.JdkNames(tree.CompilationUnit(0, -1, None, (), (), ()), [])
        self.assertTrue(names.is_jdk_name("String", jdk.JAVA_LANG))
        self.assertFalse(names.is_jdk_name("List", "java.util"))


# parts, package, expected
QUALIFIED = [
    (("java", "util", "List"), "java.util", True),
    (("java", "util", "List"), "java.io", False),
    (("java", "lang", "Thread"), "java.lang", True),
    (("java", "util", "concurrent", "Future"), "java.util", False),
    (("java", "util", "concurrent", "Future"), "java.util.concurrent", True),
    (("List",), "java.util", False),
    ((), "java.util", False),
    (("com", "example", "List"), "java.util", False),
]


class TheQualifiedName(unittest.TestCase):
    def test_a_name_written_in_full(self):
        for parts, package, expected in QUALIFIED:
            with self.subTest(parts=parts, package=package):
                self.assertIs(
                    jdk.is_qualified_jdk_name(parts, package), expected
                )
