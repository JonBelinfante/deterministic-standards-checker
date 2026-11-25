"""The tree the parser builds (design 4.5, 4.8). Plain values with positions; no judgement and no behaviour beyond reading."""
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class Flag:
    name: str                 # without the leading dashes, as written
    value: Optional[str]      # None when written without "="
    line: int
    column: int


@dataclass(frozen=True)
class Heredoc:
    delimiter: str
    body: str                 # the text between the opening line and the delimiter line, without the delimiter line
    quoted: bool              # <<'EOF' or <<"EOF"
    strip_tabs: bool          # <<-EOF
    line: int                 # of the <<WORD marker
    column: int
    body_line: int            # first line of the body


@dataclass(frozen=True)
class ShellCommand:
    words: Tuple[str, ...]    # unquoted text of each word; nothing is expanded
    line: int
    column: int
    separator: str            # what came before: "" (first), "&&", "||", ";", "|", "\n"
    depth: int                # 0, or the level of $(...) or backticks it sits in


@dataclass(frozen=True)
class Construct:
    name: str                 # if, for, while, until, case, function, definition, heredoc, substitution
    line: int
    column: int


@dataclass(frozen=True)
class Marker:
    """A here-document opener (<<WORD) found in unquoted text; its body is read later, from the lines that follow."""
    delimiter: str
    quoted: bool
    strip_tabs: bool
    line: int
    column: int


@dataclass(frozen=True)
class ShellText:
    commands: Tuple[ShellCommand, ...] = ()
    constructs: Tuple[Construct, ...] = ()
    markers: Tuple[Marker, ...] = ()


@dataclass(frozen=True)
class Instruction:
    keyword: str              # as written (case kept)
    flags: Tuple[Flag, ...]
    args: str                 # the text after the keyword and flags, continuations joined, comments inside dropped
    form: str                 # "exec", "shell", or "" for instructions with no command form
    json: Optional[Tuple[str, ...]]   # the array of an exec form
    line: int
    column: int
    args_line: int
    args_column: int
    heredocs: Tuple[Heredoc, ...] = ()
    shell: Optional[ShellText] = None  # for a shell-form RUN, CMD, ENTRYPOINT or HEALTHCHECK CMD
    subcommand: str = ""      # HEALTHCHECK only: "CMD" or "NONE" (args is then the command after CMD)
    onbuild: Optional["Instruction"] = None  # the trigger of an ONBUILD
    end_line: int = 0

    @property
    def name(self) -> str:
        return self.keyword.upper()


@dataclass(frozen=True)
class Comment:
    text: str
    line: int


@dataclass(frozen=True)
class Directive:
    name: str                 # lower case
    value: str
    line: int


@dataclass(frozen=True)
class Stage:
    index: int
    name: Optional[str]       # lower-cased as Docker does; None when unnamed
    base: str                 # the reference as written after FROM (flags removed)
    from_instruction: Instruction
    instructions: Tuple[Instruction, ...]   # after the FROM, in order
    is_final: bool = False


@dataclass(frozen=True)
class Dockerfile:
    directives: Tuple[Directive, ...]
    comments: Tuple[Comment, ...]
    preamble: Tuple[Instruction, ...]       # instructions before the first FROM
    stages: Tuple[Stage, ...]
    instructions: Tuple[Instruction, ...]   # every instruction in file order, FROM included
    ended_with_newline: bool = True
