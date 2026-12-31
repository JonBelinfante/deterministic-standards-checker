# python-kind: library
"""The grammar of a `module-info.java` (JLS 7.3 and 7.7).

A mixin on the declaration grammar. `parse_modular_unit(comments)`
reads the imports, then annotations, an optional `open`, `module`, a
dotted name and a body of directives. The words `module`, `open`,
`requires`, `transitive`, `exports`, `opens`, `uses`, `provides`, `to`
and `with` are identifiers everywhere else, so they are matched by
their text.

An `import module` is a newer form: it is read and skipped, and the
unit is refused as "newer" only when the rest reads, so that a broken
file is "module" and not "newer" (Java decision 020).
"""

__all__ = ["ModuleGrammar"]

from collections.abc import Callable

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_declarations import DeclarationGrammar
from javacheck.syntax.tokens import Comment
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import ImportDecl
from javacheck.syntax.tree_modules import (
    ExportsDirective,
    ModularUnit,
    ModuleDecl,
    OpensDirective,
    ProvidesDirective,
    RequiresDirective,
    UsesDirective,
)
from javacheck.syntax.tree_types import QualifiedName

_MODULE = "module"
_SEMICOLON = ";"
_COMMA = ","
_CLOSE_BRACE = "}"
_NEWER_KIND = "newer"


class ModuleGrammar(DeclarationGrammar):
    """The productions for a module declaration."""

    def parse_modular_unit(
        self, comments: tuple[Comment, ...] = ()
    ) -> ModularUnit:
        """Read every token as imports and one module declaration.

        Args:
            comments: The comments of the lexer. Each becomes a
                CommentRef at the token that follows it.

        Returns:
            The modular unit.

        Raises:
            RefusalError: With the kind "syntax" when no module
            declaration begins the file after its imports, so that the
            caller may read the file as an ordinary unit. With the kind
            "module" when one begins and does not read to the end of the
            file. With the kind "newer" when it reads and has an
            `import module`.
        """
        imports, newer = self._modular_imports()
        if not self._module_after_annotations():
            raise self.fail()
        try:
            module = self._module_declaration()
            if self.pos < len(self.tokens):
                raise self.fail()
        except RefusalError as refusal:
            # Only "syntax" can come here: the annotations were read
            # once before, and no directive holds any.
            raise RefusalError(_MODULE) from refusal
        if newer:
            raise RefusalError(_NEWER_KIND, newer[0], newer)
        return ModularUnit(
            0,
            len(self.tokens) - 1,
            tuple(imports),
            module,
            self._comment_refs(comments),
        )

    def _modular_imports(self) -> tuple[list[ImportDecl], tuple[int, ...]]:
        # Read the imports, skipping each `import module` and noting
        # its first token.
        imports: list[ImportDecl] = []
        newer: list[int] = []
        while self.at("import"):
            try:
                imports.append(self._import())
            except RefusalError as refusal:
                if refusal.kind != _NEWER_KIND or refusal.at is None:
                    raise
                newer.append(refusal.at)
                self.advance()
                self.parse_qualified_name()
                self.expect(_SEMICOLON)
        return imports, tuple(newer)

    def _module_after_annotations(self) -> bool:
        # Say whether a module declaration follows the annotations, and
        # give back the cursor.
        start = self.pos
        self.parse_annotations()
        found = self._module_ahead()
        self.pos = start
        return found

    def _module_declaration(self) -> ModuleDecl:
        start = self.pos
        annotations = self.parse_annotations()
        is_open = self.at_name("open")
        if is_open:
            self.advance()
        self.expect_name(_MODULE)
        name = self.parse_qualified_name()
        self.expect("{")
        directives: list[Node] = []
        while not self.at(_CLOSE_BRACE):
            directives.append(self._directive())
        return ModuleDecl(
            start,
            self.advance(),
            annotations,
            is_open,
            name,
            tuple(directives),
        )

    def _directive(self) -> Node:
        word = self.peek().text if self.peek().kind == "ident" else ""
        reader = _DIRECTIVES.get(word)
        if reader is None:
            raise self.fail()
        start = self.advance()
        return reader(self, start)

    def _requires(self, start: int) -> RequiresDirective:
        transitive = static = False
        while self._modifier_ahead():
            transitive = transitive or self.at_name("transitive")
            static = static or self.at("static")
            self.advance()
        name = self.parse_qualified_name()
        return RequiresDirective(
            start, self.expect(_SEMICOLON), transitive, static, name
        )

    def _modifier_ahead(self) -> bool:
        # Say whether `static` or `transitive` is a modifier, and not
        # the name of the module, which `;` or `.` after it shows.
        if self.at("static"):
            return True
        return self.at_name("transitive") and not (
            self.at(_SEMICOLON, 1) or self.at(".", 1)
        )

    def _exports(self, start: int) -> ExportsDirective:
        name, targets, last = self._with_targets("to")
        return ExportsDirective(start, last, name, targets)

    def _opens(self, start: int) -> OpensDirective:
        name, targets, last = self._with_targets("to")
        return OpensDirective(start, last, name, targets)

    def _with_targets(
        self, word: str
    ) -> tuple[QualifiedName, tuple[QualifiedName, ...], int]:
        # Read a name, then optionally `word` and a list of names, and
        # `;`. A `to` or `with` list has at least one name.
        name = self.parse_qualified_name()
        targets = ()
        if self.at_name(word):
            self.advance()
            targets = self._name_list()
        return name, targets, self.expect(_SEMICOLON)

    def _name_list(self) -> tuple[QualifiedName, ...]:
        names = [self.parse_qualified_name()]
        while self.at(_COMMA):
            self.advance()
            names.append(self.parse_qualified_name())
        return tuple(names)

    def _uses(self, start: int) -> UsesDirective:
        name = self.parse_qualified_name()
        return UsesDirective(start, self.expect(_SEMICOLON), name)

    def _provides(self, start: int) -> ProvidesDirective:
        name = self.parse_qualified_name()
        self.expect_name("with")
        providers = self._name_list()
        return ProvidesDirective(
            start, self.expect(_SEMICOLON), name, providers
        )


_DIRECTIVES: dict[str, Callable[[ModuleGrammar, int], Node]] = {
    "requires": ModuleGrammar._requires,
    "exports": ModuleGrammar._exports,
    "opens": ModuleGrammar._opens,
    "uses": ModuleGrammar._uses,
    "provides": ModuleGrammar._provides,
}
