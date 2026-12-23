# python-kind: library
"""The token cursor that every part of the grammar stands on.

It holds the position in the token list, the nesting counter (Java
decision 008), the memo of bounded speculation and the deadline poll
(design, section 4.10). It knows no production of Java. A refusal is
the exception `Refusal`, which carries one key of `errors.KINDS`; the
entry point turns it into the named error.
"""

__all__ = ["NESTING_LIMIT", "POLL_EVERY", "Cursor", "Refusal"]

from collections.abc import Callable
from typing import TypeVar

from javacheck.syntax.tokens import Token

NESTING_LIMIT = 64
POLL_EVERY = 64
_WORD_KINDS = ("keyword", "op", "sep")
_T = TypeVar("_T")


class Refusal(Exception):
    """The tokens are not Java 21 as the grammar reads it.

    Attributes:
        kind: A key of `errors.KINDS`: "syntax", "nesting" or "newer".
            Only "syntax" may be undone by speculation.
        at: For "newer", the index of the first token of the form that
            is newer than Java 21, or None.
        reports: For "newer", the indexes of the tokens where each fault
            of the form is reported. Empty means the token `at`.
    """

    def __init__(
        self,
        kind: str = "syntax",
        at: int | None = None,
        reports: tuple[int, ...] = (),
    ) -> None:
        """Keep the kind. The message never quotes the file.

        Args:
            kind: The key of `errors.KINDS`.
            at: The index of the first token of a newer form, or None.
            reports: The indexes of the tokens where each fault is
                reported, or empty for the token `at`.
        """
        super().__init__(kind)
        self.kind = kind
        self.at = at
        self.reports = reports


class Cursor:
    """A position in a list of tokens, with the guards of a parser.

    Attributes:
        tokens: The tokens of the file.
        pos: The index of the next token.
        depth: The levels of nesting now open.
        limit: The most levels that may be open.
        memo: What speculation learned, by production name and index.
    """

    def __init__(
        self,
        tokens: tuple[Token, ...],
        poll: Callable[[str], None] | None = None,
        limit: int = NESTING_LIMIT,
    ) -> None:
        """Stand before the first token.

        Args:
            tokens: The tokens of the file.
            poll: Called as `poll("parsing")` every POLL_EVERY steps,
                for example `Deadline.check`. It may raise.
            limit: The most levels of nesting that may be open.
        """
        self.tokens = tokens
        self.pos = 0
        self.depth = 0
        self.limit = limit
        self.memo: dict[tuple[str, int], tuple[object, int] | None] = {}
        self._poll = poll
        self._steps = 0

    def tick(self) -> None:
        """Count one step of work and poll the deadline now and then."""
        self._steps += 1
        if self._poll is not None and self._steps % POLL_EVERY == 0:
            self._poll("parsing")

    def peek(self, ahead: int = 0) -> Token:
        """Look at a token without taking it.

        Args:
            ahead: How many tokens past the next one.

        Returns:
            The token, or an "eof" token past the end of the list.
        """
        index = self.pos + ahead
        if index < len(self.tokens):
            return self.tokens[index]
        end = self.tokens[-1].end if self.tokens else 0
        return Token("eof", "", end, end)

    def at(self, text: str, ahead: int = 0) -> bool:
        """Say whether a keyword, operator or separator is next.

        Args:
            text: Its text.
            ahead: How many tokens past the next one.

        Returns:
            True when that token is one of those kinds and has the text.
        """
        token = self.peek(ahead)
        return token.kind in _WORD_KINDS and token.text == text

    def at_name(self, text: str | None = None, ahead: int = 0) -> bool:
        """Say whether an identifier is next.

        Args:
            text: The word it must be, for a contextual word, or None.
            ahead: How many tokens past the next one.

        Returns:
            True when that token is an identifier, and has the text.
        """
        token = self.peek(ahead)
        return token.kind == "ident" and text in (None, token.text)

    def advance(self) -> int:
        """Take the next token.

        Returns:
            Its index.

        Raises:
            Refusal: There is no next token.
        """
        if self.pos >= len(self.tokens):
            raise Refusal("syntax")
        self.tick()
        self.pos += 1
        return self.pos - 1

    def accept(self, text: str) -> int | None:
        """Take the next token when it is the one asked for.

        Args:
            text: The text of a keyword, operator or separator.

        Returns:
            The index of the token, or None.
        """
        return self.advance() if self.at(text) else None

    def expect(self, text: str) -> int:
        """Take the token asked for.

        Args:
            text: The text of a keyword, operator or separator.

        Returns:
            The index of the token.

        Raises:
            Refusal: Another token is next.
        """
        if not self.at(text):
            raise Refusal("syntax")
        return self.advance()

    def expect_name(self, text: str | None = None) -> int:
        """Take an identifier.

        Args:
            text: The word it must be, or None for any identifier.

        Returns:
            The index of the token.

        Raises:
            Refusal: Another token is next.
        """
        if not self.at_name(text):
            raise Refusal("syntax")
        return self.advance()

    def fail(self) -> Refusal:
        """Make the refusal for tokens that cannot be read.

        Returns:
            The refusal, to be raised by the caller.
        """
        return Refusal("syntax")

    def nested(self, production: Callable[[], _T]) -> _T:
        """Run a production one level deeper.

        Args:
            production: What to parse inside the new level.

        Returns:
            What the production gives.

        Raises:
            Refusal: The level is deeper than the limit, with kind
                "nesting".
        """
        self.depth += 1
        try:
            if self.depth > self.limit:
                raise Refusal("nesting")
            return production()
        finally:
            self.depth -= 1

    def memoised(self, name: str, production: Callable[[], _T]) -> _T:
        """Run a production once for each place it starts.

        Its result, or its refusal, is kept, so a production that
        speculation tries again at the same place costs nothing. A
        refusal puts the cursor back where it started.

        Args:
            name: The name of the production, unique in the grammar.
            production: What to parse.

        Returns:
            What the production gives, with the cursor after it.

        Raises:
            Refusal: The production refused here, now or earlier.
        """
        key = (name, self.pos)
        if key in self.memo:
            entry = self.memo[key]
            if entry is None:
                raise Refusal("syntax")
            self.pos = entry[1]
            return entry[0]  # type: ignore[return-value]
        start = self.pos
        try:
            result = production()
        except Refusal as refusal:
            if refusal.kind == "syntax":
                self.memo[key] = None
                self.pos = start
            raise
        self.memo[key] = (result, self.pos)
        return result

    def speculate(self, name: str, production: Callable[[], _T]) -> _T | None:
        """Try a production, and stand where it began if it refuses.

        A refusal of nesting is not undone: the file is refused.

        Args:
            name: The name of the production, unique in the grammar.
            production: What to parse.

        Returns:
            What the production gives, or None when it refused. A
            production that gives None cannot be told from a refusal.

        Raises:
            Refusal: The nesting is deeper than the limit.
        """
        try:
            return self.memoised(name, production)
        except Refusal as refusal:
            if refusal.kind != "syntax":
                raise
            return None
