# python-kind: library
"""Clauses for the PKG, COPY and LAYER rules.

PKG, COPY and LAYER clauses (standard sections 7 to 9): (rule, 0, what
the clause says, pass case, fail case).
"""

__all__ = ["CLAUSES"]

PKG_001 = "PKG-001"
PKG_002 = "PKG-002"
PKG_004 = "PKG-004"
PKG_005 = "PKG-005"
PKG_007 = "PKG-007"
COPY_001 = "COPY-001"
COPY_003 = "COPY-003"
LAYER_001 = "LAYER-001"
SOURCE_THEN_PIP_INSTALL = "source-then-pip-install"

CLAUSES = [
    (
        PKG_001, 0,
        "apt-get install has --no-install-recommends",
        "no-install-recommends",
        "install-without-flag",
    ),
    (
        PKG_001, 0,
        "The flag is found after options before install",
        "option-before-install",
        "option-before-install-no-flag",
    ),
    (
        PKG_001, 0,
        "Every install of the RUN is judged",
        "two-installs-with-flag",
        "second-install-without-flag",
    ),
    (
        PKG_002, 0,
        "The same RUN removes /var/lib/apt/lists",
        "remove-chained",
        "lists-not-removed",
    ),
    (
        PKG_002, 0,
        "A later RUN does not count",
        "install-with-rm-first",
        "remove-in-later-run",
    ),
    (
        PKG_002, 0,
        "The lists directory itself may be removed",
        "remove-directory",
        "remove-other-path",
    ),
    (
        "PKG-003", 0,
        "apt-get update is in the same RUN as the install",
        "update-and-install",
        "update-alone",
    ),
    (
        "PKG-003", 0,
        "A semicolon joins them as well as &&",
        "update-and-install-semicolon",
        "update-then-install-runs",
    ),
    (
        PKG_004, 0,
        "A named pip package is pinned with ==",
        "pinned",
        "unpinned",
    ),
    (
        PKG_004, 0,
        "An install from a requirements file is not judged",
        "requirements-file",
        "unpinned-with-requirements-option",
    ),
    (
        PKG_004, 0,
        "Extras do not hide the pin",
        "pinned-with-extras",
        "minimum-version-only",
    ),
    (
        PKG_004, 0,
        "python -m pip is pip",
        "python-m-pip-pinned",
        "python-m-pip-unpinned",
    ),
    (
        PKG_004, 0,
        "A local project path is not a named package",
        "local-project",
        "unpinned",
    ),
    (
        PKG_005, 0,
        "Node packages are installed with npm ci",
        "npm-ci",
        "npm-install",
    ),
    (
        PKG_005, 0,
        "npm ci with options passes and npm i fails",
        "npm-ci-omit-dev",
        "npm-i",
    ),
    (
        PKG_005, 0,
        "An install that names a package is not judged",
        "npm-install-global-tool",
        "npm-install-project-with-option",
    ),
    (
        "PKG-006", 0,
        "apk add has --no-cache",
        "apk-no-cache",
        "apk-cache",
    ),
    (
        "PKG-006", 0,
        "The flag may come before add; each apk add is judged",
        "apk-no-cache-before-add",
        "apk-add-two-commands",
    ),
    (
        PKG_007, 0,
        "go install names a version",
        "go-install-versioned",
        "go-install-latest",
    ),
    (
        PKG_007, 0,
        "go install with no version fails",
        "go-install-versioned",
        "go-install-no-version",
    ),
    (
        PKG_007, 0,
        "A local package path needs no version",
        "go-install-local",
        "go-install-no-version",
    ),
    (
        PKG_007, 0,
        "go get is not used in a build",
        "go-mod-download",
        "go-get",
    ),
    (
        PKG_007, 0,
        "An option's value is not a package",
        "go-install-with-tags",
        "go-install-with-tags-latest",
    ),
    (
        COPY_001, 0,
        "A local file is copied with COPY",
        "copy-local-file",
        "add-local-file",
    ),
    (
        COPY_001, 0,
        "ADD of a local archive is allowed",
        "add-local-archive",
        "add-local-directory",
    ),
    (
        COPY_001, 0,
        "Each archive suffix is allowed and nothing else",
        "add-tar-gz",
        "add-zip",
    ),
    (
        COPY_001, 0,
        "An ADD of a URL is COPY-002's, not COPY-001's",
        "add-url",
        "add-local-file",
    ),
    (
        "COPY-002", 0,
        "No ADD of a URL",
        "add-local-archive-only",
        "add-url",
    ),
    (
        "COPY-002", 0,
        "http as well as https",
        "copy-only",
        "add-http-url",
    ),
    (
        COPY_003, 0,
        "The final stage copies named directories",
        "copy-named-dirs",
        "copy-whole-context",
    ),
    (
        COPY_003, 0,
        "Only the final stage is judged",
        "copy-whole-in-build-stage",
        "copy-whole-final-stage-of-two",
    ),
    (
        COPY_003, 0,
        "COPY --from is not affected",
        "copy-from-stage-dot",
        "copy-whole-context",
    ),
    (
        COPY_003, 0,
        "./ is the whole context too",
        "copy-src-dir",
        "copy-dot-slash",
    ),
    (
        LAYER_001, 0,
        "pip: the manifest and install come before the sources",
        "manifest-install-then-source",
        SOURCE_THEN_PIP_INSTALL,
    ),
    (
        LAYER_001, 0,
        "npm: package.json and npm ci come before the sources",
        "package-json-then-npm-ci",
        "source-then-npm-ci",
    ),
    (
        LAYER_001, 0,
        "go: go.mod and go mod download come before the sources",
        "go-mod-download-first",
        "source-then-go-mod-download",
    ),
    (
        LAYER_001, 0,
        "Installing the project itself after the copy is fine",
        "pip-install-project-after-copy",
        SOURCE_THEN_PIP_INSTALL,
    ),
    (
        LAYER_001, 0,
        "Each stage is judged",
        "two-stages-ordered",
        "second-stage-wrong-order",
    ),
    (
        LAYER_001, 0,
        "An install before the copy primes the cache",
        "install-before-and-after-copy",
        SOURCE_THEN_PIP_INSTALL,
    ),
]
