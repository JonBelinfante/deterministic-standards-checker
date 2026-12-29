# Security policy

<!-- toc -->

- [Supported versions](#supported-versions)
- [Reporting a vulnerability](#reporting-a-vulnerability)
- [What counts as a security problem](#what-counts-as-a-security-problem)
- [Verifying a download](#verifying-a-download)
- [What is not a security problem](#what-is-not-a-security-problem)

<!-- tocstop -->

## Supported versions

The latest release of each checker is supported: Bash `v1.2.0`, Docker Compose `compose-v1.1.0`, Dockerfile `dockerfile-v1.1.0`, Python `python-v1.1.0` and Markdown `markdown-v0.4.0`. The Java checker is built and has no release. A fix is made as a new release of the checker it affects.

## Reporting a vulnerability

Please report a vulnerability privately, not as a public issue.

1. Open the **Security** tab of the repository and choose **Report a vulnerability**. That opens a private advisory that only you and the maintainer can read.
2. If that button is not there, open a public issue titled "Security: please contact me" and put **no details** in it. The maintainer will arrange a private way to receive them.

Say which checker and version, what you did, what happened, and what you expected. A file that reproduces it is the most useful thing to send. The maintainer reads every report and replies when able, with no promised time. A confirmed problem is fixed in a new release and credited to you if you wish.

## What counts as a security problem

The checkers are built so that none of these can happen. A report that one of them does is a security problem.

- The checker **runs, sources, evaluates or builds** the file it checks, or follows a file it refers to.
- The checker makes a **network call**, or starts a **process**.
- The checker **reads a file you did not name**, or **writes** any file except the trail file you asked for with `--trail`.
- A **secret value** from the checked file appears in the output.
- A file makes the checker **hang, use unbounded memory, or crash with a traceback**, past the time limit of five seconds and the nesting limit of 64 levels.
- A release file does **not match its published checksum**, or a release cannot be rebuilt byte for byte from its tag.

## Verifying a download

Each release carries a `.sha256` file beside the checker (`bashcheck.pyz`, `composecheck.pyz`, `dockerfilecheck.pyz`, `pythoncheck.pyz`, and `markdowncheck.pyz` and `javacheck.pyz` once they are released).

```bash
shasum -a 256 -c bashcheck.pyz.sha256
```

The builds are reproducible. Check out the tag and run `make py-build` in the flavour's folder: the bytes, and so the checksum, are the same. The release workflows do this on a clean runner for every release.

## What is not a security problem

A rule that is wrong, too strict or too loose is not a security problem. Open an ordinary issue and say which rule, the case it does not fit, and why (see [CONTRIBUTING.md](CONTRIBUTING.md)).
