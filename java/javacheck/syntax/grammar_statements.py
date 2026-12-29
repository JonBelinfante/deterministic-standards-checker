# python-kind: library
"""The grammar of statements, blocks and local declarations.

A mixin on the pattern grammar. It gives `parse_block()` (at `{`) and
`parse_block_statement()` (one statement or local declaration, with its
end), which the pattern grammar calls from lambdas and switches, and
`parse_statement()` (a statement that is not a declaration, as after
`if (...)`).

One part belongs to a later part of the grammar, and the parser that
composes the mixins provides it: `parse_type_declaration(modifiers)`, at
`class`, `interface`, `enum` or the word `record` of a local type, with
the modifiers already read (a Modifiers or None). It returns the
declaration.

Nesting (Java decision 008): a block adds a level. A statement that is
the body of `if`, `else`, `while`, `do`, `for`, a label or
`synchronized` and is not a block adds one, and so do the brackets of a
header, so a long run of bodies without braces is refused at the limit.
`if`, any number of `else if` and the last `else` are read by one loop
and add nothing.

A name followed by a name is a declaration whatever the first name holds
(`a<b> c;`), so the type is read by speculation and kept in the memo.
`yield` is a statement when an operand follows it, and a name otherwise;
`record` starts a declaration only when a name and `(` or `<` follow.
"""

__all__ = ["StatementGrammar"]

from collections.abc import Callable

from javacheck.syntax.grammar_patterns import PatternGrammar
from javacheck.syntax.tree import (
    AssertStatement,
    Assignment,
    Block,
    BreakStatement,
    CallLink,
    CatchClause,
    ClassCreation,
    ConstructorCall,
    ContinueStatement,
    DoStatement,
    EmptyStatement,
    ExpressionStatement,
    FieldLink,
    ForEachStatement,
    ForStatement,
    IfBranch,
    IfChain,
    LabeledStatement,
    LocalClassStatement,
    LocalVariableStatement,
    MemberChain,
    Modifiers,
    NameExpression,
    NewLink,
    Node,
    PostfixExpression,
    PrefixExpression,
    Resource,
    ReturnStatement,
    SwitchStatement,
    SynchronizedStatement,
    ThrowStatement,
    TryStatement,
    UnqualifiedCall,
    VariableDeclarator,
    WhileStatement,
    YieldStatement,
)

_OPEN_BRACE = "{"
_SEMICOLON = ";"
_IF = "if"
_FINAL = "final"
_IDENT_KIND = "ident"
_OPEN_PAREN = "("
_CLOSE_PAREN = ")"
_KEYWORD_KIND = "keyword"
_COLON = ":"

_STATEMENTS = {
    _OPEN_BRACE: "parse_block",
    _SEMICOLON: "_empty",
    _IF: "_if",
    "while": "_while",
    "do": "_do",
    "for": "_for",
    "try": "_try",
    "switch": "_switch_statement",
    "return": "_return",
    "break": "_jump",
    "continue": "_jump",
    "throw": "_throw",
    "assert": "_assert",
    "synchronized": "_synchronized",
}
_PRIMITIVES = (
    "boolean",
    "byte",
    "char",
    "double",
    "float",
    "int",
    "long",
    "short",
)
_DECLARATION_WORDS = frozenset(
    (
        _FINAL,
        "abstract",
        "static",
        "strictfp",
        "class",
        "interface",
        "enum",
        *_PRIMITIVES,
    )
)
_LOCAL_WORDS = frozenset((_FINAL, "abstract", "static", "strictfp"))
_TYPE_WORDS = ("class", "interface", "enum")
_YIELD_WORDS = frozenset(
    ("new", "switch", "this", "super", "true", "false", "null")
)
_YIELD_OPERATORS = frozenset(("!", "~", "+", "-"))
_OPERAND_KINDS = frozenset(
    (_IDENT_KIND, "int", "float", "char", "string", "textblock")
)
_STATEMENT_CALLS = (UnqualifiedCall, ConstructorCall, ClassCreation)


class StatementGrammar(PatternGrammar):
    """The productions for blocks, statements and local declarations."""

    # Blocks and the two entry points

    def parse_block(self) -> Node:
        """Read `{`, statements and `}`.

        Returns:
            The Block.
        """
        return self.nested(self._block)

    def _block(self) -> Block:
        first = self.expect(_OPEN_BRACE)
        found: list[Node] = []
        while not self.at("}"):
            found.append(self.parse_block_statement())
        return Block(first, self.expect("}"), tuple(found))

    def parse_block_statement(self) -> Node:
        """Read a statement or a local declaration, with its end.

        Returns:
            The statement.
        """
        found = self._declaration()
        return found if found is not None else self.parse_statement()

    def parse_statement(self) -> Node:
        """Read a statement that is not a declaration.

        Returns:
            The statement.
        """
        token = self.peek()
        if token.kind in (_KEYWORD_KIND, "sep") and token.text in _STATEMENTS:
            return getattr(self, _STATEMENTS[token.text])()
        if token.kind == _IDENT_KIND:
            if self._yield_ahead():
                return self._yield()
            if self.at(_COLON, 1):
                return self._labeled()
        return self._expression_statement()

    def _body(self) -> Node:
        # Read the statement under `if`, `while`, a label and the like.
        if self.at(_OPEN_BRACE):
            return self.parse_block()
        return self.nested(self.parse_statement)

    def _parenthesised(self) -> Node:
        # Read `(`, an expression and `)` in a level of its own.
        return self.nested(self._condition)

    def _condition(self) -> Node:
        self.expect(_OPEN_PAREN)
        found = self.parse_expression()
        self.expect(_CLOSE_PAREN)
        return found

    # Simple statements

    def _empty(self) -> Node:
        index = self.advance()
        return EmptyStatement(index, index)

    def _expression_statement(self) -> Node:
        value = self._statement_expression()
        return ExpressionStatement(value.first, self.expect(_SEMICOLON), value)

    def _statement_expression(self) -> Node:
        # Read an expression that may stand alone: a call, assignment or
        # the like.
        value = self.parse_expression()
        if not self._is_statement_expression(value):
            raise self.fail()
        return value

    def _is_statement_expression(self, value: Node) -> bool:
        if isinstance(
            value, (Assignment, PostfixExpression, *_STATEMENT_CALLS)
        ):
            return True
        if isinstance(value, PrefixExpression):
            return self.tokens[value.operator].text in ("++", "--")
        return isinstance(value, MemberChain) and isinstance(
            value.links[-1], (CallLink, NewLink)
        )

    def _return(self) -> Node:
        first = self.advance()
        value = None if self.at(_SEMICOLON) else self.parse_expression()
        return ReturnStatement(first, self.expect(_SEMICOLON), value)

    def _throw(self) -> Node:
        first = self.advance()
        value = self.parse_expression()
        return ThrowStatement(first, self.expect(_SEMICOLON), value)

    def _jump(self) -> Node:
        kind = BreakStatement if self.at("break") else ContinueStatement
        first = self.advance()
        label = self.advance() if self.at_name() else None
        return kind(first, self.expect(_SEMICOLON), label)

    def _assert(self) -> Node:
        first = self.advance()
        condition = self.parse_expression()
        message = self.parse_expression() if self.accept(_COLON) else None
        return AssertStatement(
            first, self.expect(_SEMICOLON), condition, message
        )

    def _yield(self) -> Node:
        first = self.advance()
        value = self.parse_expression()
        return YieldStatement(first, self.expect(_SEMICOLON), value)

    def _yield_ahead(self) -> bool:
        # Say whether `yield` here starts a statement and is not a name.
        if not self.at_name("yield"):
            return False
        token = self.peek(1)
        if token.kind in _OPERAND_KINDS:
            return True
        if token.kind == _KEYWORD_KIND:
            return token.text in _YIELD_WORDS
        if token.kind == "sep":
            return token.text == _OPEN_PAREN
        if token.text in ("++", "--"):
            return not self.at(_SEMICOLON, 2)
        return token.kind == "op" and token.text in _YIELD_OPERATORS

    def _labeled(self) -> Node:
        label = self.advance()
        self.advance()
        body = self._body()
        return LabeledStatement(label, body.last, label, body)

    def _switch_statement(self) -> Node:
        found = self.parse_switch(SwitchStatement)
        for case in found.cases:
            if case.is_arrow and not self._is_statement_body(case.body[0]):
                raise self.fail()
        return found

    def _is_statement_body(self, body: Node) -> bool:
        # Say whether the body of an arrow is a block, a throw or a call
        # or the like.
        if isinstance(body, ExpressionStatement):
            return self._is_statement_expression(body.expression)
        return True

    def _synchronized(self) -> Node:
        first = self.advance()
        lock = self._parenthesised()
        body = self.parse_block()
        return SynchronizedStatement(first, body.last, lock, body)

    # Conditions and loops

    def _if(self) -> Node:
        branches = [self._branch()]
        otherwise = None
        while self.accept("else"):
            if not self.at(_IF):
                otherwise = self._body()
                break
            branches.append(self._branch())
        last = otherwise.last if otherwise is not None else branches[-1].last
        return IfChain(branches[0].first, last, tuple(branches), otherwise)

    def _branch(self) -> IfBranch:
        first = self.expect(_IF)
        condition = self._parenthesised()
        body = self._body()
        return IfBranch(first, body.last, condition, body)

    def _while(self) -> Node:
        first = self.advance()
        condition = self._parenthesised()
        body = self._body()
        return WhileStatement(first, body.last, condition, body)

    def _do(self) -> Node:
        first = self.advance()
        body = self._body()
        self.expect("while")
        condition = self._parenthesised()
        return DoStatement(first, self.expect(_SEMICOLON), body, condition)

    def _for(self) -> Node:
        first = self.advance()
        header = self.nested(self._for_header)
        return header(first, self._body())

    def _each_colon(self) -> bool:
        # Say whether the name next is followed by brackets and a colon.
        ahead = 1
        while self.at("[", ahead) and self.at("]", ahead + 1):
            ahead += 2
        return self.at(_COLON, ahead)

    def _for_header(self) -> Callable[[int, Node], Node]:
        # Read `(` to `)`; give the function that adds the first token
        # and body.
        self.expect(_OPEN_PAREN)
        start = self.pos
        modifiers = self._modifiers()
        found = self._variable_type(modifiers)
        if found is not None and self.at_name() and self._each_colon():
            name = self.advance()
            self.parse_dimensions()
            self.advance()
            iterable = self.parse_expression()
            self.expect(_CLOSE_PAREN)
            return lambda first, body: ForEachStatement(
                first, body.last, modifiers, found, name, iterable, body
            )
        if found is not None:
            declared = self._declarators()
            init: tuple[Node, ...] = (
                LocalVariableStatement(
                    start, self.pos - 1, modifiers, found, declared
                ),
            )
        else:
            init = tuple(
                ExpressionStatement(item.first, item.last, item)
                for item in self._expressions(_SEMICOLON)
            )
        self.expect(_SEMICOLON)
        condition = None if self.at(_SEMICOLON) else self.parse_expression()
        self.expect(_SEMICOLON)
        update = self._expressions(_CLOSE_PAREN)
        self.expect(_CLOSE_PAREN)
        return lambda first, body: ForStatement(
            first, body.last, init, condition, update, body
        )

    def _expressions(self, end: str) -> tuple[Node, ...]:
        # Read statement expressions separated by commas, or none before
        # `end`.
        if self.at(end):
            return ()
        found = [self._statement_expression()]
        while self.accept(","):
            found.append(self._statement_expression())
        return tuple(found)

    # Try

    def _try(self) -> Node:
        first = self.advance()
        resources = (
            self.nested(self._resources) if self.at(_OPEN_PAREN) else ()
        )
        body = self.parse_block()
        catches = []
        while self.at("catch"):
            catches.append(self.nested(self._catch))
        final = self.parse_block() if self.accept("finally") else None
        if not (resources or catches or final is not None):
            raise self.fail()
        last = _last_of(body, catches, final)
        return TryStatement(
            first, last, resources, body, tuple(catches), final
        )

    def _resources(self) -> tuple[Resource, ...]:
        self.expect(_OPEN_PAREN)
        found = [self._resource()]
        while self.accept(_SEMICOLON) and not self.at(_CLOSE_PAREN):
            found.append(self._resource())
        self.expect(_CLOSE_PAREN)
        return tuple(found)

    def _resource(self) -> Resource:
        start = self.pos
        modifiers = self._modifiers()
        found = self._variable_type(modifiers)
        if found is None:
            value = self.parse_expression()
            if not _is_variable(value):
                raise self.fail()
            return Resource(start, value.last, None, None, None, value)
        name = self.expect_name()
        self.expect("=")
        value = self.parse_expression()
        return Resource(start, value.last, modifiers, found, name, value)

    def _catch(self) -> CatchClause:
        first = self.expect("catch")
        self.expect(_OPEN_PAREN)
        modifiers = self._modifiers()
        types = [self.parse_class_type()]
        while self.accept("|"):
            types.append(self.parse_class_type())
        name = self.expect_name()
        self.expect(_CLOSE_PAREN)
        body = self.parse_block()
        return CatchClause(
            first, body.last, modifiers, tuple(types), name, body
        )

    # Local declarations

    def _declaration(self) -> Node | None:
        # Read a local variable or a local type, or give None at a
        # statement.
        if not self._declaration_may_start():
            return None
        start = self.pos
        modifiers = self._local_modifiers()
        if self._type_declaration_ahead():
            found = self.parse_type_declaration(modifiers)
            return LocalClassStatement(start, found.last, found)
        self._check_variable_modifiers(modifiers)
        declared = self._variable_type(modifiers)
        if declared is None:
            return None
        names = self._declarators()
        return LocalVariableStatement(
            start, self.expect(_SEMICOLON), modifiers, declared, names
        )

    def _declaration_may_start(self) -> bool:
        token = self.peek()
        if token.kind == _IDENT_KIND:
            return not self._yield_ahead()
        return token.text in _DECLARATION_WORDS or self.at("@")

    def _check_variable_modifiers(self, modifiers: Modifiers | None) -> None:
        # Refuse a word that a variable cannot have: only `final` may
        # stand.
        if modifiers is not None and any(
            self.tokens[word].text != _FINAL for word in modifiers.words
        ):
            raise self.fail()

    def _type_declaration_ahead(self) -> bool:
        if (
            self.peek().kind == _KEYWORD_KIND
            and self.peek().text in _TYPE_WORDS
        ):
            return True
        return (
            self.at_name("record")
            and self.at_name(None, 1)
            and (self.at(_OPEN_PAREN, 2) or self.at("<", 2))
        )

    def _local_modifiers(self) -> Modifiers | None:
        # Read annotations and the words that a local declaration may
        # have.
        start = self.pos
        annotations = []
        words = []
        order = []
        while True:
            if self.at("@") and self.at_name(None, 1):
                annotations.append(self.parse_annotation())
                order.append(annotations[-1].first)
            elif (
                self.peek().kind == _KEYWORD_KIND
                and self.peek().text in _LOCAL_WORDS
            ):
                words.append(self.advance())
                order.append(words[-1])
            else:
                break
        if not order:
            return None
        return Modifiers(
            start, self.pos - 1, tuple(annotations), tuple(words), tuple(order)
        )

    def _variable_type(self, modifiers: Modifiers | None) -> Node | None:
        # Read the type of a variable declaration, or give None.
        #
        # With modifiers a type must follow. Without, a type that is
        # followed by a name is a declaration, and anything else is not.
        if modifiers is not None:
            return self.parse_type()
        return self._attempt("local-type", self._type_before_name)

    def _type_before_name(self) -> Node:
        found = self.parse_type()
        if not self.at_name():
            raise self.fail()
        return found

    def _declarators(self) -> tuple[VariableDeclarator, ...]:
        found = [self._declarator()]
        while self.accept(","):
            found.append(self._declarator())
        return tuple(found)

    def _declarator(self) -> VariableDeclarator:
        name = self.expect_name()
        dimensions, _ = self.parse_dimensions()
        initializer = (
            self.parse_variable_initializer() if self.accept("=") else None
        )
        return VariableDeclarator(
            name, self.pos - 1, name, dimensions, initializer
        )


def _is_variable(value: Node) -> bool:
    # Say whether an expression is a name or a field access, as a
    # resource may be.
    if isinstance(value, NameExpression):
        return True
    return isinstance(value, MemberChain) and all(
        isinstance(link, FieldLink) for link in value.links
    )


def _last_of(
    body: Node, catches: list[CatchClause], final: Node | None
) -> int:
    # Give the last token of a try: the end of `finally`, the last catch
    # or the body.
    if final is not None:
        return final.last
    return catches[-1].last if catches else body.last
