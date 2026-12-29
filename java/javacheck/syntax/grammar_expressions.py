# python-kind: library
"""The grammar of expressions: operators, casts, conditionals.

A mixin on the primary grammar. Nothing here recurses for a long run:
the ten binary levels are read by one loop with a stack of open levels,
prefix operators and casts are collected in a loop and wrapped from the
inside out, and `a = b = c` is collected and folded from the right. Only
a bracket, an argument list, an index, an array initialiser and an
operand of `?` add a level of nesting (Java decision 008).

Later parts of the grammar provide `parse_lambda()` (at the start of a
lambda) and `parse_pattern()` (after `instanceof`); this part says where
they are called.
"""

__all__ = ["ExpressionGrammar"]

from dataclasses import dataclass, field

from javacheck.syntax.cursor import RefusalError
from javacheck.syntax.grammar_primary import PrimaryGrammar
from javacheck.syntax.grammar_types import PRIMITIVES
from javacheck.syntax.tree_base import Node
from javacheck.syntax.tree_exprs import (
    AdditiveChain,
    AndChain,
    Assignment,
    BinaryChain,
    BitAndChain,
    BitOrChain,
    BitXorChain,
    Cast,
    Conditional,
    EqualityChain,
    FieldLink,
    IndexLink,
    InstanceOf,
    MemberChain,
    MultiplicativeChain,
    NameExpression,
    OrChain,
    Parenthesized,
    PostfixExpression,
    PrefixExpression,
    RelationalChain,
    ShiftChain,
)
from javacheck.syntax.tree_types import PrimitiveType

_MOST_GREATER = 5
_SHIFT_LEVEL = 8
_SHIFTS = (2, 3)

_PLUS = "+"
_MINUS = "-"
_INCREMENT = "++"
_DECREMENT = "--"
_OP_KIND = "op"
_OPEN_PAREN = "("

_PREFIX = frozenset((_PLUS, _MINUS, _INCREMENT, _DECREMENT, "!", "~"))
_ASSIGNMENT = frozenset(
    ("=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>=", ">>>=")
)
_SIGNS = frozenset((_PLUS, _MINUS, _INCREMENT, _DECREMENT))
_OPERAND_WORDS = frozenset(
    ("this", "super", "new", "true", "false", "null", "switch", "void")
    + tuple(PRIMITIVES)
)
_RELATIONAL = 7
_LEVELS = {
    "||": 1,
    "&&": 2,
    "|": 3,
    "^": 4,
    "&": 5,
    "==": 6,
    "!=": 6,
    "<": 7,
    "<=": 7,
    ">=": 7,
    "<<": 8,
    _PLUS: 9,
    _MINUS: 9,
    "*": 10,
    "/": 10,
    "%": 10,
}
_CHAINS: dict[int, type[BinaryChain]] = {
    1: OrChain,
    2: AndChain,
    3: BitOrChain,
    4: BitXorChain,
    5: BitAndChain,
    6: EqualityChain,
    7: RelationalChain,
    8: ShiftChain,
    9: AdditiveChain,
    10: MultiplicativeChain,
}


@dataclass
class _Open:
    """A level of binary operators, with the operands read so far."""

    level: int
    operands: list[Node]
    operators: list[int] = field(default_factory=list)


class ExpressionGrammar(PrimaryGrammar):
    """The productions for expressions, from assignment to unary."""

    def parse_expression(self) -> Node:
        """Read an expression: a lambda, an assignment or a conditional.

        Returns:
            The expression.
        """
        if self._lambda_ahead():
            return self.parse_lambda()
        pairs: list[tuple[Node, int]] = []
        current = self._ternary(self.parse_binary())
        while self._at_assignment():
            _check_target(current)
            pairs.append((current, self.advance()))
            if self._lambda_ahead():
                current = self.parse_lambda()
                break
            current = self._ternary(self.parse_binary())
        for target, operator in reversed(pairs):
            current = Assignment(
                target.first, current.last, target, operator, current
            )
        return current

    def parse_conditional(self) -> Node:
        """Read an expression with no assignment: binary, then `? :`.

        Returns:
            The expression.
        """
        return self._ternary(self.parse_binary())

    def _ternary(self, condition: Node) -> Node:
        if not self.at("?"):
            return condition
        self.advance()
        when_true = self.nested(self.parse_expression)
        self.expect(":")
        when_false = self.nested(self._conditional_false)
        return Conditional(
            condition.first, when_false.last, condition, when_true, when_false
        )

    def _conditional_false(self) -> Node:
        if self._lambda_ahead():
            return self.parse_lambda()
        return self.parse_conditional()

    def _lambda_ahead(self) -> bool:
        # Say whether a lambda starts here: `x ->` or `( ... ) ->`.
        if self.at_name():
            return self.at("->", 1)
        if not self.at(_OPEN_PAREN):
            return False
        depth = 0
        ahead = 0
        while self.peek(ahead).kind != "eof":
            if self.at(_OPEN_PAREN, ahead):
                depth += 1
            elif self.at(")", ahead):
                depth -= 1
                if depth == 0:
                    return self.at("->", ahead + 1)
            ahead += 1
            self.tick()
        return False

    def _greater_operator(self) -> tuple[int, int] | None:
        # Give the level and the tokens of the `>` tokens that touch:
        # one, `>>` or `>>>`, or None.
        #
        # The lexer gives `>=`, `>>=` and `>>>=` as single tokens.
        count = 0
        while count < _MOST_GREATER and self.at(">", count):
            count += 1
            if not self.peek(count - 1).adjacent:
                break
        if count == 1:
            return _RELATIONAL, 1
        return (_SHIFT_LEVEL, count) if count in _SHIFTS else None

    def _at_assignment(self) -> bool:
        token = self.peek()
        return token.kind == _OP_KIND and token.text in _ASSIGNMENT

    def _binary_operator(self) -> tuple[int, int] | None:
        # Give the level and the tokens of a binary operator, or None.
        #
        # The `instanceof` word has level 7 and 0 tokens.
        token = self.peek()
        if token.kind == "keyword":
            return (_RELATIONAL, 0) if token.text == "instanceof" else None
        if token.kind != _OP_KIND:
            return None
        if token.text in _LEVELS:
            return _LEVELS[token.text], 1
        return self._greater_operator()

    def parse_binary(self) -> Node:
        """Read operands joined by binary operators, as flat chains.

        Returns:
            One operand, or the chain of the lowest level used.
        """
        opened: list[_Open] = []
        current = self.parse_unary()
        found = self._binary_operator()
        while found is not None:
            level, length = found
            current = _close(opened, current, level if length else level - 1)
            if length == 0:
                current = self._instance_of(current)
            else:
                operator = self.pos
                for _ in range(length):
                    self.advance()
                _open(opened, level, current, operator)
                current = self.parse_unary()
            found = self._binary_operator()
        return _close(opened, current, 0)

    def _instance_of(self, operand: Node) -> Node:
        self.advance()
        if self.at("final"):
            test = self.parse_pattern()
        else:
            start = self.pos
            test = self.parse_reference_type()
            if self.at_name() or self.at(_OPEN_PAREN):
                self.pos = start
                test = self.parse_pattern()
        return InstanceOf(operand.first, test.last, operand, test)

    def parse_unary(self) -> Node:
        """Read prefix operators and casts, then a primary.

        Returns:
            The expression. Prefix operators and casts are wrapped from
            the inside out, with no recursion.
        """
        items: list[tuple[int, tuple[Node, ...] | None]] = []
        item = self._prefix_item()
        while item is not None:
            items.append(item)
            item = self._prefix_item()
        if items and items[-1][1] is not None and self._lambda_ahead():
            current = self.parse_lambda()
        else:
            current = self._postfix(self.parse_chain())
        for first, types in reversed(items):
            if types is None:
                current = PrefixExpression(first, current.last, first, current)
            else:
                current = Cast(first, current.last, types, current)
        return current

    def _postfix(self, current: Node) -> Node:
        while self.at(_INCREMENT) or self.at(_DECREMENT):
            operator = self.advance()
            current = PostfixExpression(
                current.first, operator, current, operator
            )
        return current

    def _prefix_item(self) -> tuple[int, tuple[Node, ...] | None] | None:
        token = self.peek()
        if token.kind == _OP_KIND and token.text in _PREFIX:
            return self.advance(), None
        if token.kind == "sep" and token.text == _OPEN_PAREN:
            return self._attempt("cast", self._cast_head)
        return None

    def _cast_head(self) -> tuple[int, tuple[Node, ...]]:
        # Read `(` types `)` and check that an operand follows.
        first = self.expect(_OPEN_PAREN)
        types = [self.parse_type()]
        while self.accept("&"):
            types.append(self.parse_reference_type())
        self.expect(")")
        primitive = isinstance(types[0], PrimitiveType)
        if primitive and len(types) > 1:
            raise self.fail()
        if not self._starts_operand(primitive=primitive):
            raise self.fail()
        return first, tuple(types)

    def _starts_operand(self, *, primitive: bool) -> bool:
        # Say whether the token can start the operand of a cast.
        #
        # A cast to a primitive type takes any unary operand. A cast to
        # a
        # reference type takes none that starts with a sign, for `(a) -
        # b`
        # is a subtraction.
        token = self.peek()
        if token.kind in (
            "ident",
            "int",
            "float",
            "char",
            "string",
            "textblock",
        ):
            return True
        if token.kind == "keyword":
            return token.text in _OPERAND_WORDS
        if token.kind == "sep":
            return token.text == _OPEN_PAREN
        return token.kind == _OP_KIND and (
            token.text in ("!", "~") or (primitive and token.text in _SIGNS)
        )


def _open(
    opened: list[_Open], level: int, current: Node, operator: int
) -> None:
    if opened and opened[-1].level == level:
        opened[-1].operands.append(current)
        opened[-1].operators.append(operator)
    else:
        opened.append(_Open(level, [current], [operator]))


def _close(opened: list[_Open], current: Node, level: int) -> Node:
    # Close every open level above `level` and give the result.
    while opened and opened[-1].level > level:
        top = opened.pop()
        top.operands.append(current)
        current = _CHAINS[top.level](
            top.operands[0].first,
            current.last,
            tuple(top.operands),
            tuple(top.operators),
        )
    return current


def _check_target(target: Node) -> None:
    # Refuse a left side that is not a name, a field, an element or a
    # bracket.
    if isinstance(target, (NameExpression, Parenthesized)):
        return
    if isinstance(target, MemberChain) and isinstance(
        target.links[-1], (FieldLink, IndexLink)
    ):
        return
    raise RefusalError("syntax")
