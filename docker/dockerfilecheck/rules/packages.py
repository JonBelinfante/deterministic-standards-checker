"""PKG: packages are installed in a way that is small, repeatable and cached correctly (standard section 7; PKG-001 to PKG-007).
Each rule is applicable when a `RUN` runs the tool it is about. A rule here says where; the text, reason and fix are in rules.json."""
from typing import List, Tuple

from ..shellfacts import calls, operands
from ..parser.tree import Instruction
from .base import Finding, Outcome, RunRule

LISTS = "/var/lib/apt/lists"
# Options of `pip install` and `go install` that take the next word as their value, so it is not a package.
PIP_VALUE_OPTIONS = ("-r", "--requirement", "-c", "--constraint", "-e", "--editable", "-i", "--index-url", "--extra-index-url",
                     "-f", "--find-links", "-t", "--target", "--prefix", "--root", "--cache-dir", "--trusted-host",
                     "--platform", "--python-version", "--implementation", "--abi", "--progress-bar", "--src")
NPM_VALUE_OPTIONS = ("--prefix", "--registry", "--workspace", "-w", "--loglevel", "--userconfig", "--cache")
GO_VALUE_OPTIONS = ("-tags", "-ldflags", "-gcflags", "-asmflags", "-gccgoflags", "-mod", "-modfile", "-overlay", "-p", "-pkgdir",
                    "-C", "-installsuffix", "-buildmode", "-compiler", "-toolexec", "-pgo")
UNPINNED_GO_VERSIONS = ("latest", "upgrade", "patch")


def at(command, text: str) -> Finding:
    return Finding(command.line, command.column, text)


def apt_installs(instruction: Instruction) -> List[Tuple]:
    return [(command, args) for command, args in calls(instruction, "apt-get") if "install" in args]


class Pkg001(RunRule):
    rule_id = "DKF-PKG-001"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        installs = apt_installs(instruction)
        return Outcome(bool(installs), [at(command, "apt-get install has no --no-install-recommends")
                                        for command, args in installs if "--no-install-recommends" not in args])


class Pkg002(RunRule):
    rule_id = "DKF-PKG-002"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        installs = apt_installs(instruction)
        if not installs:
            return Outcome()
        removes = any(word.startswith(LISTS) for _, args in calls(instruction, "rm") for word in args)
        if removes:
            return Outcome(True)
        return Outcome(True, [at(installs[0][0], f"this RUN runs apt-get install and does not remove {LISTS}")])


class Pkg003(RunRule):
    rule_id = "DKF-PKG-003"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        updates = [command for command, args in calls(instruction, "apt-get") if "update" in args]
        if not updates:
            return Outcome()
        if apt_installs(instruction):
            return Outcome(True)
        return Outcome(True, [at(updates[0], "apt-get update is not in the same RUN as an apt-get install")])


class Pkg004(RunRule):
    rule_id = "DKF-PKG-004"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        found = []
        installs = [(command, args) for command, args in calls(instruction, "pip") if args[:1] == ("install",)]
        for command, args in installs:
            for word in operands(args[1:], PIP_VALUE_OPTIONS):
                if "/" not in word and not word.startswith(".") and "==" not in word:
                    found.append(at(command, "pip install names a package that is not pinned with =="))
                    break
        return Outcome(bool(installs), found)


class Pkg005(RunRule):
    rule_id = "DKF-PKG-005"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        npm = [(command, args) for command, args in calls(instruction, "npm") if args[:1] and args[0] in ("install", "i", "ci")]
        found = [at(command, "npm install is used, not npm ci") for command, args in npm
                 if args[0] != "ci" and not operands(args[1:], NPM_VALUE_OPTIONS)]
        return Outcome(bool(npm), found)


class Pkg006(RunRule):
    rule_id = "DKF-PKG-006"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        adds = [(command, args) for command, args in calls(instruction, "apk") if "add" in args]
        return Outcome(bool(adds), [at(command, "apk add has no --no-cache") for command, args in adds if "--no-cache" not in args])


class Pkg007(RunRule):
    rule_id = "DKF-PKG-007"

    def check_run(self, instruction, stage, dockerfile, source) -> Outcome:
        found = []
        goes = calls(instruction, "go")
        judged = [(command, args) for command, args in goes if args[:1] in (("install",), ("get",))]
        for command, args in judged:
            finding = self._finding(command, args)
            if finding is not None:
                found.append(finding)
        return Outcome(bool(judged), found)

    @staticmethod
    def _finding(command, args):
        """`go get`, or a `go install` of a module with no version or with `latest`; a path is the project itself."""
        if args[0] == "get":
            return at(command, "go get is used in a build")
        for word in operands(args[1:], GO_VALUE_OPTIONS):
            if word.startswith((".", "/")):
                continue
            version = word.partition("@")[2]
            if not version or version in UNPINNED_GO_VERSIONS:
                return at(command, "go install names no version, or latest")
        return None
