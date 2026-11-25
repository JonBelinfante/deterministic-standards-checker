"""RUN clauses (standard section 10): (rule, 0, what the clause says, pass case, fail case)."""
CLAUSES = [
    ("RUN-001", 0, "At most five commands", "five-commands", "six-commands"),
    ("RUN-001", 0, "&&, ||, ; and | all count", "five-with-pipe-and-semicolon", "six-with-pipe-and-semicolon"),
    ("RUN-001", 0, "A command inside $(...) counts", "substitution-within-limit", "substitution-over-limit"),
    ("RUN-001", 0, "The exec form is one command", "exec-form", "six-commands"),

    ("RUN-002", 0, "No if", "no-branches", "if-branch"),
    ("RUN-002", 0, "No for", "keyword-in-quotes", "for-loop"),
    ("RUN-002", 0, "No while", "keyword-as-argument", "while-loop"),
    ("RUN-002", 0, "No until", "no-branches", "until-loop"),
    ("RUN-002", 0, "No case", "no-branches", "case-branch"),
    ("RUN-002", 0, "No function definition", "no-branches", "function-definition"),

    ("RUN-003", 0, "No here-document in a RUN", "no-heredoc", "run-heredoc"),
    ("RUN-003", 0, "A COPY here-document is data and is not affected", "copy-heredoc", "run-heredoc"),
    ("RUN-003", 0, "<<- is a here-document and <<< is not", "here-string", "run-heredoc-dash"),

    ("RUN-004", 0, "A pipe into sha256sum is allowed; into sh it is not", "pipe-into-sha256sum", "curl-pipe-sh"),
    ("RUN-004", 0, "A pipe into tar is allowed; into bash it is not", "pipe-into-tar", "wget-pipe-bash"),
    ("RUN-004", 0, "A shell is recognised with its path; a pipe in quotes is not a pipe", "pipe-in-quotes", "pipe-into-sh-with-path"),

    ("RUN-005", 0, "No eval", "no-eval", "eval"),
    ("RUN-005", 0, "eval inside $(...) is found; the word in quotes is not", "word-eval-in-quotes", "eval-in-substitution"),

    ("RUN-006", 0, "No sudo", "no-sudo", "sudo"),
    ("RUN-006", 0, "sudo after && is found; the word in quotes is not", "sudo-in-quotes", "sudo-after-and"),

    ("RUN-007", 0, "No cd in a RUN", "no-cd", "cd-in-run"),
    ("RUN-007", 0, "WORKDIR is used instead; cd after && is found", "workdir-instead", "cd-after-and"),

    ("RUN-008", 0, "A download is checked with sha256sum in the same RUN", "curl-and-sha256sum", "curl-without-check"),
    ("RUN-008", 0, "sha512sum counts too", "curl-and-sha512sum", "curl-without-check"),
    ("RUN-008", 0, "gpg --verify counts; gpg alone does not", "wget-and-gpg-verify", "gpg-without-verify"),
    ("RUN-008", 0, "wget is a fetch", "wget-and-gpg-verify", "wget-without-check"),
    ("RUN-008", 0, "A package named curl is not a fetch", "package-named-curl", "curl-without-check"),

    ("RUN-009", 0, "A pipe comes after a SHELL with -o pipefail", "pipe-with-pipefail-shell", "pipe-without-pipefail"),
    ("RUN-009", 0, "The SHELL of the stage it is built from counts", "pipefail-from-base-stage", "shell-without-pipefail"),
    ("RUN-009", 0, "A RUN with no pipe needs no SHELL", "no-pipe", "pipe-without-pipefail"),
    ("RUN-009", 0, "The SHELL must come before the RUN", "shell-before-run", "shell-after-run"),
    ("RUN-009", 0, "A SHELL in an unrelated stage does not count", "shell-before-run", "pipefail-in-another-stage"),
]
