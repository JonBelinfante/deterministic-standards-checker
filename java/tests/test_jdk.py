# python-kind: test
"""Whether a simple name is a JDK name, by each route."""

import unittest

from javacheck import jdk
from javacheck.syntax import tree_decls, tree_types


class _Tokens:
    """Makes the nodes of a unit, each identifier its own token.

    Attributes:
        texts: The text of each token, in the order made.
    """

    def __init__(self):
        self.texts = []

    def token(self, text):
        """Make a token.

        Args:
            text: The text of the token.

        Returns:
            The index of the token.
        """
        self.texts.append(text)
        return len(self.texts) - 1

    def name(self, dotted):
        """Make a qualified name, one token for each part.

        Args:
            dotted: The name, with its parts divided by dots.

        Returns:
            The qualified name node.
        """
        return tree_types.QualifiedName(
            0, 0, tuple(self.token(part) for part in dotted.split("."))
        )

    def import_of(self, dotted, static, wildcard):
        """Make an import declaration.

        Args:
            dotted: The dotted name imported.
            static: Whether it is `import static`.
            wildcard: Whether it ends in `.*`.

        Returns:
            The import node.
        """
        return tree_decls.ImportDecl(0, 0, static, self.name(dotted), wildcard)

    def class_of(self, simple, parameters):
        """Make a class with type parameters.

        Args:
            simple: The simple name of the class.
            parameters: The names of its type parameters.

        Returns:
            The class node.
        """
        return tree_decls.ClassDecl(
            0,
            0,
            None,
            self.token(simple),
            tuple(
                tree_types.TypeParameter(0, 0, (), self.token(part), ())
                for part in parameters
            ),
            (),
            None,
            (),
            (),
        )


def build(
    imports=(), declared=(), parameters=(), static_imports=(), wildcards=()
):
    """Build a unit of imports and classes, and the names over it.

    Every identifier is its own token, numbered in the order it is made.

    Args:
        imports: Dotted names imported by name.
        declared: Simple names of classes the file declares.
        parameters: Names of the type parameters of each declared class.
        static_imports: Dotted names imported with `import static`.
        wildcards: Dotted names imported with `.*`.

    Returns:
        The JDK names of the unit, over the tokens it made.
    """
    made = _Tokens()
    decls = (
        [made.import_of(dotted, False, False) for dotted in imports]
        + [made.import_of(dotted, True, False) for dotted in static_imports]
        + [made.import_of(dotted, False, True) for dotted in wildcards]
    )
    types = [made.class_of(simple, parameters) for simple in declared]
    unit = tree_decls.CompilationUnit(
        0, 0, None, tuple(decls), tuple(types), ()
    )
    return jdk.JdkNames(unit, made.texts)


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
        names = jdk.JdkNames(
            tree_decls.CompilationUnit(0, -1, None, (), (), ()), []
        )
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
