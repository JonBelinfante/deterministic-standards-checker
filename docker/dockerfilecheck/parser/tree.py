# python-kind: library
"""The tree the parser builds (design 4.5, 4.8).

It is plain values with positions: no judgement, and no behaviour
beyond reading.
"""

from __future__ import annotations

__all__ = [
    "Comment",
    "CommandForm",
    "Construct",
    "Directive",
    "Dockerfile",
    "Flag",
    "Heredoc",
    "Instruction",
    "Marker",
    "Position",
    "ShellCommand",
    "ShellText",
    "Stage",
]

from dataclasses import dataclass
from typing import NamedTuple


@dataclass(frozen=True)
class Flag:
    """A flag of an instruction, such as `--from=build`.

    Attributes:
        name: The name without the leading dashes, as written.
        value: The value, or None when written without "=".
        line: The line.
        column: The column.
    """

    name: str
    value: str | None
    line: int
    column: int


@dataclass(frozen=True)
class Heredoc:
    """A here-document with its body.

    Attributes:
        delimiter: The word that ends the body.
        body: The text between the opening line and the delimiter line,
            without the delimiter line.
        quoted: Whether it is written <<'EOF' or <<"EOF".
        strip_tabs: Whether it is written <<-EOF.
        line: The line of the <<WORD marker.
        column: The column of the marker.
        body_line: The first line of the body.
    """

    delimiter: str
    body: str
    quoted: bool
    strip_tabs: bool
    line: int
    column: int
    body_line: int


@dataclass(frozen=True)
class ShellCommand:
    """One simple command of a shell text.

    Attributes:
        words: The unquoted text of each word. Nothing is expanded.
        line: The line.
        column: The column.
        separator: What came before: "" (first), "&&", "||", ";", "|"
            or a line feed.
        depth: 0, or the level of $(...) or backticks it sits in.
    """

    words: tuple[str, ...]
    line: int
    column: int
    separator: str
    depth: int


@dataclass(frozen=True)
class Construct:
    """A shell construct that simple shell does not have.

    Attributes:
        name: One of if, for, while, until, case, function,
            definition, heredoc and substitution.
        line: The line.
        column: The column.
    """

    name: str
    line: int
    column: int


@dataclass(frozen=True)
class Marker:
    """A here-document opener (<<WORD) found in unquoted text.

    Its body is read later, from the lines that follow.

    Attributes:
        delimiter: The word that ends the body.
        quoted: Whether it is written <<'EOF' or <<"EOF".
        strip_tabs: Whether it is written <<-EOF.
        line: The line.
        column: The column.
    """

    delimiter: str
    quoted: bool
    strip_tabs: bool
    line: int
    column: int


@dataclass(frozen=True)
class ShellText:
    """What the tokeniser found in a text of shell.

    Attributes:
        commands: The simple commands.
        constructs: The constructs that simple shell does not have.
        markers: The here-document openers.
    """

    commands: tuple[ShellCommand, ...] = ()
    constructs: tuple[Construct, ...] = ()
    markers: tuple[Marker, ...] = ()


class Position(NamedTuple):
    """A place in the file.

    Attributes:
        line: The line, counted from 1.
        column: The column, counted from 1.
    """

    line: int
    column: int


@dataclass(frozen=True)
class CommandForm:
    """How an instruction gives its command.

    Attributes:
        form: "exec", "shell", or "" for an instruction with no command
            form.
        json: The array of an exec form, or None.
        shell: The shell text of a shell-form RUN, CMD, ENTRYPOINT or
            HEALTHCHECK CMD, or None.
        subcommand: For HEALTHCHECK only, "CMD" or "NONE" (args is then
            the command after CMD).
    """

    form: str
    json: tuple[str, ...] | None
    shell: ShellText | None = None
    subcommand: str = ""


@dataclass(frozen=True)
class Instruction:
    """One instruction of a Dockerfile.

    Attributes:
        keyword: The keyword as written (case kept).
        flags: The flags.
        args: The text after the keyword and flags, with continuations
            joined and comments inside dropped.
        at: The place of the keyword.
        args_at: The place where the arguments start.
        command: How the instruction gives its command.
        heredocs: The here-documents.
        onbuild: The trigger of an ONBUILD, or None.
        end_line: The last line of the instruction.
    """

    keyword: str
    flags: tuple[Flag, ...]
    args: str
    at: Position
    args_at: Position
    command: CommandForm
    heredocs: tuple[Heredoc, ...] = ()
    onbuild: Instruction | None = None
    end_line: int = 0

    @property
    def name(self) -> str:
        """Give the keyword in upper case.

        Returns:
            The keyword in upper case.
        """
        return self.keyword.upper()

    @property
    def line(self) -> int:
        """Give the line of the keyword.

        Returns:
            The line.
        """
        return self.at.line

    @property
    def column(self) -> int:
        """Give the column of the keyword.

        Returns:
            The column.
        """
        return self.at.column

    @property
    def args_line(self) -> int:
        """Give the line where the arguments start.

        Returns:
            The line.
        """
        return self.args_at.line

    @property
    def args_column(self) -> int:
        """Give the column where the arguments start.

        Returns:
            The column.
        """
        return self.args_at.column

    @property
    def form(self) -> str:
        """Give the form of the command.

        Returns:
            "exec", "shell", or "" for no command form.
        """
        return self.command.form

    @property
    def json(self) -> tuple[str, ...] | None:
        """Give the array of an exec form.

        Returns:
            The strings, or None.
        """
        return self.command.json

    @property
    def shell(self) -> ShellText | None:
        """Give the shell text of a shell form.

        Returns:
            The shell text, or None.
        """
        return self.command.shell

    @property
    def subcommand(self) -> str:
        """Give the HEALTHCHECK subcommand.

        Returns:
            "CMD" or "NONE" for HEALTHCHECK, else "".
        """
        return self.command.subcommand


@dataclass(frozen=True)
class Comment:
    """A comment line.

    Attributes:
        text: The text of the comment.
        line: The line.
    """

    text: str
    line: int


@dataclass(frozen=True)
class Directive:
    """A parser directive such as `# syntax=docker/dockerfile:1`.

    Attributes:
        name: The name in lower case.
        value: The value.
        line: The line.
    """

    name: str
    value: str
    line: int


@dataclass(frozen=True)
class Stage:
    """A build stage.

    Attributes:
        index: The place of the stage, from 0.
        name: The name, lower-cased as Docker does, or None.
        base: The reference as written after FROM (flags removed).
        from_instruction: The FROM instruction.
        instructions: The instructions after the FROM, in order.
        is_final: Whether it is the last stage.
    """

    index: int
    name: str | None
    base: str
    from_instruction: Instruction
    instructions: tuple[Instruction, ...]
    is_final: bool = False


@dataclass(frozen=True)
class Dockerfile:
    """A parsed Dockerfile.

    Attributes:
        directives: The parser directives.
        comments: The comments.
        preamble: The instructions before the first FROM.
        stages: The build stages.
        instructions: Every instruction in file order, FROM included.
        ended_with_newline: Whether the last line ends with a line
            feed.
    """

    directives: tuple[Directive, ...]
    comments: tuple[Comment, ...]
    preamble: tuple[Instruction, ...]
    stages: tuple[Stage, ...]
    instructions: tuple[Instruction, ...]
    ended_with_newline: bool = True
