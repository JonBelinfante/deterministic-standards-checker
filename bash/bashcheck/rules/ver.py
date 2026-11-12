"""VER: the Bash version baseline (VER-001, VER-002)."""
from __future__ import annotations

import re

from ..blocks import matches
from ..commands import effective_command, has_short_option, literal
from ..config import Thresholds
from ..header import header_of
from ..sources import SourceFile
from ..statements import assigned_name, assignment_words, param_name
from ..tables import POST44_OPTIONS, POST44_SHOPT, POST44_TRANSFORMS, POST44_VARIABLES
from .base import Finding, Outcome, Rule

TRANSFORM = re.compile(r"^\$\{[A-Za-z_][A-Za-z0-9_]*(\[[^\]]*\])?@([A-Za-z])\}$")
STRICT_MODE = ["set", "-Eeuo", "pipefail"]


class Ver001(Rule):
    """No syntax, builtin option, special variable or `shopt` introduced after Bash 4.4."""

    id = "BSH-VER-001"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        """Report anything that needs a Bash newer than 4.4: later variables, `@` transforms, `shopt` names and
        command options, each found in an expansion, an assignment or a command."""
        tree = source.outline
        if tree is None or not tree.script.body:
            return Outcome()
        findings = []
        for part, _ in tree.parts():
            if part.kind != "param":
                continue
            name = param_name(part)
            if name in POST44_VARIABLES:
                findings.append(Finding(part.line, part.col, f"`{name}` needs a Bash newer than 4.4"))
            m = TRANSFORM.match(part.text)
            if m and m.group(2) in POST44_TRANSFORMS:
                findings.append(Finding(part.line, part.col, f"`@{m.group(2)}` needs a Bash newer than 4.4"))
        for node in tree.walk():
            for word in assignment_words(node):
                if assigned_name(word) in POST44_VARIABLES:
                    findings.append(Finding(word.line, word.col, f"`{assigned_name(word)}` needs a Bash newer than 4.4"))
        for node in (n for n in tree.walk() if n.kind == "simple" and n.words_):
            name, args = effective_command(node)
            if name == "shopt":
                for a in args:
                    if literal(a) in POST44_SHOPT:
                        findings.append(Finding(a.line, a.col, f"`shopt {literal(a)}` needs a Bash newer than 4.4"))
            for letter in POST44_OPTIONS.get(name, ()):
                for a in args:
                    if has_short_option(a, letter):
                        findings.append(Finding(a.line, a.col, f"`{name} -{letter}` needs a Bash newer than 4.4"))
        return Outcome(True, sorted(findings, key=lambda f: (f.line, f.column)))


class Ver002(Rule):
    """The first command after `set -Eeuo pipefail` is the canonical version guard."""

    id = "BSH-VER-002"

    def check(self, source: SourceFile, config: Thresholds) -> Outcome:
        tree = source.outline
        if tree is None or header_of(source).kind == "library":
            return Outcome()
        body = tree.script.body
        index = next((i for i, n in enumerate(body) if n.kind == "simple" and not n.assigns
                      and [w.text for w in n.words_] == STRICT_MODE), None)
        if index is None:
            return Outcome()
        if index + 1 >= len(body):
            return Outcome(True, [Finding(body[index].line, body[index].col, "the version guard does not follow `set -Eeuo pipefail`")])
        following = body[index + 1]
        if not matches(source, following, "version-guard"):
            return Outcome(True, [Finding(following.line, following.col, "this is not the canonical version guard")])
        return Outcome(True)
