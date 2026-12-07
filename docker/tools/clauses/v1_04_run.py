# python-kind: library
"""Clauses for the RUN rules.

RUN clauses (standard section 10): (rule, 0, what the clause says, pass
case, fail case).
"""

__all__ = ["CLAUSES"]

RUN_001 = "RUN-001"
RUN_002 = "RUN-002"
NO_BRANCHES = "no-branches"
RUN_003 = "RUN-003"
RUN_004 = "RUN-004"
RUN_008 = "RUN-008"
CURL_WITHOUT_CHECK = "curl-without-check"
RUN_009 = "RUN-009"

CLAUSES = [
    (
        RUN_001, 0,
        "At most five commands",
        "five-commands",
        "six-commands",
    ),
    (
        RUN_001, 0,
        "&&, ||, ; and | all count",
        "five-with-pipe-and-semicolon",
        "six-with-pipe-and-semicolon",
    ),
    (
        RUN_001, 0,
        "A command inside $(...) counts",
        "substitution-within-limit",
        "substitution-over-limit",
    ),
    (
        RUN_001, 0,
        "The exec form is one command",
        "exec-form",
        "six-commands",
    ),
    (
        RUN_002, 0,
        "No if",
        NO_BRANCHES,
        "if-branch",
    ),
    (
        RUN_002, 0,
        "No for",
        "keyword-in-quotes",
        "for-loop",
    ),
    (
        RUN_002, 0,
        "No while",
        "keyword-as-argument",
        "while-loop",
    ),
    (
        RUN_002, 0,
        "No until",
        NO_BRANCHES,
        "until-loop",
    ),
    (
        RUN_002, 0,
        "No case",
        NO_BRANCHES,
        "case-branch",
    ),
    (
        RUN_002, 0,
        "No function definition",
        NO_BRANCHES,
        "function-definition",
    ),
    (
        RUN_003, 0,
        "No here-document in a RUN",
        "no-heredoc",
        "run-heredoc",
    ),
    (
        RUN_003, 0,
        "A COPY here-document is data and is not affected",
        "copy-heredoc",
        "run-heredoc",
    ),
    (
        RUN_003, 0,
        "<<- is a here-document and <<< is not",
        "here-string",
        "run-heredoc-dash",
    ),
    (
        RUN_004, 0,
        "A pipe into sha256sum is allowed; into sh it is not",
        "pipe-into-sha256sum",
        "curl-pipe-sh",
    ),
    (
        RUN_004, 0,
        "A pipe into tar is allowed; into bash it is not",
        "pipe-into-tar",
        "wget-pipe-bash",
    ),
    (
        RUN_004, 0,
        "A shell is recognised with its path; a pipe in quotes is not a pipe",
        "pipe-in-quotes",
        "pipe-into-sh-with-path",
    ),
    (
        "RUN-005", 0,
        "No eval",
        "no-eval",
        "eval",
    ),
    (
        "RUN-005", 0,
        "eval inside $(...) is found; the word in quotes is not",
        "word-eval-in-quotes",
        "eval-in-substitution",
    ),
    (
        "RUN-006", 0,
        "No sudo",
        "no-sudo",
        "sudo",
    ),
    (
        "RUN-006", 0,
        "sudo after && is found; the word in quotes is not",
        "sudo-in-quotes",
        "sudo-after-and",
    ),
    (
        "RUN-007", 0,
        "No cd in a RUN",
        "no-cd",
        "cd-in-run",
    ),
    (
        "RUN-007", 0,
        "WORKDIR is used instead; cd after && is found",
        "workdir-instead",
        "cd-after-and",
    ),
    (
        RUN_008, 0,
        "A download is checked with sha256sum in the same RUN",
        "curl-and-sha256sum",
        CURL_WITHOUT_CHECK,
    ),
    (
        RUN_008, 0,
        "sha512sum counts too",
        "curl-and-sha512sum",
        CURL_WITHOUT_CHECK,
    ),
    (
        RUN_008, 0,
        "gpg --verify counts; gpg alone does not",
        "wget-and-gpg-verify",
        "gpg-without-verify",
    ),
    (
        RUN_008, 0,
        "wget is a fetch",
        "wget-and-gpg-verify",
        "wget-without-check",
    ),
    (
        RUN_008, 0,
        "A package named curl is not a fetch",
        "package-named-curl",
        CURL_WITHOUT_CHECK,
    ),
    (
        RUN_009, 0,
        "A pipe comes after a SHELL with -o pipefail",
        "pipe-with-pipefail-shell",
        "pipe-without-pipefail",
    ),
    (
        RUN_009, 0,
        "The SHELL of the stage it is built from counts",
        "pipefail-from-base-stage",
        "shell-without-pipefail",
    ),
    (
        RUN_009, 0,
        "A RUN with no pipe needs no SHELL",
        "no-pipe",
        "pipe-without-pipefail",
    ),
    (
        RUN_009, 0,
        "The SHELL must come before the RUN",
        "shell-before-run",
        "shell-after-run",
    ),
    (
        RUN_009, 0,
        "A SHELL in an unrelated stage does not count",
        "shell-before-run",
        "pipefail-in-another-stage",
    ),
]
