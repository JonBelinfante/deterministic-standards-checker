"""BASE, STAGE, USER and CMD clauses (standard sections 3 to 6): (rule, 0, what the clause says, pass case, fail case)."""
CLAUSES = [
    ("BASE-001", 0, "A FROM names a tag", "tagged", "untagged"),
    ("BASE-001", 0, "A digest counts as a pin", "digest-only", "untagged"),
    ("BASE-001", 0, "Every FROM is judged, not only the first", "two-stages-tagged", "second-stage-untagged"),
    ("BASE-001", 0, "scratch is exempt", "scratch", "untagged"),
    ("BASE-001", 0, "A reference to an earlier stage is exempt", "earlier-stage", "untagged"),
    ("BASE-001", 0, "An ARG default that feeds FROM is used", "arg-default-tagged", "arg-default-untagged"),

    ("BASE-002", 0, "The tag is not latest", "versioned", "latest"),
    ("BASE-002", 0, "latest through an ARG default is found", "arg-default-versioned", "arg-default-latest"),
    ("BASE-002", 0, "Every FROM is judged, not only the first", "two-stages-versioned", "second-stage-latest"),
    ("BASE-002", 0, "Only the tag is judged, not the image name", "latest-in-image-name", "latest"),

    ("BASE-003", 0, "A tag with major.minor passes", "major-minor", "major-only"),
    ("BASE-003", 0, "A channel tag with no version fails", "version-with-variant", "channel-tag"),
    ("BASE-003", 0, "A digest passes", "digest-pinned", "major-only-with-variant"),
    ("BASE-003", 0, "A date stamp counts as a version", "date-stamp", "channel-slim"),

    ("BASE-004", 0, "An ARG that feeds FROM has a default", "arg-with-default", "arg-without-default"),
    ("BASE-004", 0, "A fallback written in the reference is a default", "fallback-in-reference", "variable-not-declared"),
    ("BASE-004", 0, "Every variable of the reference needs a default", "default-used-in-tag", "one-of-two-has-no-default"),

    ("STAGE-001", 0, "Stage names are unique", "unique-names", "duplicate-names"),
    ("STAGE-001", 0, "Names are compared without regard to case", "names-differ", "duplicate-different-case"),

    ("STAGE-002", 0, "COPY --from names a stage defined earlier", "from-stage-name", "from-unknown-name"),
    ("STAGE-002", 0, "COPY --from may name an earlier stage by number", "from-stage-number", "from-number-out-of-range"),
    ("STAGE-002", 0, "COPY --from may name an image reference", "from-image-reference", "from-unknown-name"),
    ("STAGE-002", 0, "A stage defined later is not defined yet", "from-earlier-stage", "from-later-stage"),
    ("STAGE-002", 0, "A COPY without --from is not judged", "copy-without-from", "from-unknown-name"),

    ("USER-001", 0, "The final stage has a USER", "user-in-final", "no-user"),
    ("USER-001", 0, "A USER in a build stage does not count", "user-in-both", "user-only-in-build-stage"),

    ("USER-002", 0, "The last USER is not root", "non-root", "user-root"),
    ("USER-002", 0, "A numeric user other than 0 passes; 0 fails", "numeric-user", "user-zero"),
    ("USER-002", 0, "A user and group pass unless the user is 0", "uid-gid", "user-zero-gid"),
    ("USER-002", 0, "Only the last USER counts", "root-then-app", "app-then-root"),
    ("USER-002", 0, "root with a group is still root", "app-group", "user-root-group"),

    ("CMD-001", 0, "CMD uses exec form", "cmd-exec", "cmd-shell"),
    ("CMD-001", 0, "ENTRYPOINT uses exec form", "entrypoint-exec", "entrypoint-shell"),

    ("CMD-002", 0, "The exec form of CMD does not start with sh -c", "exec-direct", "sh-dash-c"),
    ("CMD-002", 0, "bash -c is the same, with or without a path", "exec-with-script", "bash-dash-c"),
    ("CMD-002", 0, "The exec form of ENTRYPOINT does not start with sh -c", "entrypoint-direct", "entrypoint-sh-dash-c"),

    ("CMD-003", 0, "A stage has at most one CMD", "one-cmd", "two-cmd"),
    ("CMD-003", 0, "A stage has at most one ENTRYPOINT", "one-entrypoint", "two-entrypoint"),
    ("CMD-003", 0, "The count is for each stage", "one-each-in-two-stages", "two-cmd-second-stage"),
]
