"""RUN: the shell in a RUN stays simple (standard section 10; RUN-001 to RUN-009). Anything that is not simple belongs in a
script checked by the Bash checker. A rule here says where; the text, reason and fix are in rules.json.
A finding names the construct, never the command text."""
from ..shellfacts import calls, call, commands, constructs, has_pipe, has_pipefail, pipes, program
from ..stages import effective_shell
from ..standard import COMMAND_LIMIT, SHELL_NAMES
from .base import Finding, Outcome, RunRule

VERIFIERS = ("sha256sum", "sha512sum")
FETCHERS = ("curl", "wget")
BRANCHES = ("if", "for", "while", "until", "case", "function", "definition")


def at(command, text: str) -> Finding:
    return Finding(command.line, command.column, text)


class Run001(RunRule):
    rule_id = "DKF-RUN-001"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        count = len(commands(instruction))
        if count <= COMMAND_LIMIT:
            return Outcome(True)
        return Outcome(True, [Finding(instruction.line, instruction.column,
                                      f"this RUN chains {count} commands; the limit is {COMMAND_LIMIT}")])


class Run002(RunRule):
    rule_id = "DKF-RUN-002"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        found = []
        if instruction.shell is not None:
            for construct in instruction.shell.constructs:
                if construct.name in BRANCHES:
                    what = "a function definition" if construct.name == "definition" else f"`{construct.name}`"
                    found.append(Finding(construct.line, construct.column, f"this RUN has {what}"))
        return Outcome(True, found)


class Run003(RunRule):
    rule_id = "DKF-RUN-003"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        found = []
        if instruction.shell is not None:
            found = [Finding(c.line, c.column, "this RUN has a here-document") for c in instruction.shell.constructs
                     if c.name == "heredoc"]
        return Outcome(True, found)


class Run004(RunRule):
    rule_id = "DKF-RUN-004"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        found = [at(right, "a pipe runs its input in a shell") for _, right in pipes(instruction)
                 if program(right) in SHELL_NAMES]
        return Outcome(has_pipe(instruction), found)


def _named(instruction, name: str):
    return [command for command in commands(instruction) if call(command)[0] == name]


class Run005(RunRule):
    rule_id = "DKF-RUN-005"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        return Outcome(True, [at(command, "this RUN uses eval") for command in _named(instruction, "eval")])


class Run006(RunRule):
    rule_id = "DKF-RUN-006"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        return Outcome(True, [at(command, "this RUN uses sudo") for command in _named(instruction, "sudo")])


class Run007(RunRule):
    rule_id = "DKF-RUN-007"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        return Outcome(True, [at(command, "this RUN uses cd; use WORKDIR") for command in _named(instruction, "cd")])


class Run008(RunRule):
    rule_id = "DKF-RUN-008"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        fetches = [command for name in FETCHERS for command, _ in calls(instruction, name)]
        if not fetches:
            return Outcome()
        verified = any(calls(instruction, name) for name in VERIFIERS) or any(
            "--verify" in args for _, args in calls(instruction, "gpg"))
        if verified:
            return Outcome(True)
        first = min(fetches, key=lambda command: (command.line, command.column))
        return Outcome(True, [at(first, "this RUN fetches a file and does not verify it")])


class Run009(RunRule):
    rule_id = "DKF-RUN-009"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        pairs = pipes(instruction)
        if not pairs:
            return Outcome()
        if has_pipefail(effective_shell(dockerfile, stage, instruction)):
            return Outcome(True)
        left = pairs[0][0]
        return Outcome(True, [at(left, "this RUN has a pipe and no SHELL with -o pipefail comes before it")])
