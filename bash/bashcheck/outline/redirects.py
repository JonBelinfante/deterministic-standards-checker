# python-kind: library
"""Redirections: `>file`, `2>&1`, `<<EOF`.

One job: read one redirection, and note a here-document so that its body
is read later.
"""
from __future__ import annotations

__all__ = ["RedirectParser"]

from bashcheck.outline.heredocs import HeredocReader
from bashcheck.outline.nodes import Node
from bashcheck.outline.pieces import Redirect
from bashcheck.outline.stream import Stream
from bashcheck.outline.tokens import REDIR_OPS


class RedirectParser:
    """Reads redirections.

    Attributes:
        st: The token stream.
        heredocs: The here-document reader.
    """

    def __init__(self, stream: Stream, heredocs: HeredocReader) -> None:
        self.st = stream
        self.heredocs = heredocs

    def parse(self) -> Redirect:
        """Read one redirection.

        Returns:
            The redirection.

        Raises:
            ParseError: If no word follows, or a delimiter is not plain.
        """
        st = self.st
        token = st.take()
        line, col = st.pos(token.start)
        redirect = Redirect(token.value, token.fd, line, col)
        if st.peek().kind != "word":
            raise st.err(
                token.start + len(token.fd or ""),
                f"`{token.value}` must be followed by a word",
            )  # at the operator, after any fd
        word = st.take()
        redirect.target = word.word
        if token.value in ("<<", "<<-"):
            quoted = not word.word.is_plain()
            delimiter = word.word.static_value()
            if delimiter is None:
                raise st.err(
                    word.start, "here-document delimiter must be a plain word"
                )
            redirect.heredoc = {
                "delimiter": delimiter,
                "quoted": quoted,
                "strip_tabs": token.value == "<<-",
                "body": "",
                "body_line": 0,
                "end_line": 0,
            }
            self.heredocs.add(redirect)
        return redirect

    def trailing(self, node: Node) -> None:
        """Read the redirections after a compound command.

        They belong to it.

        Args:
            node: The node of the command.
        """
        while True:
            token = self.st.peek()
            if not (token.kind == "op" and token.value in REDIR_OPS):
                break
            node.redirs.append(self.parse())
