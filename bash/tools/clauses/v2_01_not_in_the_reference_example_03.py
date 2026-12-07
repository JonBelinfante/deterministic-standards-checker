# python-kind: library
"""Clauses of v2_01_not_in_the_reference_example, part 3."""

__all__ = ["CLAUSES"]

SEC_002 = "SEC-002"
SAFE_CURL = "safe-curl"
NO_FAIL_NO_TIMEOUT = "no-fail-no-timeout"
SEC_003 = "SEC-003"
ORDINARY_MODES = "ordinary-modes"
N_777 = "777"
SEC_007 = "SEC-007"
CHECKED = "checked"
STRICT_NO = "strict-no"
STX_101 = "STX-101"
A_COMMAND = "a-command"
AN_EXECUTABLE_IS_NOT_CHECKED_BY_TH = (
    "An executable is not checked by this rule."
)
EXECUTABLES_ARE_EXEMPT = "executables-are-exempt"
STX_102 = "STX-102"
SET_AND_TRAP = "set-and-trap"
STX_103 = "STX-103"
NO_PREFIX = "no-prefix"
SUB_003 = "SUB-003"
JOB_WITH_WAIT_IN_AN_IF = "job-with-wait-in-an-if"
PLAIN_WAIT = "plain-wait"
SUB_005 = "SUB-005"
LAST_COMMAND_OF_MAIN = "last-command-of-main"
TIR_003 = "TIR-003"
SMALL_LOG = "small-log"

CLAUSES = [
    # SEC-002: `curl` and `wget` carry a time limit and check
    # certificates.
    (
        SEC_002, 0,
        "`curl` without `--fail` and `--max-time` is reported twice, once "
        "for each.",
        SAFE_CURL,
        NO_FAIL_NO_TIMEOUT,
    ),
    (
        SEC_002, 0,
        "`curl --insecure` is reported.",
        SAFE_CURL,
        "insecure",
    ),
    (
        SEC_002, 0,
        "`-k`, alone or in a bundle of short options, is reported.",
        SAFE_CURL,
        "short-k",
    ),
    (
        SEC_002, 0,
        "Short options `-f` and `-m` count as `--fail` and `--max-time`.",
        "bundled-short-options",
        NO_FAIL_NO_TIMEOUT,
    ),
    (
        SEC_002, 0,
        "`--max-time=5` written with an equals sign counts.",
        "long-option-with-equals",
        NO_FAIL_NO_TIMEOUT,
    ),
    (
        SEC_002, 0,
        "`curl` behind a wrapper such as `command` is checked.",
        SAFE_CURL,
        "through-a-wrapper",
    ),
    (
        SEC_002, 0,
        "`wget` without `--timeout`, or with `--no-check-certificate`, is "
        "reported.",
        "wget-with-timeout",
        "wget",
    ),
    (
        SEC_002, 0,
        "Commands other than `curl` and `wget` are not checked.",
        "other-commands",
        NO_FAIL_NO_TIMEOUT,
    ),
    (
        SEC_002, 0,
        "`--fail-with-body`, `--max-time=5`, `wget -T`, `wget --timeout=5` "
        "and a bundle such as `-fsSm` are accepted.",
        "accepted-spellings",
        NO_FAIL_NO_TIMEOUT,
    ),
    # SEC-003: no world-writable modes in `chmod`.
    (
        SEC_003, 0,
        "The octal mode `777` is reported.",
        ORDINARY_MODES,
        N_777,
    ),
    (
        SEC_003, 0,
        "`666` and the symbolic `a+w` are reported.",
        ORDINARY_MODES,
        "666-and-a-plus-w",
    ),
    (
        SEC_003, 0,
        "The symbolic `o+w` is reported.",
        ORDINARY_MODES,
        "o-plus-w",
    ),
    (
        SEC_003, 0,
        "A symbolic clause that sets with `=`, such as `a=rwx`, is reported.",
        ORDINARY_MODES,
        "equals-form",
    ),
    (
        SEC_003, 0,
        "The mode is found after options such as `-v` and `--`.",
        ORDINARY_MODES,
        "option-before-mode",
    ),
    (
        SEC_003, 0,
        "A mode with the sticky bit, `1777`, is still world-writable and is "
        "reported.",
        ORDINARY_MODES,
        "sticky-bit-with-world-write",
    ),
    (
        SEC_003, 0,
        "Write permission for the group or owner only is accepted.",
        "write-for-the-group-only",
        N_777,
    ),
    (
        SEC_003, 0,
        "A mode held in a variable cannot be judged and is not reported.",
        "mode-from-a-variable",
        N_777,
    ),
    (
        SEC_003, 0,
        "A script that never runs `chmod` has nothing to check.",
        "no-chmod",
        N_777,
    ),
    (
        SEC_003, 0,
        "The last digit decides: 2, 3, 6 or 7 is reported, with or without a "
        "leading digit.",
        ORDINARY_MODES,
        "last-digit-decides",
    ),
    (
        SEC_003, 0,
        "`ugo+w`, `go+w`, `o+rw` and `a+rwx` are reported.",
        ORDINARY_MODES,
        "symbolic-forms",
    ),
    (
        SEC_003, 0,
        "`644`, `750`, `+w`, `u+w`, `g+w`, `o-w` and `-w` are accepted.",
        "modes-without-a-world-write",
        "symbolic-forms",
    ),
    # SEC-007: `ssh` and `scp` keep host-key checking on.
    (
        SEC_007, 0,
        "`StrictHostKeyChecking=no` is reported.",
        CHECKED,
        STRICT_NO,
    ),
    (
        SEC_007, 0,
        "`UserKnownHostsFile=/dev/null` is reported.",
        CHECKED,
        "known-hosts-null",
    ),
    (
        SEC_007, 0,
        "The option joined to `-o`, as in `-oStrictHostKeyChecking=no`, is "
        "reported.",
        CHECKED,
        "joined-option",
    ),
    (
        SEC_007, 0,
        "The option inside quotes is reported.",
        CHECKED,
        "quoted-option",
    ),
    (
        SEC_007, 0,
        "`StrictHostKeyChecking=accept-new` is not banned.",
        "accept-new-is-not-banned",
        STRICT_NO,
    ),
    (
        SEC_007, 0,
        "Commands other than `ssh` and `scp` are not checked.",
        "other-commands",
        STRICT_NO,
    ),
    # STX-101: a library's top level holds only functions and `readonly`
    # constants.
    (
        STX_101, 0,
        "A command at the top level of a library is reported.",
        "functions-and-constants",
        A_COMMAND,
    ),
    (
        STX_101, 0,
        "A variable that is not `readonly` at the top level of a library is "
        "reported.",
        "functions-and-constants",
        "mutable-variable",
    ),
    (
        STX_101, 0,
        AN_EXECUTABLE_IS_NOT_CHECKED_BY_TH,
        EXECUTABLES_ARE_EXEMPT,
        A_COMMAND,
    ),
    (
        STX_101, 0,
        "The file `runtime.sh` may declare state and import a value from the "
        "environment at its top level (decision 023).",
        "runtime",
        A_COMMAND,
    ),
    # STX-102: a library never calls `set`, `exit` or `trap` at the top
    # level.
    (
        STX_102, 0,
        "`set` and `trap` at the top level of a library are reported.",
        "no-set-exit-trap",
        SET_AND_TRAP,
    ),
    (
        STX_102, 0,
        "`exit` inside a branch at the top level of a library is reported.",
        "no-set-exit-trap",
        "exit-in-a-top-level-branch",
    ),
    (
        STX_102, 0,
        "The same commands inside a function are accepted.",
        "set-inside-a-function",
        SET_AND_TRAP,
    ),
    (
        STX_102, 0,
        "`exit` inside a function nested in a top-level `if` is accepted.",
        "nested-function-is-not-top-level",
        "exit-in-a-top-level-branch",
    ),
    (
        STX_102, 0,
        AN_EXECUTABLE_IS_NOT_CHECKED_BY_TH,
        EXECUTABLES_ARE_EXEMPT,
        SET_AND_TRAP,
    ),
    # STX-103: library functions carry the namespace prefix
    # `lib_name::`.
    (
        STX_103, 0,
        "A library function with no prefix is reported.",
        "string-utils",
        NO_PREFIX,
    ),
    (
        STX_103, 0,
        "A prefix that is not the file's name is reported.",
        "string-utils",
        "wrong-prefix",
    ),
    (
        STX_103, 0,
        "A prefix written with the hyphens of the file name is accepted.",
        "text-tools",
        NO_PREFIX,
    ),
    (
        STX_103, 0,
        AN_EXECUTABLE_IS_NOT_CHECKED_BY_TH,
        EXECUTABLES_ARE_EXEMPT,
        NO_PREFIX,
    ),
    (
        STX_103, 0,
        "The functions of `runtime.sh` have plain names (decision 023).",
        "runtime",
        NO_PREFIX,
    ),
    # SUB-003: a background job is collected with `pid=$!` and `wait`.
    (
        SUB_003, 0,
        "A background job not followed by `pid=$!` is reported.",
        JOB_WITH_WAIT_IN_AN_IF,
        "job-alone",
    ),
    (
        SUB_003, 0,
        "A plain `wait \"${pid}\"` statement, whose status is thrown away, "
        "is reported.",
        JOB_WITH_WAIT_IN_AN_IF,
        PLAIN_WAIT,
    ),
    (
        SUB_003, 0,
        "A `pid` that is not declared `local` is reported.",
        JOB_WITH_WAIT_IN_AN_IF,
        "pid-not-local",
    ),
    (
        SUB_003, 0,
        "A `pid` declared `local` only after the job starts is reported.",
        JOB_WITH_WAIT_IN_AN_IF,
        "pid-declared-after-the-job",
    ),
    (
        SUB_003, 0,
        "Waiting for a different pid does not collect this job.",
        JOB_WITH_WAIT_IN_AN_IF,
        "wait-for-another-job-does-not-count",
    ),
    (
        SUB_003, 0,
        "A bare `wait` and `nohup` are reported.",
        JOB_WITH_WAIT_IN_AN_IF,
        "bare-wait-and-nohup",
    ),
    (
        SUB_003, 0,
        "`coproc` is reported.",
        JOB_WITH_WAIT_IN_AN_IF,
        "coproc",
    ),
    (
        SUB_003, 0,
        "A `wait` that is the condition of an `if` uses its status.",
        JOB_WITH_WAIT_IN_AN_IF,
        PLAIN_WAIT,
    ),
    (
        SUB_003, 0,
        "A `wait` on the left of `||` uses its status.",
        "wait-before-or",
        PLAIN_WAIT,
    ),
    (
        SUB_003, 0,
        "A `wait` that is the condition of a `while` uses its status.",
        "wait-as-a-while-condition",
        PLAIN_WAIT,
    ),
    (
        SUB_003, 0,
        "A script with no background job has nothing to check.",
        "no-background-job",
        "job-alone",
    ),
    (
        SUB_003, 0,
        "`disown` is reported.",
        JOB_WITH_WAIT_IN_AN_IF,
        "disown",
    ),
    # SUB-005: `exec` appears only as the last command of `main`.
    (
        SUB_005, 0,
        "`exec` that is not the last command of `main` is reported.",
        LAST_COMMAND_OF_MAIN,
        "not-last",
    ),
    (
        SUB_005, 0,
        "`exec` in a function other than `main` is reported.",
        LAST_COMMAND_OF_MAIN,
        "other-function",
    ),
    (
        SUB_005, 0,
        "`exec` used only to open a file descriptor is reported.",
        LAST_COMMAND_OF_MAIN,
        "redirect-only-exec",
    ),
    (
        SUB_005, 0,
        "`exec` inside a branch of `main` is not the last command and is "
        "reported.",
        LAST_COMMAND_OF_MAIN,
        "exec-inside-a-branch-of-main-is-not-last",
    ),
    (
        SUB_005, 0,
        "`exec` behind a wrapper such as `env` is reported.",
        LAST_COMMAND_OF_MAIN,
        "exec-with-a-wrapper",
    ),
    (
        SUB_005, 0,
        "The word `exec` written as text is not a command.",
        "exec-written-as-text",
        "not-last",
    ),
    # TIR-003: a small script uses the small log.
    (
        TIR_003, 0,
        "A small script without the `RUN_LOG` constant is reported.",
        SMALL_LOG,
        "no-run-log-constant",
    ),
    (
        TIR_003, 0,
        "A small script that uses the full form of `log` is reported.",
        SMALL_LOG,
        "full-log-in-a-small-script",
    ),
    (
        TIR_003, 0,
        "A small script whose `RUN_LOG` is not the small-log form is "
        "reported.",
        SMALL_LOG,
        "wrong-run-log-form",
    ),
]
