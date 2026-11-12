"""Redirections: `>file`, `2>&1`, `<<EOF`.

One job: read one redirection, and note a here-document so that its body is read later.
"""
from __future__ import annotations

from .heredocs import HeredocReader
from .nodes import Node, Redirect
from .stream import Stream
from .tokens import REDIR_OPS


class RedirectParser:
    def __init__(self, stream: Stream, heredocs: HeredocReader) -> None:
        self.st = stream
        self.heredocs = heredocs

    def parse(self) -> Redirect:
        st = self.st
        t = st.next()
        line, col = st.pos(t.start)
        r = Redirect(t.value, t.fd, line, col)
        if st.peek().kind != "word":
            raise st.err(t.start + len(t.fd or ""), f"`{t.value}` must be followed by a word")  # at the operator, after any fd
        w = st.next()
        r.target = w.word
        if t.value in ("<<", "<<-"):
            quoted = not w.word.is_plain()
            delimiter = w.word.static_value()
            if delimiter is None:
                raise st.err(w.start, "here-document delimiter must be a plain word")
            r.heredoc = {"delimiter": delimiter, "quoted": quoted, "strip_tabs": t.value == "<<-",
                         "body": "", "body_line": 0, "end_line": 0}
            self.heredocs.add(r)
        return r

    def trailing(self, node: Node) -> None:
        """Redirections after a compound command belong to it."""
        while True:
            t = self.st.peek()
            if t.kind == "op" and t.value in REDIR_OPS:
                node.redirs.append(self.parse())
            else:
                break
