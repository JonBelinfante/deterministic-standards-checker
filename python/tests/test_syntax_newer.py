# python-kind: test
from pathlib import Path
import sys
import sysconfig
import unittest

from pythoncheck.syntax import newer, tokens

DEFAULT = "type-parameter default"
TEMPLATE = "template string"
EXCEPT = "except without brackets"


def _forms(text):
    return [(item.line, item.column, item.form) for item in _scan(text)]


def _read(path):
    # Read a file as text, or give None when it cannot be read.
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def _scan(text):
    return newer.find(tokens.tokenise(text).tokens)


class TheTypeParameterDefaults(unittest.TestCase):
    def test_a_default_on_a_def_a_class_and_a_type_is_found(self):
        for text in (
            "def f[T=int](x: T) -> T:\n    return x\n",
            "class C[T=int]:\n    pass\n",
            "type X[T=int] = list[T]\n",
            "def f[T: int = int](x: T): pass\n",
            "def f[T: (int, str) = int](x: T): pass\n",
            "def f[**P = [int, str]](x): pass\n",
        ):
            with self.subTest(text=text):
                self.assertEqual(_forms(text), [(1, 0, DEFAULT)])

    def test_type_parameters_without_a_default_are_not_found(self):
        for text in (
            "def f[T](x: T) -> T:\n    return x\n",
            "def f[T: (int, str)](x: T): pass\n",
            "class C[T: int, *Ts]:\n    pass\n",
            "type X[T] = list[T]\n",
        ):
            with self.subTest(text=text):
                self.assertEqual(_forms(text), [])

    def test_an_ordinary_default_is_not_found(self):
        self.assertEqual(
            _forms("def f(x=1, y=[1, 2]) -> None:\n    pass\n"), []
        )

    def test_an_assignment_to_a_subscript_is_not_found(self):
        text = "d = {}\nd[a] = 1\nclass K(Base[T], metaclass=M): pass\n"
        self.assertEqual(_forms(text), [])

    def test_type_used_as_a_name_is_not_found(self):
        self.assertEqual(_forms("x = type\ny = type(z)[0]\n"), [])
        self.assertEqual(_forms("print(type X[T=int])\n"), [])

    def test_type_after_a_semicolon_starts_a_statement(self):
        self.assertEqual(_forms("a = 1; type X[T=int] = T\n"),
                         [(1, 7, DEFAULT)])


class TheTemplateStrings(unittest.TestCase):
    def test_a_template_string_is_found_with_any_prefix(self):
        for prefix in ("t", "T", "tr", "rt", "Tr", "rT"):
            with self.subTest(prefix=prefix):
                self.assertEqual(_forms(f'x = {prefix}"hello {{name}}"\n'),
                                 [(1, 4, TEMPLATE)])

    def test_a_template_string_at_the_start_of_a_line_is_found(self):
        self.assertEqual(_forms('t"hello {name}"\n'), [(1, 0, TEMPLATE)])

    def test_a_name_called_t_is_not_found(self):
        self.assertEqual(_forms("t = 1\nx = t\nprint(t)\n"), [])

    def test_a_name_and_a_string_with_a_space_between_are_not_found(self):
        self.assertEqual(_forms('t = 1\nx = t "a"\n'), [])

    def test_the_older_prefixes_are_not_found(self):
        self.assertEqual(_forms('x = f"a{b}"\ny = rb"c"\nz = u"d"\n'), [])


class TheExceptWithoutBrackets(unittest.TestCase):
    def test_a_list_without_brackets_is_found(self):
        text = "try:\n    pass\nexcept A, B:\n    pass\n"
        self.assertEqual(_forms(text), [(3, 0, EXCEPT)])

    def test_an_except_star_list_without_brackets_is_found(self):
        text = "try:\n    pass\nexcept* A, B:\n    pass\n"
        self.assertEqual(_forms(text), [(3, 0, EXCEPT)])

    def test_a_list_with_brackets_is_not_found(self):
        text = "try:\n    pass\nexcept (A, B):\n    pass\n"
        self.assertEqual(_forms(text), [])

    def test_the_ordinary_forms_are_not_found(self):
        for clause in ("except A as e:", "except f(a, b):", "except A:",
                       "except:", "except (A, B) as e:"):
            with self.subTest(clause=clause):
                text = f"try:\n    pass\n{clause}\n    pass\n"
                self.assertEqual(_forms(text), [])

    def test_the_word_in_a_string_or_a_comment_is_not_found(self):
        text = 'x = "except A, B:"\ny = "def f[T=int]()"\n# except A, B:\n'
        self.assertEqual(_forms(text), [])


class TheWholeFile(unittest.TestCase):
    def test_two_forms_are_found_in_order(self):
        text = "def f[T=int](): pass\nt'x'\n"
        self.assertEqual(_forms(text), [(1, 0, DEFAULT), (2, 0, TEMPLATE)])

    def test_a_file_that_cannot_be_split_has_no_forms(self):
        self.assertEqual(_scan("def f(:\n"), ())
        self.assertEqual(_scan("x = (1,\nt'x'\n"), ())

    def test_a_file_with_no_tokens_has_no_forms(self):
        self.assertEqual(newer.find(()), ())

    def test_the_forms_are_the_three_of_the_decision(self):
        self.assertEqual(newer.FORMS, (DEFAULT, TEMPLATE, EXCEPT))


class TheStandardLibrary(unittest.TestCase):
    SKIPPED = frozenset({"site-packages", "test", "tests", "lib2to3"})
    # Python 3.14's own library uses the new syntax in three files.
    ON_3_14 = frozenset(
        {"annotationlib.py", "site.py", "string/templatelib.py"}
    )

    def hits(self):
        root = Path(sysconfig.get_paths()["stdlib"])
        found = set()
        for path in sorted(root.rglob("*.py")):
            if self.SKIPPED & set(path.parts):
                continue
            text = _read(path)
            if text is not None and _scan(text):
                found.add(path.relative_to(root).as_posix())
        return found

    def test_the_library_of_this_python_has_only_the_known_files(self):
        expected = self.ON_3_14 if sys.version_info >= (3, 14) else set()
        self.assertEqual(self.hits(), expected)

    def test_the_checker_itself_has_none(self):
        root = Path(__file__).resolve().parent.parent
        for folder in ("pythoncheck", "tests", "tools"):
            for path in sorted((root / folder).rglob("*.py")):
                with self.subTest(path=path.name):
                    text = path.read_text(encoding="utf-8")
                    self.assertEqual(_scan(text), ())


def _token(kind, text, column=0, line=1):
    return tokens.Token(kind, text, (line, column), (line, column + len(text)))


class TheEdges(unittest.TestCase):
    """Token lists that the tokenizer of this Python may not give."""

    def test_a_template_token_of_python_3_14_is_found_on_any_python(self):
        found = newer.find((_token("TSTRING_START", 't"'),))
        self.assertEqual([item.form for item in found], [TEMPLATE])

    def test_an_except_with_no_colon_before_the_line_ends_is_not_found(self):
        self.assertEqual(_forms("try:\n    pass\nexcept A\n"), [])

    def test_an_except_at_the_end_of_the_tokens_is_not_found(self):
        self.assertEqual(newer.find((_token("NAME", "except"),
                                     _token("NAME", "A", 7))), ())

    def test_a_def_at_the_end_of_the_tokens_is_not_found(self):
        self.assertEqual(newer.find((_token("NAME", "def"),
                                     _token("NAME", "f", 4))), ())

    def test_type_parameters_that_are_never_closed_are_not_found(self):
        found = newer.find((_token("NAME", "def"), _token("NAME", "f", 4),
                            _token("OP", "[", 5), _token("NAME", "T", 6)))
        self.assertEqual(found, ())
