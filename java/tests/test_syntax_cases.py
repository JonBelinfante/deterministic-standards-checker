# python-kind: test
"""One accepted and one refused case for each grammar production.

Each row is the name of a production of the Java 21 syntactic grammar,
the place the snippet stands in, an accepted snippet and a refused one.
The snippets are the test author's own, written from the shape of the
grammar. Declarations that differ only by an annotation on the type (the
"Unann" forms) share the row of their annotated form. The rows are in
two modules, by topic, and are joined here in their order.
"""

__all__ = ["ROWS", "WRAPS"]

from tests.test_syntax_places import WRAPS
from tests.test_syntax_rows_code import CODE_ROWS
from tests.test_syntax_rows_declarations import DECLARATION_ROWS

ROWS = DECLARATION_ROWS + CODE_ROWS
