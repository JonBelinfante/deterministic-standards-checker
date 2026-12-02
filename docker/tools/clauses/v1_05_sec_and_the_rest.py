# python-kind: library
"""Clauses for SEC, HLTH, LABEL, ENV, MODE and MISC.

SEC, HLTH, LABEL, ENV, MODE and MISC clauses (standard sections 11 to
16): (rule, 0, what the clause says, pass case, fail case).
"""

__all__ = ["CLAUSES"]

SEC_001 = "SEC-001"
ENV_PLAIN = "env-plain"
SEC_002 = "SEC-002"
URL_WITHOUT_CREDS = "url-without-credentials"
URL_WITH_PASSWORDS = "url-with-password"
SEC_003 = "SEC-003"
COPY_SOURCE_FILE = "copy-source-file"
COPY_ENV_FILE = "copy-env-file"
SEC_005 = "SEC-005"
SEC_006 = "SEC-006"
GIT_VERIFIED = "git-verified"
HLTH_001 = "HLTH-001"
LABEL_001 = "LABEL-001"
ENV_002 = "ENV-002"
ARG_REDECLARED = "arg-redeclared"
ARG_NOT_REDECLARED = "arg-not-redeclared"
MODE_001 = "MODE-001"

CLAUSES = [
    (
        SEC_001, 0,
        "An ENV with a sensitive name is reported",
        ENV_PLAIN,
        "env-password",
    ),
    (
        SEC_001, 0,
        "An ARG with a sensitive name is reported, with no value",
        "arg-plain",
        "arg-token-no-value",
    ),
    (
        SEC_001, 0,
        "An ARG with a sensitive name is reported, with a default",
        "arg-plain",
        "arg-secret-default",
    ),
    (
        SEC_001, 0,
        "An ENV whose value is a path under /run/secrets/ is not reported",
        "env-secret-path",
        "env-password",
    ),
    (
        SEC_001, 0,
        "A name is sensitive by a whole part (KEY), not a lookalike",
        "lookalike-names",
        "env-api-key",
    ),
    (
        SEC_001, 0,
        "A location or checksum ending says it is not the secret",
        "location-and-checksum-names",
        "env-private-key",
    ),
    (
        SEC_001, 0,
        "An ARG before the first FROM is judged",
        "global-arg-plain",
        "global-arg-token",
    ),
    (
        SEC_001, 0,
        "One sensitive name among several in an ENV is found",
        ENV_PLAIN,
        "env-several-one-secret",
    ),
    (
        SEC_001, 0,
        "The legacy ENV KEY value form is judged",
        ENV_PLAIN,
        "env-legacy-form-secret",
    ),
    (
        SEC_002, 0,
        "No user and password in a URL",
        URL_WITHOUT_CREDS,
        URL_WITH_PASSWORDS,
    ),
    (
        SEC_002, 0,
        "A password that is a variable reference is not a literal",
        "url-with-variable-password",
        URL_WITH_PASSWORDS,
    ),
    (
        SEC_002, 0,
        "A user with no password is not a credential",
        "url-user-only",
        URL_WITH_PASSWORDS,
    ),
    (
        SEC_002, 0,
        "Every instruction is judged: ENV",
        URL_WITHOUT_CREDS,
        "env-url-with-password",
    ),
    (
        SEC_002, 0,
        "Every instruction is judged: ADD",
        URL_WITHOUT_CREDS,
        "add-url-with-password",
    ),
    (
        SEC_003, 0,
        ".env is not copied",
        COPY_SOURCE_FILE,
        COPY_ENV_FILE,
    ),
    (
        SEC_003, 0,
        ".env.example is another file",
        "copy-env-example",
        COPY_ENV_FILE,
    ),
    (
        SEC_003, 0,
        "*.pem is not copied",
        "copy-certs-dir",
        "copy-pem",
    ),
    (
        SEC_003, 0,
        "*.key is not copied",
        COPY_SOURCE_FILE,
        "copy-key",
    ),
    (
        SEC_003, 0,
        "id_rsa* is not copied",
        COPY_SOURCE_FILE,
        "copy-id-rsa",
    ),
    (
        SEC_003, 0,
        ".npmrc is not copied",
        COPY_SOURCE_FILE,
        "copy-npmrc",
    ),
    (
        SEC_003, 0,
        ".netrc is not copied",
        COPY_SOURCE_FILE,
        "copy-netrc",
    ),
    (
        SEC_003, 0,
        "COPY --from is not the build context and is not judged",
        "copy-from-stage-env",
        COPY_ENV_FILE,
    ),
    (
        SEC_003, 0,
        "Every stage is judged, not only the final one",
        COPY_SOURCE_FILE,
        "copy-env-in-build-stage",
    ),
    (
        "SEC-004", 0,
        "No chpasswd",
        "no-password",
        "chpasswd",
    ),
    (
        "SEC-004", 0,
        "No passwd command; the word in quotes is not one",
        "passwd-in-quotes",
        "passwd-command",
    ),
    (
        SEC_005, 0,
        "NAME=value with a sensitive name and a literal value",
        "command-reference",
        "command-literal-token",
    ),
    (
        SEC_005, 0,
        "--name=value with a sensitive name and a literal value",
        "flag-reference",
        "flag-literal-password",
    ),
    (
        SEC_005, 0,
        "CMD is judged, and a secrets path value is not a literal",
        "cmd-secret-file-flag",
        "cmd-literal-password",
    ),
    (
        SEC_005, 0,
        "ENTRYPOINT is judged",
        "cmd-secret-file-flag",
        "entrypoint-literal-secret",
    ),
    (
        SEC_005, 0,
        "A literal token in an Authorization header",
        "header-reference",
        "header-literal-token",
    ),
    (
        SEC_005, 0,
        "A literal token in an X-Api-Key header",
        "header-reference",
        "api-key-header-literal",
    ),
    (
        SEC_005, 0,
        "mysql -pPASSWORD; -p alone prompts and is fine",
        "mysql-prompt",
        "mysql-literal-password",
    ),
    (
        SEC_005, 0,
        "A flag value (1, true, empty) is not a secret",
        "flag-value-exempt",
        "command-literal-token",
    ),
    (
        SEC_005, 0,
        "A secrets path value is not a literal",
        "secrets-path-value",
        "flag-literal-password",
    ),
    (
        SEC_005, 0,
        "HEALTHCHECK is judged",
        "flag-reference",
        "healthcheck-literal-token",
    ),
    (
        SEC_006, 0,
        "curl --insecure",
        "curl-verified",
        "curl-insecure",
    ),
    (
        SEC_006, 0,
        "curl -k",
        "curl-option-with-k-in-value",
        "curl-k",
    ),
    (
        SEC_006, 0,
        "curl -sk (short options together)",
        "curl-verified",
        "curl-sk",
    ),
    (
        SEC_006, 0,
        "wget --no-check-certificate",
        "wget-verified",
        "wget-no-check",
    ),
    (
        SEC_006, 0,
        "pip --trusted-host",
        "pip-verified",
        "pip-trusted-host",
    ),
    (
        SEC_006, 0,
        "git -c http.sslVerify=false",
        GIT_VERIFIED,
        "git-ssl-verify-false",
    ),
    (
        SEC_006, 0,
        "npm config set strict-ssl false",
        "npm-verified",
        "npm-strict-ssl-false",
    ),
    (
        SEC_006, 0,
        "apt-get --allow-unauthenticated",
        "apt-verified",
        "apt-allow-unauthenticated",
    ),
    (
        SEC_006, 0,
        "ssh -o StrictHostKeyChecking=no",
        "ssh-verified",
        "ssh-host-key-no",
    ),
    (
        SEC_006, 0,
        "ENV GIT_SSL_NO_VERIFY",
        GIT_VERIFIED,
        "env-git-ssl-no-verify",
    ),
    (
        SEC_006, 0,
        "ENV NODE_TLS_REJECT_UNAUTHORIZED=0 (1 is fine)",
        "node-tls-enabled",
        "env-node-tls-zero",
    ),
    (
        SEC_006, 0,
        "A RUN that sets PYTHONHTTPSVERIFY=0",
        GIT_VERIFIED,
        "run-python-https-verify-zero",
    ),
    (
        HLTH_001, 0,
        "A HEALTHCHECK does not end in || true",
        "healthcheck-curl",
        "healthcheck-or-true",
    ),
    (
        HLTH_001, 0,
        "A HEALTHCHECK does not end in || exit 0",
        "healthcheck-none",
        "healthcheck-or-exit-zero",
    ),
    (
        HLTH_001, 0,
        "The exec form is judged",
        "healthcheck-exec",
        "healthcheck-exec-or-true",
    ),
    (
        HLTH_001, 0,
        "|| true that is not the last command is not the end",
        "or-true-not-last",
        "healthcheck-or-true",
    ),
    (
        LABEL_001, 0,
        "A label key has at least three parts",
        "oci-labels",
        "short-keys",
    ),
    (
        LABEL_001, 0,
        "Two parts are not enough",
        "label-per-line",
        "two-parts",
    ),
    (
        LABEL_001, 0,
        "Each part is a lower-case DNS label",
        "label-per-line",
        "upper-case-key",
    ),
    (
        LABEL_001, 0,
        "Every key is judged",
        "oci-labels",
        "one-bad-of-two",
    ),
    (
        LABEL_001, 0,
        "An empty part is not a DNS label; the legacy form is judged too",
        "label-legacy-namespaced",
        "empty-part",
    ),
    (
        "ENV-001", 0,
        "ENV uses KEY=value",
        "env-key-value",
        "env-legacy",
    ),
    (
        "ENV-001", 0,
        "Several pairs in one ENV are the right form",
        "env-several",
        "env-legacy-several-words",
    ),
    (
        ENV_002, 0,
        "A global ARG used in a stage is declared again there",
        ARG_REDECLARED,
        ARG_NOT_REDECLARED,
    ),
    (
        ENV_002, 0,
        "A global ARG used only in FROM needs no redeclaration",
        "arg-in-from-only",
        ARG_NOT_REDECLARED,
    ),
    (
        ENV_002, 0,
        "An ENV of the same name defines it",
        "env-defines-name",
        ARG_NOT_REDECLARED,
    ),
    (
        ENV_002, 0,
        "Each stage declares for itself",
        "redeclared-in-each-stage",
        "second-stage-missing",
    ),
    (
        ENV_002, 0,
        "The declaration comes before the use",
        ARG_REDECLARED,
        "used-before-declared",
    ),
    (
        ENV_002, 0,
        "An ENV value is a use",
        ARG_REDECLARED,
        "used-in-env",
    ),
    (
        ENV_002, 0,
        "No global ARG, nothing to judge",
        "no-global-args",
        ARG_NOT_REDECLARED,
    ),
    (
        MODE_001, 0,
        "chmod 777",
        "chmod-755",
        "chmod-777",
    ),
    (
        MODE_001, 0,
        "chmod o+w",
        "chmod-u-plus-w",
        "chmod-o-plus-w",
    ),
    (
        MODE_001, 0,
        "chmod a+w",
        "chmod-a-plus-x",
        "chmod-a-plus-w",
    ),
]
