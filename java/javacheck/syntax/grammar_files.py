# python-kind: library
"""The grammar of a whole file: `package`, `import` and the top level.

A mixin on the member grammar: the compilation unit, `package` and
`import`. A file that is a `module` declaration is refused with the kind
"module", and a top-level method or field, which only a compact source
file has, with the kind "newer", at its first token. So is
`import module`.

`parse_type_declaration(modifiers)` belongs to `grammar_declarations`,
which composes this mixin.
"""

__all__ = ["FileGrammar"]

from bisect import bisect_left

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_members import MemberGrammar
from javacheck.syntax.tokens import Comment
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_decls import (
    CommentRef,
    CompilationUnit,
    FieldDecl,
    ImportDecl,
    MethodDecl,
    PackageDecl,
    TypeDecl,
)

_CLASS = "class"
_OPEN_BRACE = "{"
_SEMICOLON = ";"
_MODULE = "module"
_NEWER_KIND = "newer"


class FileGrammar(MemberGrammar):
    """The productions for a file, its package and its imports."""

    def parse_compilation_unit(
        self, comments: tuple[Comment, ...] = ()
    ) -> CompilationUnit:
        """Read every token as a package, imports and type declarations.

        Args:
            comments: The comments of the lexer. Each becomes a
                CommentRef at the token that follows it.

        Returns:
            The compilation unit. A lone `;` between declarations is
            read and dropped.

        Raises:
            RefusalError: The tokens are not an ordinary compilation
            unit.
        """
        package = self._package()
        imports: list[ImportDecl] = []
        types: list[TypeDecl] = []
        while self.pos < len(self.tokens):
            if self.accept(_SEMICOLON):
                continue
            if self.at("import") and not types:
                imports.append(self._import())
            else:
                types.append(self._top_level())
        return CompilationUnit(
            0,
            len(self.tokens) - 1,
            package,
            tuple(imports),
            tuple(types),
            self._comment_refs(comments),
        )

    def _comment_refs(
        self, comments: tuple[Comment, ...]
    ) -> tuple[CommentRef, ...]:
        starts = [token.start for token in self.tokens]
        found = []
        for number, comment in enumerate(comments):
            index = bisect_left(starts, comment.start)
            found.append(CommentRef(index, index, number))
        return tuple(found)

    def _package(self) -> PackageDecl | None:
        # Read `package` with the annotations before it, or leave the
        # cursor at the start.
        start = self.pos
        annotations = self.parse_annotations()
        if not self.at("package"):
            self.pos = start
            return None
        self.advance()
        name = self.parse_qualified_name()
        return PackageDecl(start, self.expect(_SEMICOLON), annotations, name)

    def _import(self) -> ImportDecl:
        first = self.advance()
        if self.at_name(_MODULE) and self.at_name(None, 1):
            raise RefusalError(_NEWER_KIND, first)
        is_static = self.accept("static") is not None
        name = self.parse_qualified_name()
        on_demand = False
        if self.at(".") and self.at("*", 1):
            self.advance()
            self.advance()
            on_demand = True
        return ImportDecl(
            first, self.expect(_SEMICOLON), is_static, name, on_demand
        )

    def _top_level(self) -> Node:
        start = self.pos
        modifiers = self.parse_declaration_modifiers()
        if self._module_ahead():
            raise RefusalError(_MODULE)
        if not self.type_declaration_ahead():
            self.pos = start
            raise self._not_a_type()
        return self.parse_type_declaration(modifiers)

    def _module_ahead(self) -> bool:
        # Say whether `module` or `open module`, a name and `{` come
        # next.
        ahead = 1 if self.at_name("open") else 0
        if not self.at_name(_MODULE, ahead):
            return False
        ahead += 1
        while self.at_name(None, ahead):
            ahead += 1
            if not self.at(".", ahead):
                return self.at(_OPEN_BRACE, ahead)
            ahead += 1
        return False

    def _not_a_type(self) -> RefusalError:
        # Make the refusal for a top level that is not a type.
        #
        # A method or a field there belongs to a compact source file,
        # which is newer than Java 21. Anything else is not Java.
        start = self.pos
        try:
            found = self.parse_member(None, _CLASS)
        except RefusalError as refusal:
            return refusal if refusal.kind != "syntax" else self.fail()
        if isinstance(found, MethodDecl):
            return RefusalError(_NEWER_KIND, start, (found.name,))
        if isinstance(found, FieldDecl):
            return RefusalError(
                _NEWER_KIND, start, (found.declarators[0].name,)
            )
        return self.fail()
