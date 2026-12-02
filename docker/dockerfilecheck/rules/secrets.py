"""SEC: secrets are never in the image, its history or its layers (standard section 11; SEC-001 to SEC-006).
A finding names the instruction, the variable, the flag or the fact, and never a value, a URL or a command: the verdict
goes to terminals, CI logs and the model (design section 6). A rule here says where; the text, reason and fix are in rules.json."""
from ..parser.tree import Instruction
from ..sensitive import has_url_credentials, is_literal, is_secret_path, is_sensitive
from ..shellfacts import call, commands
from ..sources import SourceFile
from ..stages import declarations
from ..standard import SECRET_FILE_NAMES, SECRET_FILE_PREFIXES, SECRET_FILE_SUFFIXES
from .base import Finding, InstructionRule, Outcome, RunRule, TreeRule
from .copying import copy_sources

COMMAND_INSTRUCTIONS = ("RUN", "CMD", "ENTRYPOINT", "HEALTHCHECK")
HEADERS = ("authorization:", "x-api-key:", "x-auth-token:")
MYSQL_PROGRAMS = ("mysql", "mysqladmin", "mysqldump")


def at_instruction(instruction: Instruction, text: str) -> Finding:
    return Finding(instruction.line, instruction.column, text)


class Sec001(InstructionRule):
    rule_id = "DKF-SEC-001"
    keyword = ("ENV", "ARG")
    include_preamble = True

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        found = []
        for name, value in declarations(instruction):
            if not is_sensitive(name):
                continue
            if instruction.name == "ENV" and value is not None and is_secret_path(value):
                continue
            found.append(at_instruction(instruction, f"{instruction.name} {name} has a sensitive name"))
        return Outcome(True, found)


class Sec002(TreeRule):
    rule_id = "DKF-SEC-002"

    def check_tree(self, dockerfile, source: SourceFile) -> Outcome:
        if not dockerfile.instructions:
            return Outcome()
        return Outcome(True, [at_instruction(i, f"{i.name} has a URL that carries a user and password")
                              for i in dockerfile.instructions if has_url_credentials(i.args)])


def is_secrets_file(path: str) -> bool:
    name = path.rstrip("/").rsplit("/", 1)[-1]
    return name in SECRET_FILE_NAMES or name.endswith(SECRET_FILE_SUFFIXES) or name.startswith(SECRET_FILE_PREFIXES)


class Sec003(InstructionRule):
    rule_id = "DKF-SEC-003"
    keyword = ("COPY", "ADD")

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if any(flag.name == "from" for flag in instruction.flags):
            return Outcome(True)
        if any(is_secrets_file(path) for path in copy_sources(instruction)):
            return Outcome(True, [at_instruction(instruction, f"{instruction.name} copies a secrets file")])
        return Outcome(True)


class Sec004(RunRule):
    rule_id = "DKF-SEC-004"

    def check_run(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        return Outcome(True, [Finding(c.line, c.column, "this RUN sets a password")
                              for c in commands(instruction) if call(c)[0] in ("chpasswd", "passwd")])


def literal_secret_word(word: str) -> str:
    """A description of what is wrong with a command word, or "" when nothing is: a `NAME=value` or `--name=value` with a
    sensitive name and a literal value, a literal token in a header, or `-pPASSWORD` attached to a mysql option."""
    return _literal_assignment(word) or _literal_header(word)


def _literal_assignment(word: str) -> str:
    """`NAME=value` or `--name=value` with a sensitive name and a literal value."""
    name, equals, value = word.lstrip("-").partition("=")
    if equals and all(c.isalnum() or c in "_-." for c in name) and is_sensitive(name.replace("-", "_")) and is_literal(value):
        return f"{name} is set to a literal value on a command line"
    return ""


def _literal_header(word: str) -> str:
    """A header with a literal token, such as `Authorization: Bearer abc`."""
    lowered = word.lower()
    for header in HEADERS:
        if lowered.startswith(header):
            token = word[len(header):].split()
            if token and is_literal(token[-1]):
                return f"the {word[:len(header) - 1]} header carries a literal token"
    return ""


class Sec005(InstructionRule):
    rule_id = "DKF-SEC-005"
    keyword = COMMAND_INSTRUCTIONS

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        found = []
        for command in commands(instruction):
            found += [Finding(command.line, command.column, problem) for problem in map(literal_secret_word, command.words) if problem]
            program, arguments = call(command)
            if mysql_literal_password(program, arguments):
                found.append(Finding(command.line, command.column, f"{program} -p carries a literal password"))
        return Outcome(True, found)


def mysql_literal_password(program: str, arguments) -> bool:
    """A mysql program given `-pPASSWORD`, the password attached to the option."""
    return program in MYSQL_PROGRAMS and any(a.startswith("-p") and len(a) > 2 and not a.startswith("--") and is_literal(a[2:])
                                             for a in arguments)


# SEC-006: what switches verification off. (program, a word among the arguments, what it is).
SWITCHES = (
    ("curl", ("--insecure",), "curl --insecure"),
    ("wget", ("--no-check-certificate",), "wget --no-check-certificate"),
    ("pip", ("--trusted-host",), "pip --trusted-host"),
    ("apt-get", ("--allow-unauthenticated",), "apt-get --allow-unauthenticated"),
)
ENVIRONMENT = (("GIT_SSL_NO_VERIFY", None), ("NODE_TLS_REJECT_UNAUTHORIZED", "0"), ("PYTHONHTTPSVERIFY", "0"))


def is_short_cluster_with_k(argument: str) -> bool:
    """`-k` or a cluster such as `-sk` or `-fsSLk` (curl's short options), not `--insecure` and not a long option."""
    return argument.startswith("-") and not argument.startswith("--") and argument[1:].isalpha() and len(argument) <= 7 and "k" in argument[1:]


def switched_off(program: str, arguments) -> str:
    what = _long_switch(program, arguments)
    if what:
        return what
    check = PROGRAM_SWITCHES.get(program)
    return check(arguments, [a.lower() for a in arguments]) if check else ""


def _long_switch(program: str, arguments) -> str:
    for name, words, what in SWITCHES:
        if program == name and any(a == w or a.startswith(w + "=") for a in arguments for w in words):
            return what
    return ""


def _curl_k(arguments, lowered) -> str:
    return "curl -k" if any(is_short_cluster_with_k(a) for a in arguments) else ""


def _git_no_verify(arguments, lowered) -> str:
    return "git http.sslVerify=false" if "http.sslverify=false" in lowered else ""


def _npm_no_strict_ssl(arguments, lowered) -> str:
    pairs = zip(lowered, lowered[1:])
    return "npm strict-ssl false" if "strict-ssl=false" in lowered or any(a == "strict-ssl" and b == "false" for a, b in pairs) else ""


def _ssh_no_host_check(arguments, lowered) -> str:
    return "ssh StrictHostKeyChecking=no" if any("stricthostkeychecking=no" in a for a in lowered) else ""


# The programs with a switch of their own besides SWITCHES: program -> check(arguments, lowered arguments).
PROGRAM_SWITCHES = {"curl": _curl_k, "git": _git_no_verify, "npm": _npm_no_strict_ssl, "ssh": _ssh_no_host_check}


def environment_switch(name: str, value) -> str:
    for wanted, needed in ENVIRONMENT:
        if name == wanted and (needed is None or value == needed):
            return name
    return ""


class Sec006(InstructionRule):
    rule_id = "DKF-SEC-006"
    keyword = ("RUN", "ENV")

    def check_instruction(self, instruction, stage, dockerfile, source: SourceFile) -> Outcome:
        if instruction.name == "ENV":
            return Outcome(True, [at_instruction(instruction, f"ENV {name} switches verification off")
                                  for name, value in declarations(instruction) if environment_switch(name, value)])
        found = []
        for command in commands(instruction):
            found += self._command_findings(command)
        return Outcome(True, found)

    @staticmethod
    def _command_findings(command) -> list:
        """A variable that switches verification off set on the command, then a switch among its arguments."""
        found = []
        for word in command.words:
            name, equals, value = word.partition("=")
            if equals and environment_switch(name, value):
                found.append(Finding(command.line, command.column, f"{name} switches verification off"))
        program, arguments = call(command)
        what = switched_off(program, arguments)
        if what:
            found.append(Finding(command.line, command.column, f"{what} switches verification off"))
        return found
